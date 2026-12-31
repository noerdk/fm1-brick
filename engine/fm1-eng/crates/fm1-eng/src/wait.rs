//! (wait skip) Guest waits on TIMER4 skipped ahead exactly.
//!
//! A wait loop is a run of translated XIP blocks, head to a back edge, whose rounds do the same
//! thing every time: loads from plain RAM at addresses the loop does not change, TIMER4's count
//! (computed in code, `trans::T4`), additions and other plain ALU ops on those values, and
//! compare-and-branches that leave the loop. No stores, no calls, no flags, no register carried
//! from one round to the next. Within one entry of translated code nothing else changes the RAM
//! it reads (devices act at events, which end an entry's budget; core 1 runs between core 0's
//! slices, or on its own thread, which shares no clock with this one), so every round reads the
//! same RAM and differs from the one before only by the count. The rounds a skip passes over
//! are then the rounds that would have run: the count is a floor of a linear function of the
//! clock, the conditions on it are comparisons of `count + k` (mod 2^32) with a value that
//! stays put, and each condition can change only where `count + k` crosses one of four values
//! (`breaks`). From the clock at the back edge, `rounds` works out how many whole rounds go on
//! before any of them leaves or the entry's budget runs out (the checkpoint at the back edge
//! fires then, as it would have); the back edge's stub takes that many rounds' instructions off
//! the budget, which is the clock and the instruction count, and the next round runs as it
//! would have, in translated code. Every register the loop writes is written in its head
//! before it can leave, so that round's registers and its way out are the skipped rounds' last.
use fm1_core::engine_api::{Base, Cond, Fast, Op};

/// One op of a wait loop's round, in the order it runs.
#[derive(Clone, Copy, Debug)]
pub struct WaitOp {
    pub f: Fast,
    /// a branch: true when it leaves the loop taken, false when it stays taken (the back edge)
    pub exit_taken: bool,
    /// cycles from the op's clock (a TIMER4 read's `now`) to the back edge's
    pub back: u32,
}

/// A wait loop: its head, its back edge's block, and a round's ops.
#[derive(Clone, Debug)]
pub struct WaitLoop {
    pub head: u32,
    pub back: u32,
    /// instructions (cycles) a round
    pub len: u32,
    pub ops: Vec<WaitOp>,
    /// its blocks' pcs, head first
    pub blocks: Vec<u32>,
}

/// TIMER4 as translated code computes its count: `floor((now - base) * rate / hz)`, the low 32
/// bits to the register (`trans::T4::fast` gives the same quotient without dividing).
#[derive(Clone, Copy, Debug)]
pub struct WaitClock {
    pub addr: u32,
    /// the clock at the back edge
    pub at: u64,
    pub base: u64,
    pub hz: u64,
    pub rate: u64,
}

/// A value in a round: known, or TIMER4's count (`back`: its read's offset) plus `add`.
#[derive(Clone, Copy, Debug, PartialEq)]
enum V {
    K(u32),
    C { back: u32, add: u32 },
}

/// The ops a wait loop may have, as (registers read, registers written); None: not one.
pub fn rw(f: &Fast) -> Option<(u16, u16)> {
    let m = |r: u8| 1u16 << (r & 15);
    let plain = |op: Op| matches!(op, Op::Add | Op::Sub | Op::And | Op::Or | Op::Xor);
    let int = |c: Cond| matches!(c, Cond::Eq | Cond::Ne | Cond::LtU | Cond::GtU | Cond::LeU | Cond::GeU | Cond::LtS | Cond::GtS | Cond::LeS | Cond::GeS);
    Some(match *f {
        Fast::Nop => (0, 0),
        Fast::Mov { d, s } => (m(s), m(d)),
        Fast::MovI { d, .. } => (0, m(d)),
        Fast::Alu3 { d, a, b, op } if plain(op) => (m(a) | m(b), m(d)),
        Fast::Alu3I { d, a, op, .. } if plain(op) => (m(a), m(d)),
        Fast::Alu2 { d, b, op } if plain(op) => (m(d) | m(b), m(d)),
        Fast::Alu2I { d, op, .. } if plain(op) => (m(d), m(d)),
        Fast::AddRI { d, s, .. } => (m(s), m(d)),
        Fast::A4 { d, s, op, rk: 0, rv } if plain(op) => (m(s) | m(rv as u8), m(d)),
        Fast::A4 { d, s, op, rk: 1, .. } if plain(op) => (m(s), m(d)),
        Fast::LdW { d, b, .. } | Fast::LdBu { d, b, .. } => (m(b), m(d)),
        Fast::Ld { d, b: Base::Reg(b), w: 1 | 2 | 4, .. } => (m(b), m(d)),
        Fast::Ld { d, b: Base::Sp, w: 1 | 2 | 4, .. } | Fast::LdWSp { d, .. } => (0, m(d)),
        Fast::BrR { a, b, cond, .. } if int(cond) => (m(a) | m(b), 0),
        Fast::BrI { a, cond, .. } if int(cond) => (m(a), 0),
        Fast::BrIEq { a, .. } | Fast::BrINe { a, .. } => (m(a), 0),
        _ => return None,
    })
}

/// The ops of a loop's round (in order, each with its branch's direction) as a wait loop: no
/// register read before the round writes it if the round writes it at all, and every register
/// it writes written before its first way out. None: not one.
pub fn check(ops: &[WaitOp]) -> Option<()> {
    let mut writes = 0u16;
    for o in ops {
        writes |= rw(&o.f)?.1;
    }
    let mut done = 0u16;
    let mut out = false;
    for o in ops {
        let (r, w) = rw(&o.f)?;
        if r & writes & !done != 0 {
            return None;
        }
        if out && w & !done != 0 {
            return None;
        }
        done |= w;
        if o.f.may_jump() {
            out = true;
        }
    }
    Some(())
}

fn cond_true(c: Cond, l: u32, r: u32) -> bool {
    match c {
        Cond::Eq => l == r,
        Cond::Ne => l != r,
        Cond::LtU => l < r,
        Cond::GtU => l > r,
        Cond::LeU => l <= r,
        Cond::GeU => l >= r,
        Cond::LtS => (l as i32) < (r as i32),
        Cond::GtS => (l as i32) > (r as i32),
        Cond::LeS => (l as i32) <= (r as i32),
        Cond::GeS => (l as i32) >= (r as i32),
        _ => unreachable!("float compares are no wait loop's"),
    }
}

fn alu(op: Op, a: V, b: V) -> Option<V> {
    use V::*;
    Some(match (op, a, b) {
        (Op::Add, K(x), K(y)) => K(x.wrapping_add(y)),
        (Op::Sub, K(x), K(y)) => K(x.wrapping_sub(y)),
        (Op::And, K(x), K(y)) => K(x & y),
        (Op::Or, K(x), K(y)) => K(x | y),
        (Op::Xor, K(x), K(y)) => K(x ^ y),
        (Op::Add, C { back, add }, K(y)) | (Op::Add, K(y), C { back, add }) => C { back, add: add.wrapping_add(y) },
        (Op::Sub, C { back, add }, K(y)) => C { back, add: add.wrapping_sub(y) },
        _ => return None,
    })
}

/// The values at which `x op w` (`w_left`: `w op x`) may change as x counts up by one: where x
/// becomes w, w + 1, 0 (unsigned wrap) or 0x8000_0000 (signed wrap).
fn breaks(w: u32) -> [u32; 4] {
    [w, w.wrapping_add(1), 0, 0x8000_0000]
}

/// Rounds 1..=max after the back edge: how many go on before one leaves at the condition
/// `exit(count + add)`, its count read `back` cycles before each round's end. None: past what is
/// exact here (reads that would wrap the clock's 64 bits, a product past 128).
///
/// Round j reads at d1 + (j - 1) * len cycles since TIMER4's base, so it reads the count
/// floor(that * rate / hz), which moves up by none, one or several from one round to the next.
/// The condition is a function of x = count + add (mod 2^32) that holds still between its
/// breaks: on from round 1's count, the counts fall into stretches on which it leaves or stays.
/// For each stretch on which it leaves, in order: the first round that reads a count at least
/// its start leaves there if that count is still inside it (else the counts stepped over it).
fn going(clk: &WaitClock, len: u32, back: u32, exit: impl Fn(u32) -> bool, brk: [u32; 4], add: u32, max: u64) -> Option<u64> {
    if max == 0 {
        return Some(0);
    }
    if clk.rate == 0 {
        // (the count stays 0)
        return Some(if exit(add) { 0 } else { max });
    }
    let (rate, hz, len) = (clk.rate as u128, clk.hz as u128, len as u128);
    // round 1's read, cycles since TIMER4's base, as translated code takes it (64-bit, wrapping)
    let d1 = clk.at.wrapping_add(len as u64).wrapping_sub(back as u64).wrapping_sub(clk.base) as u128;
    // (round max's: no wrap of the 64 bits in between)
    let dmax = d1 + (max as u128 - 1) * len;
    if dmax > u64::MAX as u128 {
        return None;
    }
    let count = |d: u128| d.checked_mul(rate).map(|p| p / hz);
    let c1 = count(d1)?;
    let x1 = (c1 as u32).wrapping_add(add);
    if exit(x1) {
        return Some(0);
    }
    let cmax = count(dmax)?;
    // the first round that reads a count of at least c (c > c1: round 2 on)
    let first = |c: u128| -> Option<u128> {
        let d = (c.checked_mul(hz)? + rate - 1) / rate;
        Some(1 + (d.saturating_sub(d1) + len - 1) / len)
    };
    // the breaks after x1, as counts past c1 in (0, 2^32]
    let mut steps: Vec<u128> = brk.iter().map(|&b| match b.wrapping_sub(x1) { 0 => 1u128 << 32, s => s as u128 }).collect();
    steps.sort_unstable();
    steps.dedup();
    let mut k = 0;
    loop {
        let period = (k / steps.len()) as u128;
        let i = k % steps.len();
        let start = c1 + (period << 32) + steps[i];
        let end = c1 + match steps.get(i + 1) {
            Some(&s) => (period << 32) + s,
            None => ((period + 1) << 32) + steps[0],
        };
        if start > cmax {
            return Some(max);
        }
        let j = first(start)?;
        if j > max as u128 {
            return Some(max);
        }
        // (a stretch, on from start, on which the condition leaves)
        if exit(x1.wrapping_add(steps[i] as u32)) && count(d1 + (j - 1) * len)? < end {
            return Some(j as u64 - 1);
        }
        k += 1;
        if k >= 64 {
            // (rounds before the next stretch's first all go on)
            return Some((j as u64 - 1).min(max));
        }
    }
}

/// Why a round cannot be skipped from here.
#[derive(Debug, PartialEq)]
pub enum No {
    /// not from here, but maybe at the next back edge: a round leaves at a condition that does
    /// not involve the count (the next one, then)
    NotNow,
    /// (`engine::h_wait`) not yet: the loop's blocks are not all translated and linked
    Unlinked,
    /// the loop is no wait on the timer as it runs now (another address, no count read, ...)
    Not,
}

/// The rounds after the back edge that may be skipped: at most `max`, none past the first that
/// leaves. `regs`, `sp`: the guest's at the back edge; `mem(addr, width, signed)`: plain memory's
/// value there (None: not plain memory).
pub fn rounds(w: &WaitLoop, regs: &[u32; 16], sp: u32, mem: &dyn Fn(u32, u8, bool) -> Option<u32>, clk: &WaitClock, max: u64) -> Result<u64, No> {
    let mut v: [V; 16] = std::array::from_fn(|i| V::K(regs[i]));
    let r = |v: &[V; 16], i: u8| v[(i & 15) as usize];
    let mut reads = 0;
    let mut n = max;
    let load = |v: &mut [V; 16], d: u8, a: V, off: u32, width: u8, signed: bool, back: u32, reads: &mut u32| -> Result<(), No> {
        let V::K(a) = a else { return Err(No::Not) };
        let a = a.wrapping_add(off);
        v[(d & 15) as usize] = if a == clk.addr && width == 4 {
            *reads += 1;
            V::C { back, add: 0 }
        } else {
            V::K(mem(a, width, signed).ok_or(No::Not)?)
        };
        Ok(())
    };
    for o in &w.ops {
        // (branches: the values compared, and the condition)
        let br: Option<(V, V, Cond)> = match o.f {
            Fast::Nop => None,
            Fast::Mov { d, s } => {
                v[(d & 15) as usize] = r(&v, s);
                None
            }
            Fast::MovI { d, v: k } => {
                v[(d & 15) as usize] = V::K(k);
                None
            }
            Fast::Alu3 { d, a, b, op } => {
                v[(d & 15) as usize] = alu(op, r(&v, a), r(&v, b)).ok_or(No::Not)?;
                None
            }
            Fast::Alu3I { d, a, v: k, op } => {
                v[(d & 15) as usize] = alu(op, r(&v, a), V::K(k)).ok_or(No::Not)?;
                None
            }
            Fast::Alu2 { d, b, op } => {
                v[(d & 15) as usize] = alu(op, r(&v, d), r(&v, b)).ok_or(No::Not)?;
                None
            }
            Fast::Alu2I { d, v: k, op } => {
                v[(d & 15) as usize] = alu(op, r(&v, d), V::K(k)).ok_or(No::Not)?;
                None
            }
            Fast::AddRI { d, s, v: k } => {
                v[(d & 15) as usize] = alu(Op::Add, r(&v, s), V::K(k)).ok_or(No::Not)?;
                None
            }
            Fast::A4 { d, s, op, rk, rv } => {
                let b = if rk == 0 { r(&v, rv as u8) } else { V::K(rv) };
                v[(d & 15) as usize] = alu(op, r(&v, s), b).ok_or(No::Not)?;
                None
            }
            Fast::LdW { d, b, off } => {
                let a = r(&v, b);
                load(&mut v, d, a, off, 4, false, o.back, &mut reads)?;
                None
            }
            Fast::LdBu { d, b, off } => {
                let a = r(&v, b);
                load(&mut v, d, a, off, 1, false, o.back, &mut reads)?;
                None
            }
            Fast::Ld { d, b, off, w, signed } => {
                let a = match b {
                    Base::Reg(b) => r(&v, b),
                    Base::Sp => V::K(sp),
                };
                load(&mut v, d, a, off, w, signed, o.back, &mut reads)?;
                None
            }
            Fast::LdWSp { d, off } => {
                load(&mut v, d, V::K(sp), off, 4, false, o.back, &mut reads)?;
                None
            }
            Fast::BrR { a, b, cond, .. } => Some((r(&v, a), r(&v, b), cond)),
            Fast::BrI { a, v: k, cond, .. } => Some((r(&v, a), V::K(k), cond)),
            Fast::BrIEq { a, v: k, .. } => Some((r(&v, a), V::K(k), Cond::Eq)),
            Fast::BrINe { a, v: k, .. } => Some((r(&v, a), V::K(k), Cond::Ne)),
            _ => return Err(No::Not),
        };
        let Some((l, rr, cond)) = br else { continue };
        let leaves = |t: bool| t == o.exit_taken;
        match (l, rr) {
            (V::K(x), V::K(y)) => {
                if leaves(cond_true(cond, x, y)) {
                    return Err(No::NotNow);
                }
            }
            (V::C { back, add }, V::K(k)) | (V::K(k), V::C { back, add }) => {
                let w_left = matches!(l, V::K(_));
                let exit = move |x: u32| leaves(if w_left { cond_true(cond, k, x) } else { cond_true(cond, x, k) });
                let g = going(clk, w.len, back, exit, breaks(k), add, n).ok_or(No::Not)?;
                n = n.min(g);
            }
            _ => return Err(No::Not),
        }
    }
    if reads == 0 {
        return Err(No::Not);
    }
    Ok(n)
}

#[cfg(test)]
mod tests {
    use super::*;

    /// a round as the guest runs it, one at a time: Some(true) when it leaves
    fn run_round(w: &WaitLoop, regs: &mut [u32; 16], mem: &dyn Fn(u32) -> u32, clk: &WaitClock, j: u64) -> bool {
        for o in &w.ops {
            let r = |regs: &[u32; 16], i: u8| regs[(i & 15) as usize];
            let taken = match o.f {
                Fast::LdW { d, b, off } => {
                    let a = r(regs, b).wrapping_add(off);
                    regs[(d & 15) as usize] = if a == clk.addr {
                        let now = clk.at + j * w.len as u64 - o.back as u64;
                        ((now - clk.base) as u128 * clk.rate as u128 / clk.hz as u128) as u32
                    } else {
                        mem(a)
                    };
                    None
                }
                Fast::Alu3 { d, a, b, op: Op::Sub } => {
                    regs[(d & 15) as usize] = r(regs, a).wrapping_sub(r(regs, b));
                    None
                }
                Fast::Alu3 { d, a, b, op: Op::Add } => {
                    regs[(d & 15) as usize] = r(regs, a).wrapping_add(r(regs, b));
                    None
                }
                Fast::Alu3I { d, a, v, op: Op::Add } => {
                    regs[(d & 15) as usize] = r(regs, a).wrapping_add(v);
                    None
                }
                Fast::BrR { a, b, cond, .. } => Some(cond_true(cond, r(regs, a), r(regs, b))),
                Fast::BrI { a, v, cond, .. } => Some(cond_true(cond, r(regs, a), v)),
                Fast::BrINe { a, v, .. } => Some(r(regs, a) != v),
                Fast::Nop => None,
                f => panic!("{f:?}"),
            };
            if let Some(t) = taken {
                if t == o.exit_taken {
                    return true;
                }
            }
        }
        false
    }

    /// the rounds that go on, one at a time (at most `max`)
    fn brute(w: &WaitLoop, regs: &[u32; 16], mem: &dyn Fn(u32) -> u32, clk: &WaitClock, max: u64) -> u64 {
        let mut regs = *regs;
        for j in 1..=max {
            if run_round(w, &mut regs, mem, clk, j) {
                return j - 1;
            }
        }
        max
    }

    const T4: u32 = 0x10804;
    const CONDS: [Cond; 10] = [Cond::Eq, Cond::Ne, Cond::LtU, Cond::GtU, Cond::LeU, Cond::GeU, Cond::LtS, Cond::GtS, Cond::LeS, Cond::GeS];

    /// the shape of a handshake with a timeout: [r12+128] vs [r12+200], [r10+244] != 0, then
    /// `count - r1 <u r5` back to the head
    fn handshake(cond: Cond, w_left: bool) -> WaitLoop {
        let op = |f, exit_taken, back| WaitOp { f, exit_taken, back };
        let (a, b) = if w_left { (5, 2) } else { (2, 5) };
        WaitLoop {
            head: 0x100,
            back: 0x114,
            len: 9,
            ops: vec![
                op(Fast::Nop, false, 0),
                op(Fast::LdW { d: 2, b: 12, off: 128 }, false, 0),
                op(Fast::LdW { d: 3, b: 12, off: 200 }, false, 0),
                op(Fast::BrR { a: 2, b: 3, cond: Cond::Eq, target: 0x200 }, true, 0),
                op(Fast::LdW { d: 2, b: 10, off: 244 }, false, 0),
                op(Fast::BrINe { a: 2, v: 0, target: 0x204 }, true, 0),
                op(Fast::LdW { d: 2, b: 11, off: 0 }, false, 3),
                op(Fast::Alu3 { d: 2, a: 2, b: 1, op: Op::Sub }, false, 2),
                op(Fast::BrR { a, b, cond, target: 0x100 }, false, 1),
            ],
            blocks: vec![0x100, 0x108, 0x10c],
        }
    }

    fn mem(a: u32) -> u32 {
        match a {
            0x1000_0080 => 7,
            0x1000_00c8 => 8,
            _ => 0,
        }
    }

    fn check_one(w: &WaitLoop, r1: u32, r5: u32, clk: &WaitClock, max: u64) {
        let mut regs = [0u32; 16];
        (regs[1], regs[5], regs[10], regs[11], regs[12]) = (r1, r5, 0x2000_0000, T4, 0x1000_0000);
        let m = |a: u32, _w: u8, _s: bool| Some(mem(a));
        let got = rounds(w, &regs, 0, &m, clk, max);
        let want = brute(w, &regs, &mem, clk, max);
        match got {
            Ok(n) => assert_eq!(n, want, "r1 {r1:#x} r5 {r5:#x} {clk:?} {:?}", w.ops[8].f),
            Err(e) => panic!("{e:?} r1 {r1:#x} r5 {r5:#x} {clk:?}"),
        }
    }

    /// `rounds` against the rounds run one at a time: every condition either way round, counts
    /// that wrap 32 bits, bounds at and around the wrap and the signed boundary, clocks that
    /// give a count every 10 cycles, every 7.5, several a round, or one in many rounds
    #[test]
    fn rounds_are_the_rounds_that_run() {
        let clocks = [(240_000_000, 24_000_000), (120_000_000, 24_000_000), (240_000_000, 32_768), (240_000_000, 32_000_000), (48_000_000, 240_000_000), (240_000_000, 240_000_000)];
        let starts: [u64; 5] = [0, 5_000_000, 1u64 << 35, 0x2_7fff_fff0 * 10, 0xffff_ff00 * 10];
        let near = |x: u32| [x.wrapping_sub(3), x.wrapping_sub(1), x, x.wrapping_add(1), x.wrapping_add(2)];
        let mut n = 0;
        for (hz, rate) in clocks {
            for &s in &starts {
                for base in [0u64, 12_345] {
                    let at = base + s;
                    let c0 = ((at - base) as u128 * rate as u128 / hz as u128) as u32;
                    for cond in CONDS {
                        for w_left in [false, true] {
                            let w = handshake(cond, w_left);
                            for r1 in near(c0).into_iter().chain([0, 0x8000_0000, 0xffff_ffff]) {
                                for r5 in near(40).into_iter().chain(near(0)).chain(near(0x8000_0000)).chain(near(c0.wrapping_sub(r1).wrapping_add(30))) {
                                    let clk = WaitClock { addr: T4, at, base, hz, rate };
                                    check_one(&w, r1, r5, &clk, 400);
                                    n += 1;
                                }
                            }
                        }
                    }
                }
            }
        }
        assert!(n > 10_000);
    }

    /// random clocks, bounds and conditions, and a second condition on the count (an upper
    /// bound, `count + k` against an immediate) in the head, against the rounds one at a time
    #[test]
    fn random_waits() {
        let mut seed = 0x9e37_79b9_7f4a_7c15u64;
        let mut rnd = move || {
            seed ^= seed << 13;
            seed ^= seed >> 7;
            seed ^= seed << 17;
            seed
        };
        let op = |f, exit_taken, back| WaitOp { f, exit_taken, back };
        for _ in 0..20_000 {
            let hz = [240_000_000u64, 120_000_000, 48_000_000, 1_000_000][rnd() as usize % 4];
            let rate = [24_000_000u64, 32_768, 240_000_000, 7, 1_000_003][rnd() as usize % 5];
            let base = rnd() % (1 << 40);
            let at = base + rnd() % (1 << 44);
            let c0 = ((at - base) as u128 * rate as u128 / hz as u128) as u32;
            let pick = |r: u64| -> u32 {
                match r % 4 {
                    0 => r as u32 >> 2,
                    1 => c0.wrapping_add((r >> 8) as u32 % 64).wrapping_sub(32),
                    2 => 0x8000_0000u32.wrapping_add((r >> 8) as u32 % 16).wrapping_sub(8),
                    _ => ((r >> 8) % 300) as u32,
                }
            };
            let (c1, c2) = (CONDS[rnd() as usize % 10], CONDS[rnd() as usize % 10]);
            let k = pick(rnd());
            let imm = pick(rnd());
            let w = WaitLoop {
                head: 0,
                back: 0,
                len: 5 + (rnd() % 7) as u32,
                ops: vec![
                    op(Fast::LdW { d: 2, b: 11, off: 0 }, false, 8),
                    op(Fast::Alu3I { d: 3, a: 2, v: k, op: Op::Add }, false, 7),
                    op(Fast::BrI { a: 3, v: imm, cond: c1, target: 0x200 }, true, 6),
                    op(Fast::LdW { d: 2, b: 11, off: 0 }, false, 3),
                    op(Fast::Alu3 { d: 2, a: 2, b: 1, op: Op::Sub }, false, 2),
                    op(Fast::BrR { a: 2, b: 5, cond: c2, target: 0 }, false, 1),
                ],
                blocks: vec![0, 6],
            };
            let mut regs = [0u32; 16];
            (regs[1], regs[5], regs[11]) = (pick(rnd()), pick(rnd()), T4);
            let clk = WaitClock { addr: T4, at, base, hz, rate };
            let m = |a: u32, _w: u8, _s: bool| Some(mem(a));
            let max = 1 + rnd() % 3000;
            let got = rounds(&w, &regs, 0, &m, &clk, max).unwrap();
            assert_eq!(got, brute(&w, &regs, &mem, &clk, max), "{clk:?} {regs:?} {:?}", w.ops);
        }
    }

    /// a count that comes once in many rounds, and a bound far off: the arithmetic, not a walk
    #[test]
    fn far_bounds() {
        let w = handshake(Cond::LtU, false);
        let clk = WaitClock { addr: T4, at: 1 << 40, base: 77, hz: 240_000_000, rate: 24_000_000 };
        let c0 = ((clk.at - clk.base) as u128 * 24 / 240) as u32;
        let mut regs = [0u32; 16];
        (regs[1], regs[5], regs[10], regs[11], regs[12]) = (c0, 192_001, 0x2000_0000, T4, 0x1000_0000);
        let m = |a: u32, _w: u8, _s: bool| Some(mem(a));
        // the bound: 192,001 counts past c0, 10 cycles each, 9 a round
        let n = rounds(&w, &regs, 0, &m, &clk, 1 << 30).unwrap();
        let want = brute(&w, &regs, &mem, &clk, 300_000);
        assert_eq!(n, want);
        assert!(n > 200_000);
    }

    /// conditions that do not involve the count: leaving at once, staying, and no count at all
    #[test]
    fn plain_conditions() {
        let w = handshake(Cond::LtU, false);
        let clk = WaitClock { addr: T4, at: 1000, base: 0, hz: 240_000_000, rate: 24_000_000 };
        let mut regs = [0u32; 16];
        (regs[1], regs[5], regs[10], regs[11], regs[12]) = (0, 1000, 0x2000_0000, T4, 0x1000_0000);
        // [r12+128] == [r12+200]: the head leaves
        let same = |a: u32, _w: u8, _s: bool| Some(if a == 0x1000_0080 || a == 0x1000_00c8 { 5 } else { 0 });
        assert_eq!(rounds(&w, &regs, 0, &same, &clk, 100), Err(No::NotNow));
        // not plain memory
        let none = |_a: u32, _w: u8, _s: bool| None;
        assert_eq!(rounds(&w, &regs, 0, &none, &clk, 100), Err(No::Not));
        // no TIMER4 read (r11 elsewhere): no wait on the timer
        regs[11] = 0x2000_0010;
        let m = |a: u32, _w: u8, _s: bool| Some(mem(a));
        assert_eq!(rounds(&w, &regs, 0, &m, &clk, 100), Err(No::Not));
    }

    /// what `check` takes: a register carried between rounds, or written after the first way
    /// out, is no wait loop's
    #[test]
    fn checked_shapes() {
        let w = handshake(Cond::LtU, false);
        assert!(check(&w.ops).is_some());
        let mut carried = w.ops.clone();
        // r2 = r2 + 1 at the head: last round's r2
        carried.insert(0, WaitOp { f: Fast::Alu3I { d: 2, a: 2, v: 1, op: Op::Add }, exit_taken: false, back: 0 });
        assert!(check(&carried).is_none());
        let mut late = w.ops.clone();
        // r4 written only after the head's way out
        late.insert(5, WaitOp { f: Fast::MovI { d: 4, v: 1 }, exit_taken: false, back: 0 });
        assert!(check(&late).is_none());
        let mut store = w.ops.clone();
        store.insert(1, WaitOp { f: Fast::StW { s: 2, b: 12, off: 0 }, exit_taken: false, back: 0 });
        assert!(check(&store).is_none());
    }
}

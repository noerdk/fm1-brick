//! A short L1 lockstep run (precise mode against upstream's interpreter) per firmware that is in
//! the corpus (build/corpus; skipped when it is not there): 300 guest ms, state compared every
//! 5,000 instructions, RAM at the end.
use fm1_eng::harness::{machine, ram, Snap};
use fm1_eng::run::EngMachine;

fn one(fw: &str) {
    let p = format!("{}/../../../corpus/{fw}.fwsc", env!("CARGO_MANIFEST_DIR"));
    let Ok(pkg) = std::fs::read(&p) else {
        eprintln!("skipped: {p} not found");
        return;
    };
    let ms = 300;
    let mut x = machine(&pkg, false, ms).unwrap();
    let mut y = EngMachine::new(machine(&pkg, false, ms).unwrap(), true);
    while x.soc.periph.ms() < ms {
        x.run(5000).unwrap();
        y.run(5000).unwrap();
        assert_eq!(Snap::of(&x.cpu), Snap::of(&y.m.cpu), "{fw}: core 0 at {} ms", x.soc.periph.ms());
        assert_eq!(x.soc.periph.cycles, y.m.soc.periph.cycles);
    }
    assert!(ram(&mut x) == ram(&mut y.m), "{fw}: RAM differs");
    assert!(y.eng.stats.trans_insns > 0);
}

#[test]
fn hortator() {
    one("hortator-1.0.1");
}
#[test]
fn x0x() {
    one("x0x-1.3.1");
}
#[test]
fn sloop() {
    one("sloop-2.8.5");
}

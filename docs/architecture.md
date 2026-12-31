# Architecture

How the pieces fit together, from upstream fm1-emu to the port running on the Brick. For a shorter
account of what this project adds to fm1-emu, see [what-we-built.md](what-we-built.md).

```mermaid
flowchart TB
    subgraph upstream["fm1-emu (upstream, MIT)"]
        isa["fm1-isa<br/>instruction tables (unchanged)"]
        core["fm1-core<br/>decoder, micro-ops, interpreter, JIT"]
        soc["fm1-soc<br/>package loader, LCD, flash, peripherals, Machine"]
    end
    subgraph portcore["the port's core (build/core)"]
        pc["upstream 80943d6 + the port's changes<br/>(engine/core-vs-upstream-80943d6.patch)"]
    end
    subgraph eng["fm1-eng (our engine)"]
        tr["translator: upstream blocks to AArch64"]
        rt["dispatcher, linking, event stub, fault handler"]
        c1["core 1 on its own Engine (worker thread)"]
    end
    subgraph port["fm1-brick (engine/port/main.rs)"]
        ui["SDL2: picker, LCD, side column, help, button editor"]
        au["audio queue and pacing"]
        hub["hub client (curl)"]
        pre["preboot, run records, saves"]
    end
    upstream --> portcore
    portcore --> eng
    portcore --> port
    eng --> port
```

## Upstream base

[fm1-emu](https://github.com/joakimeriksson/fm1-emu) emulates the FM-1's dual-core SoC. It loads
`.fwsc` packages, models the peripherals (LCD, SPI flash, timers, audio link, key matrix, P33,
USB) and has an interpreter and an ARM64 JIT. This project uses three of its crates:

| Crate | How it is used |
|---|---|
| `fm1-isa` | Unchanged. |
| `fm1-core` | The engine's front end: fetch, decode, micro-ops (`Fast`), block building and pair analysis. `engine-api.patch` only makes these `pub`. The interpreter runs the rare ops the engine does not translate, and it is the test oracle. |
| `fm1-soc` | Package loader, LCD parser, SPI flash and saves, peripherals, the `Machine`. The engine calls it for every device access it does not handle inline. |

The port's core builds on upstream `80943d6`. The engine's own test workspace vendors an
upstream revision as its reference (`tools/vendor.sh`).

## The old engine: a patch stack on upstream

Before the engine, speed came from a series of patches to upstream's JIT and run loop: JIT and
code-layout changes, core 1 on its own thread (the worker), event paths, compiled `rep` loops,
core 1's stretches, faster first-run decoding, warm lists, and high-level emulation pieces (LCD
SPI transfers that end at once, key-scan pacing while the panel is quiet, TIMER4's count
computed in compiled code, core 1's spin hold). Those changes live on in the port's core.

That path never reached real time for every firmware, which led to the engine. It still exists
in the port as `FM1_ENGINE=upstream` ([configuration.md](configuration.md#engine-choice)).

## The engine (`fm1-eng`)

Source: `engine/fm1-eng/crates/fm1-eng/src/`.

| File | Role |
|---|---|
| `asm.rs` | AArch64 encoder, checked against llvm-mc (`tools/asmcheck.sh`) |
| `code.rs` | Code arena (256 MB) with W^X: `MAP_JIT` on macOS, `mprotect` on Linux, plus icache maintenance |
| `mem.rs`, `sys.rs` | One 4 GiB guest mapping (RAM, SRAM2 and the overlay shared with the Soc through memfd on Linux), and the signal handlers |
| `ctx.rs` | Context block, register plan, exit reasons |
| `trans.rs` | Translator: one upstream block to host code |
| `engine.rs` | Dispatcher, stubs and trampolines, helpers, linking, invalidation, fault handler, the `Host` trait |
| `run.rs` | `Machine` run loop around the engine, threaded core 1 (`run_core1`), core 1's lag |
| `harness.rs`, `prof.rs`, `bin/*` | Test machines, SIGPROF sampling, and the `lockstep`, `l0fuzz`, `bench`, `perfdiff`, `watchw`, `slicediff`, `divtrace`, `upcmp` and `asmcheck` tools |

Main techniques:

- **Guest registers pinned.** All 16 guest registers, sp and rets stay in host registers for the
  whole run. A guest RAM or XIP access is one or two host instructions with no range check.
- **Peripherals by fault and patch.** A memory access compiles as a plain load or store. The first
  time it hits a peripheral address, the SIGSEGV handler patches that site to call the I/O helper.
  Every site's slow path is generated with its block, so the handler never allocates.
- **Self-modifying code.** Each store checks the code-word flags of the address. A write to
  translated code drops the translations whose bytes changed.
- **Two modes, one translator.**
  - *Precise* (tests only): upstream's timing to the instruction, exact flags, interrupts taken
    where upstream takes them. It is state-identical to upstream's interpreter.
  - *Perf* (the port): checkpoints only at loop edges, calls, returns and computed jumps. Flags
    are made only where they are read. Interrupts and device events are delivered inside
    translated code through a shared event stub. An interrupt raised by `rti`, `sti`, an icfg pop
    or a store is taken at the next checkpoint.
- **Linking.** Blocks link directly. Returns use a return-address stack. Computed jumps go
  through a 64 K-entry lookup table. Rare ops run upstream's interpreter for one instruction (an
  "escape").
- **Core 1 on its own thread.** Core 1 runs as a second `Engine` on upstream's worker thread,
  over core 0's guest mapping, with a lag of at most 16,384 cycles behind core 0 (`CORE1_LAG`).
  The worker spins for 300 µs between jobs and then parks.
- **HLE pieces**, living in the port's core and kept on the engine: LCD SPI
  transfers, key-scan pacing while quiet, inline TIMER4, and core 1's spin hold. Core 0's
  wait-loop skip was dropped because the engine does not need it.
- **No per-firmware code.** Nothing in the engine, the core or the port looks for a particular
  firmware: every firmware runs the same way, at its own clock.

The core underneath is `build/core`: upstream `80943d6` plus the port's changes, recorded in
`engine/core-vs-upstream-80943d6.patch`.

On the Brick, the engine runs Hortator at 4.63 cycles per guest instruction, against upstream's
JIT at 11.31 (both PGO builds).

## The port (`fm1-brick`)

Source: `engine/port/main.rs`, which is authoritative. `port/main.rs` is a copy of it. The binary
takes the data folder as its argument. `port/FM-1.sh` starts it with `fm1/`.

Threads:

| Thread | Does |
|---|---|
| main (SDL) | Input, picker and drawing, the side column and help, the audio queue (SDL queue mode, 1024 frames) |
| `fm1-emu` | One per machine. It builds the machine, runs core 0 on the engine in steps of 100,000 instructions, paces the run against the audio queue, and sends LCD frames (at most 30 a second) |
| core 1 worker | Core 1 on its engine. Pinned to its own CPU by `FM1_CORE1_CPU` |
| `fm1-hub`, `fm1-get` | Reading the hub's list and downloading packages, through a `curl` or `wget` process |
| `fm1-midi` | Reads `/dev/snd/midiC*D*`. A USB MIDI keyboard or controller plays the panel's keys, and its CCs turn the knobs and hold the buttons as `fm1/midi.ini` says (by way of the SDL thread, so the port's own controls and the MIDI view know where they are); a computer on the USB-C port (the "FM-1 Brick" gadget `FM-1.sh` sets up) plays the keys, and the rest goes to MIDI IN |
| `fm1-usbaudio` | Feeds a copy of the audio to `aplay` on the USB audio gadget's sound card, for a computer on the USB-C port to record; a 120 ms ring, oldest dropped first |

Features:

- **Picker** with two tabs. LOCAL lists the `.fwsc` files in `fm1/firmware/`, the one used last
  first, with save date, how the firmware ran last time and hub status. HUB lists the hub's FM-1
  firmwares ([hub.md](hub.md)).
- **Preboot.** While the picker is shown, up to two firmwares boot behind it, muted, undrawn and
  without input. The one chosen last uses the emulator's CPUs. The other uses the remaining CPUs
  at a lower priority. Each one parks once its boot is over and it has stayed ahead of real time
  for two steady guest seconds. The chosen one resumes warm, and the other is dropped unsaved.
- **Run records and the watchdog.** `fm1.runs` remembers how each firmware ran (speed, or why it
  failed). A firmware that has drawn nothing and played nothing 20 s after its start is stopped
  and marked "does not run".
- **Saves.** A save is the 1 MiB flash image, one per package, named by the package's sha256. It
  is written when you leave the firmware, and only if the flash changed. Carry-over offers an
  earlier version's save to a new version of the same firmware
  ([CONTROLS.md](../port/CONTROLS.md)).
- **Controls in layers**, with per-firmware `.controls` files and an in-port editor
  ([CONTROLS.md](../port/CONTROLS.md)), designed in [UI-DESIGN.md](../port/UI-DESIGN.md). The
  picker is a carousel of cards with a HUB grid, drawn with the Barlow font (SIL OFL 1.1).
- **Warm lists** (`<sha>.warm`): what a session compiled, precompiled behind the picker next
  time. This only works on the upstream path. Engine sessions neither apply nor write them.
- **Logs.** `fm1.log` gets a report line every 5 s: speed, busy share, missed refills, audio
  queue, the longest stall, an `Engine:` line, and an audio level line. `FM-1.sh` keeps the last
  five logs.

The launcher `port/FM-1.sh` sets KNULLI's video driver (`mali`), raises the CPU cap to the chip's
maximum for the session and restores it on exit, pins the emulator and core 1 threads to CPUs 2
and 3, and turns preboot on.

# What this project adds to fm1-emu

**Summary.** [fm1-emu](https://github.com/joakimeriksson/fm1-emu) by Joakim Eriksson is the FM-1
emulator this project started from. It decodes the FM-1's instruction set and models its hardware
correctly, and that part is still used here. On the TrimUI Brick, its ARM64 JIT ran SHRUB at about
0.12× real time. This project added three things: its own execution engine, `fm1-eng`, which
replaces upstream's JIT and run loop; high-level emulation of the slow peripherals; and a complete
Brick port with its own UI, saves and firmware hub. With those, 10 of the 11 tested firmwares run in
real time on the Brick at the FM-1's real 240 MHz clock, with no firmware-specific tricks.

Everything here is measured on a TrimUI Brick (Cortex-A53 at 1.8 GHz) unless it says otherwise.
[history.md](history.md) lists each step with its numbers.

## Where upstream ends and this project begins

| Part | From | Status here |
|---|---|---|
| `fm1-isa`: instruction tables | fm1-emu | Used unchanged |
| `fm1-core`: fetch, decode, micro-ops (`Fast`), block building | fm1-emu | Used as the engine's front end. `engine-api.patch` only makes it `pub` |
| `fm1-core`: interpreter | fm1-emu | Runs the rare instructions the engine does not translate, and is the reference in tests |
| `fm1-core`: JIT (`jit_a64.rs`), `run_fast`, stretches | fm1-emu | **Replaced** by `fm1-eng` on the engine path |
| `fm1-soc`: package loader, LCD, SPI flash, audio DSP, P33, USB | fm1-emu | Used, with our changes (below) |
| `fm1-soc`: `Machine`, `par` (threads), peripherals | fm1-emu | Used with substantial changes: HLE, core 1's thread and the event paths. All the changes are in `engine/core-vs-upstream-80943d6.patch` |
| `fm1-live`, `fm1-plugin`, `fm1-web` (upstream's front ends) | fm1-emu | Not used |
| `fm1-eng`: the engine | this project | New |
| `fm1-brick`: the Brick port | this project | New |
| Test tools, corpus tools, profiling | this project | New |

The port's core is upstream commit `80943d6` with the port's changes; the engine's own tests
use `59842ca` (fm1-emu 0.6.0) as their reference. `fm1-isa` and the decoder follow upstream, so a
decoder fix upstream reaches the engine with no change on our side.

## What makes it fast

From the start to now, in the order it was built. Each step has its measured effect.

### 1. The old path: patches to upstream's JIT (deep1–deep14)

The first weeks' work, one patch per step (not in this repository). These were changes to
upstream's own JIT and run loop:

- Core 1 on its own thread, so the two emulated cores use two host CPUs.
- Faster event and interrupt paths, hot and cold code laid out apart, compiled `rep` loops.
- 5× faster decoding of code the first time it runs, and lists of code to compile ahead.
- A port-side audio queue and pacing that keep the sound going.

This took SHRUB from 0.12× to about 1.0×, and Baud Girl from 0.3× to 0.99×. But that path only
reached real time with shortcuts aimed at single firmwares, such as a lower guest clock for one. Seven of the other firmwares stayed at
0.35–0.66×, limited by how fast the JIT could run core 0. That is why the engine was built.

### 2. Our own engine, `fm1-eng`

A new translator from FM-1 code to ARM64, written for this project. It reuses upstream's decoder
but generates all host code itself. What makes it faster than upstream's JIT:

- **All guest registers live in host registers** for the whole run. Upstream's JIT keeps
  up to 11 in a register pool that it loads and stores each time a compiled unit is entered and left.
- **One 4 GiB guest mapping.** A guest memory access is one or two host instructions with no range
  check.
- **Peripherals by fault and patch.** A memory access is compiled as a plain load or store. The
  first time it hits a peripheral, a signal handler rewrites that one site to call the device
  model. Ordinary memory accesses pay nothing for the peripherals.
- **Flags only where they are read**, and checkpoints for interrupts only at loop edges, calls,
  returns and computed jumps.
- **Blocks linked directly**, a return-address stack, and a lookup table for computed jumps.

Result: on the Brick, Hortator runs at **4.63 host cycles per guest instruction, against 11.31 for
upstream's JIT** (both PGO builds), which takes it from 0.654× to 1.000× real time at 78 % CPU.

### 3. Core 1 on its own engine

The FM-1 has two cores. The second core now runs on its own engine instance on its own host thread,
at most 16,384 cycles behind the first. Without it, SHRUB v1.92 reaches 0.780×; with it, 1.000×.

### 4. High-level emulation of slow hardware (HLE)

Some peripherals cost far more to emulate cycle by cycle than what they do. They are now modelled
by what they do:

- LCD transfers over SPI finish at once instead of byte by byte.
- The key scan is paced down while no key changes.
- The TIMER4 counter is computed inside translated code.
- A core that is only waiting for another core is held, instead of running its wait loop. This is
  detected generically, not by recognising a firmware.

On the old path this gave the new SHRUB +47 %, and Baud Girl and stock the same speed with less
CPU (stock 92 % → 84 % busy). It is what lets the engine drop the per-firmware tricks.

### 5. More of the chip handled inside translated code (M2d)

Firmwares like X0X spent much of their time calling out to the device model for simple register
writes: the GPIO shift registers, P33, the ADC. Those writes now run in translated code and only
call out when a bit the chip reacts to changes (X0X: 938,000 calls a second down to about
120,000). `fmin`/`fmax`, interrupt-config access and block moves became native instructions, and
flash reads past the firmware image became plain loads. X0X went from 0.78× to 1.00×, OberVave
from 0.93× to 1.00×, and Melodee from 0.76× to 0.87×.

### 6. Bugs found and fixed on the way

- An interrupt raised inside an interrupt handler was taken one block late after `rti`. That caused
  Baud Girl's audio dropouts (M2c).
- Glued pairs of instructions that set flags were left with stale flags in perf mode (M2b).
- The stock firmware seemed to drop audio far more on the engine (75 against 7–10). Most of that was
  our counter: it took the very quiet fade at the end of each note for missing audio. A check on the
  samples themselves shows 2 missed blocks on the engine and 2 on upstream (M2d).

### 7. The port

- A profile-guided (PGO) build trained on the Brick with all eleven firmwares.
- CPU pinning: the two emulated cores on CPUs 2 and 3, and the CPU cap raised while the port runs.
- Preboot: the last firmware boots behind the picker, so it plays at once when you choose it.

## The result

× real time on the Brick, 60 s of played notes, every firmware at its real 240 MHz clock:

| Firmware | Upstream JIT with our deep1–14 patches | Engine |
|---|---|---|
| SHRUB v1.92 | 1.000 (only at a lower guest clock) | 1.000 |
| new SHRUB | 0.514 | 1.000 |
| Baud Girl FM-1+VA v102 | 0.926 | 0.990 |
| stock FM-1_015 | 0.967 | 0.994 |
| Hortator 1.0.1 | 0.646 | 1.000 |
| Felucca 1.8.5 | 0.619 | 1.000 |
| SLOOP 2.8.5 | 0.519 | 1.000 |
| DX747 0.1 | 0.496 | 0.999 |
| OberVave 3.9 | 0.509 | 0.999 |
| X0X 1.3.1 | 0.457 | 0.999 |
| Melodee 1.6.1 | 0.350 | 0.867 |

The middle column is **not** plain upstream. It already includes our deep1–deep14 work. Plain
upstream fm1-emu was only measured on the Brick at the very start: SHRUB at 0.117× in a benchmark
with upstream's dual-core JIT (an older upstream commit, `badaa01`). Plain 0.6.0 has not been
measured for each firmware on the Brick.

## How we know it still behaves like the FM-1

- The engine has a precise mode that steps the same state as upstream's interpreter, instruction for
  instruction. It ran identical to upstream for 60 guest seconds on the Mac. A one-hour soak on the
  Brick of the fault handler was also identical.
- A random-instruction test compares the engine against upstream's interpreter for each
  instruction form.
- The port uses perf mode, which is faster and changes when interrupts are taken by a few
  instructions. That is tested by listening and by comparing audio, not by state. See
  [testing.md](testing.md).

## What is not done

- Melodee does not reach real time yet (0.87×). X0X is at real time with little CPU to spare.
- Only eleven firmwares are tested.

## The port, beyond speed

Upstream's front ends are for the desktop, a plugin and the web. The Brick port is new: a firmware picker,
controls mapped to the Brick in layers with per-firmware layouts and an editor, presets carried
over to a new firmware version, run records and a watchdog, USB MIDI input, and a client for The
Firmware Hub. See [architecture.md](architecture.md#the-port-fm1-brick) and
[CONTROLS.md](../port/CONTROLS.md).

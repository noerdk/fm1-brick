# History

From the development log. Speeds are × real time on the Brick unless marked
otherwise. "Bench" is the headless benchmark with held notes, and "port" is the real port.
"Played notes" means a scripted note every 250 ms, a heavier load than held notes.

| Date | Step | Key result |
|---|---|---|
| 2026-12-08/09 | **Benchmark**: upstream fm1-emu's ARM64 JIT built as a static benchmark for the Brick, plus the first KNULLI port | SHRUB 0.117× with upstream's dual-core JIT, 0.145× after the first instruction-level changes |
| 2026-12-10/11 | **Brick JIT work and threaded port**: `fm1-brick1..3`, core 1 on a worker thread, the emulator on its own thread in the port, CPU at 1.8 GHz | First port test: SHRUB 0.52–0.96×, Baud Girl 0.30–0.52×. An AOT experiment for SHRUB was stopped. |
| 2026-12-11 | **deep1**: event paths, longer core 1 lag | SHRUB 0.95 → 0.96× (1.02× at a 160 MHz guest clock), Baud Girl 0.61 → 0.67× |
| 2026-12-11 | **deep2–4**: hot/cold JIT layout, inline P33, Baud Girl's ceiling measured | Bench SHRUB 0.98 → 1.14×, Baud Girl 0.68 → 0.73×. Core 0 alone needs ~1.19 host s per guest s for Baud Girl. SHRUB at 160 MHz holds 1.00× in the port. |
| 2026-12-12 | **deep5–8**: event-path micro-ops, two inexact shortcuts for one firmware, PGO port build, compiled `rep` loops, port audio fixes | Port under played notes: SHRUB 0.99–1.01×, Baud Girl 0.93–0.97× (with its inexact tricks) |
| 2026-12-12 | **Preboot and deep10**: firmwares boot behind the picker, decoding of first-run code 5× faster, session logs | SHRUB's first 5 s after a choice: 0.93 → 0.99× |
| 2026-12-12/13 | **deep11–14 and hle1**: core 1's stretches, warm lists, layered controls and the hub, a corpus of 11 firmwares on upstream 0.6.0, high-level emulation pieces | Baud Girl port 0.90 → 0.99× (deep11). Melodee bench 0.12 → 0.30× (deep14). On the old engine, X0X, SLOOP, OberVave, Felucca and Hortator stayed core-0 bound at 0.42–0.66×. That led to the new engine. |
| 2026-12-13 | **Engine M0** (Mac): translator, pinned registers, fault-and-patch I/O, precise and perf modes | Gate G0 passed: 2.77 / 4.23 / 3.24 host instructions per guest instruction (Hortator / X0X / SLOOP, target ≤ 4.5). Lockstep identical over 60 guest s. |
| 2026-12-13 | **M1**: Linux half (memfd, `mprotect` W^X, signal handlers), Hortator on the Brick | Hortator 1.000× at 78–82 % busy (upstream 0.67×). 4.63 cycles per guest instruction against upstream's 11.31. 1 h fault-handler soak on the Brick: all identical. |
| 2026-12-13 | **M2**: all 11 firmwares on the engine, core 1 on upstream's worker, no per-firmware switches | Faster than upstream for 7 of 11 (Hortator and Felucca real time). Slower for SHRUB v1.92, Baud Girl, stock and DX747. |
| 2026-12-13 | **M2b**: core 1 on its own engine | SHRUB v1.92, new SHRUB, Hortator, Felucca and SLOOP at 1.000× at 240 MHz. Baud Girl and stock keep up but drop audio (14 and 86 missed refills, against upstream's 2 and 10). |
| 2026-12-13 | **M2c**: Baud Girl's dropouts fixed (an interrupt raised in an ISR was taken a block late), speed work | Baud Girl 0.991× with upstream's 3 missed refills. DX747 0.60 → 1.00×, Melodee 0.59 → 0.76×, X0X 0.72 → 0.80×. Stock still misses 75 refills against 7–10. |
| 2026-12-13 | **Port UI**: carry presets over to a new firmware version, per-firmware button layouts with an editor, design for the next scheme and launcher |On the M2c engine ([CONTROLS.md](../port/CONTROLS.md)). |
| 2026-12-13/14 | **M2d**: I/O handled in translated code, more native instructions, flash past the image mapped; a sample-based missed-audio check | X0X 0.78 → 1.00×, OberVave 0.93 → 1.00×, Melodee 0.76 → 0.87×. Stock's 75 "missed refills" were mostly the old counter: by the new check it misses 2, the same as upstream. |
| 2026-12-14 | **New controls and graphical picker**, merged with M2d | No cost to audio. |
| 2026-12-16 | **Hub-styled picker** (makers' pictures, own LCD screen), **LEDs** on by default in colours mixed for the LEDs, slider direction fixed | SHRUB 1.00x, 0 missed; Baud Girl 0.99-1.00x, 3 missed in 60 s, as before. |
| 2026-12-16 | **USB MIDI and audio device**: on a computer's USB-C port the Brick is "FM-1 Brick", played over MIDI and recorded over USB audio | Tested with a Mac; the Brick stays at 1.00x real time, 0 missed. |
| 2026-12-30 | **v1.0.0: the play screen as the FM-1's panel**: the 14 buttons as tiles with live LEDs, a KNOBS / KEYS strip (eight scales), zoom, Latency and Sound (USB DAC) in the port menu, partial redraws | SHRUB V2.68 1.00x, 0 missed, emulator 81–83 % busy; a note or knob click redraws in 4–6 ms on the Brick. |
| 2026-12-30 | **v1.1.0: upstream merged** (fm1-emu `80943d6` into the port's core), SEL for SCL, KEYS in NAVIGATE, artwork for the ports list | Lockstep against upstream `80943d6` SAME on all eleven firmwares; the Brick stays at 1.00x |
| 2026-12-30 | **v1.1.1: first public source release**: the old path's per-firmware shortcuts removed, preboot floor 7 s for every firmware | Lockstep SAME on all eleven firmwares from a clean checkout; engine behaviour identical to 1.1.0; on the Brick as fast as 1.1.0 or faster (PGO build) |
| 2026-12-31 | **v1.2.0: the Smart Pro, MIDI CC and the MIDI view**: nullband's Smart Pro layout in the same binary, a real FM-1 running CTL-1 as the controller, `midi.ini`, the firmware folder watched | With sound on a Brick Pro: as fast as 1.1.1 or faster on all six firmwares; Baud Girl's clicks gone with Latency: Stable |
| 2026-12-31 | **v1.2.1: updates over the air, the CPU held at its top clock, Latency per firmware**: SELECT in the picker updates the port from its GitHub releases (checked, with the version before kept); `FM-1.sh` keeps KNULLI's governor from slowing the cores between the emulator's runs | Baud Girl v102 and 1.0.3 with the default Latency: the sound queue never ran empty in 105 s (11-12 times before); the other firmwares as fast or faster |
| 2026-12-31 | **v1.2.2: the timer count without divides**: translated code reads the chip's timer with a multiply and a shift at 240 MHz; the first release installed through the port's own updater | CoralFlower 8.1 0.72x → 0.80x, SHRUB 2026-12-13 0.87x → 0.93x, the others 1.00x |
| 2027-01-01 | **v1.2.3: waits on the timer skipped exactly**: a translated loop that only reads the chip's timer and plain memory is run out in one step, up to the next device event, with the same results as running it round by round | CoralFlower 8.1 0.80x → 1.00x, SHRUB 2026-12-13 0.93x → 1.00x, the others 1.00x with the same or less CPU |


The old path (deep1–deep14) was a series of patches to upstream's JIT. It is not in this
repository: the engine replaced it, and it relied on per-firmware shortcuts.

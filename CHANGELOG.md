# Changelog

All notable changes to FM-1 for the TrimUI Brick. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/).

Releases before 1.1.1 were made while the project was developed in a private repository. Their
entries are kept here as history; 1.1.1 is the first release from this repository.

## [1.2.3] - 2027-01-01

### Changed
- Exact skip of guest loops that spin on the chip's timer count. When a translated loop only reads
  the timer, plain RAM and its own registers, and has no stores, the engine works out how many rounds
  it will run before its exit condition changes, then jumps the guest clock forward by those rounds in
  one step. The skip stops at the next device event and at the end of the current slice. Registers,
  flags, memory, cycle counts, interrupt timing and audio are bit-identical with the skip on or off
  (checked over 60 guest seconds). Set `FM1_WAIT_SKIP=0` to turn it off, or `FM1_WAIT_SKIP=check` to
  run without skipping and report each prediction that would have been wrong.

  | Firmware (Brick Pro, sound on, notes played) | 1.2.2 | this build |
  |---|---|---|
  | CoralFlower 8.1 | 0.80x, CPU 99% | 1.00x, CPU 90% |
  | SHRUB 2026-12-13 | 0.92x, CPU 99% | 1.00x, CPU 83% |

  Other firmwares tested (Baud Girl v102 and 1.0.3, SHRUB 2026-12-12, V2.68, v1.92 and V2.90) run
  at the same speed with the same or lower CPU use.

## [1.2.2] - 2026-12-31

### Changed
- Faster reads of the chip's timer count in translated code. At the chip's 240 MHz clock the
  engine now gets the count with a multiply and a shift instead of two 64-bit divides, which are slow on
  the Brick's Cortex-A53. The result is the same for every input, and other clocks keep the
  divides. Firmwares that wait on the timer in a tight loop gain the most:

  | Firmware (Brick Pro, sound on, notes played) | 1.2.1 | 1.2.2 |
  |---|---|---|
  | CoralFlower 8.1 | 0.72-0.73x | 0.79-0.80x |
  | SHRUB 2026-12-13 | 0.87-0.88x | 0.93x |
  | Baud Girl v102 and 1.0.3, SHRUB 12-12, V2.68, v1.92, V2.90 | 1.00x | 1.00x |

### Tested
- RAM, both cores' registers and the audio were bit-identical with and without the change over
  15-20 guest seconds for CoralFlower, SHRUB 2026-12-13, SHRUB V2.90 and Baud Girl v102.
- Lockstep against the interpreter gave the same result before and after.
- asmcheck against llvm-mc passed for 105 instructions, including the new `umulh`.
- A unit test compares the fast count with the divided one.
- The first release to reach the port through its own updater (1.2.1's SELECT).

### Known issues
- CoralFlower 8.1 is still below real time. About half its core-0 work is a wait on the timer
  inside an interrupt handler, which cannot be skipped exactly yet.
- SHRUB 2026-12-13 is now limited by the FM-1's second core.

## [1.2.1] - 2026-12-31

### Added
- Updates over the air ([docs/updates.md](docs/updates.md)). SELECT in the picker shows this
  version and the latest release on GitHub (asked at most once a day while the picker is shown;
  `updates = off` in `ui.ini`: only when asked). A downloads the new release, keeps it only if
  its size, its SHA-256 (in `SHA256SUMS` and GitHub's digest) and its binary's version are the
  release's, and unpacks only the launcher and the port's own files. Firmware, saves and settings
  are never written. Install now restarts FM-1 with it. `FM-1.sh` puts the files in place and keeps
  the ones they replace. A new version that ends with an error in its first 15 s is put back by
  itself, and Y goes back by hand.
- `fm1/VERSION` in the release zip, and `fm1-brick-version=<version>` in the binary, which
  `tools/package-release.sh` checks.

### Fixed
- Baud Girl's clicks with the default Latency. `FM-1.sh` now holds the CPU at its top clock while
  the port runs: it raises `scaling_min_freq` along with the maximum, and puts both back on the
  way out, the minimum first. KNULLI's governor (schedutil, one clock for all four cores) had
  lowered the clock while the emulator slept between its runs, and the next run took 8-12 ms
  instead of 3. The guest work was the same; a per-thread profile of slow and normal runs was
  identical. `FM1_CPU_FLOOR=0` turns it off. Stable is no longer needed for Baud Girl.

### Changed
- Latency is now kept for each firmware: the port menu's Latency row sets it for the firmware
  playing, so Baud Girl (FM-1+VA) can stay on Stable while the others stay on Balanced. A
  firmware without its own setting uses `latency` in `ui.ini` as before (`latency.<sha256's
  first 16>` holds a firmware's own).
- The picker's footer shows SELECT Updates.

### Tested
- On the Mac: the update module's tests (versions, which zip entries go where, SHA256SUMS and
  GitHub's answer, unpacking stored and deflated zips). Then the updater through `FM-1.sh` with a
  `file://` release of a test version 1.2.2:
  - downloaded, put in place and started, with the firmware and `ui.ini` unchanged;
  - Y back to 1.2.1;
  - a version that exits at once, put back by itself;
  - a zip with one byte changed, refused with nothing changed.
- Picker and update panel renders on the Brick and the Smart Pro layouts.
- On a Brick Pro, in a test folder with the installed port untouched:
  - GitHub's real API was asked: 1.2.0 latest, so 1.2.1 is up to date;
  - a `file://` 1.2.2 was downloaded, put in place by `FM-1.sh` under the device's shell, and
    started;
  - Y went back to 1.2.1, the binaries byte for byte;
  - the real data and the installed `FM-1.sh` were unchanged, and the CPU limits came back to
    408/1608 MHz.
- The CPU floor on a Brick Pro: the release binary of 1.2.0, Balanced, sound on, steady 105 s:

  | Baud Girl | queue empty | missed refills | speed | slow runs (over 6 ms) |
  |---|---|---|---|---|
  | v102, before | 11 | 10 | 0.995x | 1,185 |
  | v102, CPU held | 0 | 10 | 1.000x | 22 |
  | 1.0.3, before | 12 | 10 | 0.992x | |
  | 1.0.3, CPU held | 0 | 10 | 1.000x | |

  The six other firmwares, 60 s each, were as fast or faster with it. SHRUB 2026-12-13 stays at
  0.879x: it is short of CPU even at the top clock. The missed refills are the same on upstream
  fm1-emu and on a Mac at 35 % load, so they are the firmware's own timing, not the host.

### Known issues
- SHRUB 2026-12-13 runs below real time (0.88x with sound): it is short of CPU even at the top
  clock, which needs engine work.
- Updates over the air start with this version: 1.2.0 and older are updated by hand once.
- Releases are trusted through HTTPS and this repository's GitHub releases; they are not signed
  with a key of their own.

## [1.2.0] - 2026-12-31

### Added
- The TrimUI Smart Pro (1280x720), from nullband's fork
  ([nullband/fm1-smart-pro](https://github.com/nullband/fm1-smart-pro)). One binary serves both
  handhelds: the port takes the Smart Pro's layout on a 16:9 display, or as `FM1_DEVICE` says.
  On the Smart Pro:
  - The FM-1's screen at 3x, the full height, in the middle, with the controls on both sides.
  - The screen is enlarged with smooth edges (`engine/port/smooth.rs`, after AMD's FSR 1 under
    its MIT licence, now in the release).
  - Barlow for all text, the KEYS notes where the Smart Pro's buttons are, and no F1/F2 or stick
    clicks in the help, the editor or the button map (the Smart Pro has none).
- `FM1_DEVICE` (`smartpro` or `brick`) and a `Device:` line in `fm1.log`.
- MIDI CC support for USB MIDI controllers. `fm1/midi.ini` (written with the defaults the first
  time a controller is found) maps CCs to the FM-1's eight knobs (absolute or one of three
  relative modes) and its 14 buttons; program changes turn PRESETS, aftertouch presses the held
  keys, and listed channels (10 at first) and every CC not mapped go to the firmware's MIDI IN.
  The defaults are those of [CTL-1](https://github.com/charlesvestal/fm1-ctl), so a real FM-1
  running CTL-1 plays the Brick: keys, knob banks A and B, PRESETS and drums.
- The MIDI view: while a controller is plugged in, the FM-1's screen as big as it fits and, in
  place of the on-screen buttons, the controller's knobs and their CCs, its latest messages and
  the keys it holds. It comes and goes with the controller; View in the port menu cycles it with
  the other two, and `midi_view = off` in `ui.ini` keeps it from coming by itself.
- The picker notices the firmware folder changing while FM-1 runs: a `.fwsc` copied in, replaced
  or deleted (over SSH, or on the SD card's share) is listed within a few seconds while the picker
  is shown, and at once on the way back from a firmware. A file still being copied is left until
  it holds still for 2 s, and a package replaced under the same name is booted again, not the
  copy booted ahead from the old file. The panels about one firmware (info, delete, carry-over)
  are never changed under you.
- The first 32 MIDI messages and what each did go to `fm1.log` (`MIDI: CC74 52  KNOB1 +3`).
- [docs/midi.md](docs/midi.md): which cable goes in which port, a real FM-1 with CTL-1 (and
  using it to try firmware after firmware on the Brick without flashing the FM-1), the MIDI
  view, `midi.ini`, the computer link and what to look for when nothing happens; a Smart Pro
  section in `port/CONTROLS.md`.

### Changed
- The computer link keeps working as before with a controller plugged in: what a computer sends
  over the "FM-1 Brick" device plays the keys and goes to MIDI IN, without `midi.ini`, and does not
  count as a controller for the MIDI view.
- `FM-1.sh` sets `XDG_RUNTIME_DIR` to `/var/run` when it is not set, so FM-1 started from a shell
  over SSH has sound (EmulationStation sets it; without it PipeWire cannot be reached and the
  port played nothing).
- Taken in from the fork with these differences: the Brick's layout, fonts and buttons are
  unchanged (its screens render byte for byte as in 1.1.1); the sound setting keeps its saved
  name (`output = brick` in `ui.ini`), and only the menu shows "Smart Pro". The fork's
  `#[inline(never)]` on the engine's `ensure_mem` is not taken in; the engine is unchanged.

### Tested
- On the Mac: every screen the port renders (`FM1_RENDER`: play, KEYS, FUNCTION, help, zoom,
  menu), the picker (LOCAL, info, HUB, no firmware, the first-run help) and the button editor,
  for both devices. The Brick's are byte for byte 1.1.1's, the Smart Pro's byte for byte the
  fork's.
- On the Mac, MIDI: the reader's unit tests (`cargo test midi::`: notes, running status, clocks,
  sysex, the knob CCs, MASTER, program changes, drums and bend through, aftertouch, the parse of
  `midi.ini`), and a firmware played from a FIFO standing in for a controller, on both layouts:
  the MIDI view came when it was opened and went when it closed.
- On a Brick Pro, with MIDI: the release's PGO profile trained on this code (5 firmwares, 60 s
  each, a stand-in controller on a FIFO for the first 30 s; 0 hash mismatches), the MIDI view
  coming and going with it on the device, and every firmware at 1.1.1's speed or better, 60 s of
  played notes each (1.1.1 in brackets): FM-1+VA 1.00x, 76%, 1 missed (1.00x, 76%, 2), SHRUB 12-12
  1.00x, 65% (1.00x, 67%), SHRUB 12-13 0.91x (0.89x), SHRUB V2.68 1.01x, 93% (1.02x, 94%), SHRUB
  v1.92 1.01x, 97% (1.01x, 99%), SHRUB V2.90 1.00x, 71%, 0 missed (the same).
- On a Brick Pro, an FM-1 running CTL-1 in the back USB-C port and a Mac in the lower one at the
  same time: the Brick found "CTL-1 FM-1" and came up in the MIDI view, its keys played with their
  velocity and its PRESETS knob turned the presets; the Mac's notes played the keys, and its CC 74
  and program change went to the firmware's MIDI IN. CTL-1's knob CCs on a device are not checked
  yet (the reader's handling of them is, in the unit tests and from the FIFO).
- The speed runs above were made without sound reaching the speaker (the test script lacked
  `XDG_RUNTIME_DIR`; the emulator still made all its audio, and both builds ran the same way).
  Again with sound, on a Brick Pro, the release binary against 1.1.1's, 60 s of played notes each:
  FM-1+VA v102 0.994x (1.1.1: 0.992x), SHRUB 2026-12-12 1.000x (1.000x), SHRUB 2026-12-13 0.873x
  (0.848x), SHRUB V2.68 1.000x (0.999x), SHRUB v1.92 1.000x (0.973x), SHRUB V2.90 0.999x (1.000x).
- The firmware folder's watch on the Mac (a file copied in while the picker is shown, while a
  firmware plays, and replaced under the same name) and on a Brick Pro (a file copied in while
  the picker is shown: listed within seconds). The release binary was built after it, from the
  same PGO profile; only the picker's own code is outside the profile, and the speeds with sound
  above are this binary's.
- Baud Girl (FM-1+VA v102) with sound, 2 minutes each: Balanced let the Brick's audio queue run
  dry 15 times (71 ms in all), Stable 5 times (16 ms); 11 late refills by the firmware with both.
  By ear on a Brick Pro, Stable takes away the clicks heard with Balanced.

### Known issues
- Baud Girl (FM-1+VA v102) clicks now and then with the default Latency (Balanced). **Fix:** in
  the port menu (MENU), set Latency to **Stable**; it takes effect when a firmware next starts,
  and costs about 60 ms more delay (a buffer twice as big, and 40 ms more lead). Latency is one
  setting for every firmware for now; a later release keeps it per firmware, and works on the
  moments where the firmware itself runs late.
- SHRUB 2026-12-13 runs below real time (about 0.87x with sound).
- The Smart Pro, and a MIDI controller on a Brick or Smart Pro, have not been tried by us on a
  device with this release (the Smart Pro layout is nullband's, tried on one Smart Pro).
- The others are as in 1.1.1.
- On a Brick Pro, before MIDI: a PGO profile trained on the Smart Pro code (5 firmwares, 60 s
  each, 0 hash mismatches), and every firmware at 1.1.1's speed: FM-1+VA 1.00x (76% of a core),
  SHRUB 12-12 1.00x, SHRUB V2.68 1.00x, SHRUB v1.92 1.00x, SHRUB 12-13 0.91x (1.1.1: 0.89-0.92x),
  and the new SHRUB V2.90 1.00x (72%, 0 missed).

## [1.1.1] - 2026-12-30

### Changed
- The first public source release. The code is 1.1.0's without the old emulation path's
  per-firmware shortcuts, which only took effect with `FM1_ENGINE=upstream`. The engine, the
  default for every firmware, never used them.
- A firmware booting behind the picker counts as ready from 7 s of guest time for every firmware
  (`FM1_PREBOOT_MIN_MS`; it was 5 s for most).
- The release binary is built with profile-guided optimisation, like 1.1.0's. The profile is
  trained on firmware runs and is not published; `docs/building.md` shows how to make your own.
- `engine/port/build.sh` rewrites Cargo's registry path in the binary (`/cargo/registry/src`), so
  no build machine's home folder ends up in it.

### Tested
- On the Mac, from a clean checkout by the steps in `docs/building.md`: the core patch applies
  to upstream `80943d6`, the port builds with `--locked`, the engine is SAME in lockstep against
  upstream on all eleven corpus firmwares (3 guest s each), and its tests pass.
- Against 1.1.0's source, the port's engine gives the same lockstep logs and the same instruction
  counts on both cores.
- On a Brick Pro, the release binary (PGO-built) against 1.1.0's, five firmwares in turn with
  played notes: FM-1+VA v102 and SHRUB 2026-12-12 at 1.00x with both; SHRUB v1.92 1.04-1.06x
  (1.1.0: 1.01x), SHRUB V2.68 1.00-1.10x (1.05x), SHRUB 2026-12-13 0.88-0.91x (0.88x).

### Known issues
- SHRUB 2026-12-13 runs below real time (about 0.9x), as in 1.1.0.
- The others are as in 1.1.0 below.

## 1.1.0 - 2026-12-30

### Added
- Artwork for the ports list: a cover (`port/art/cover.png`, image and thumbnail) and a marquee
  (the logo alone), made in Blender by `port/art/cover.py`, with a `gameinfo.xml` entry and a
  description. The release zip carries them in `ports/fm1/`.

### Changed
- The port's core is merged with upstream fm1-emu master (`80943d6`, 72 commits since `59842ca`):
  upstream's new instruction coverage (MAC forms, packed arithmetic, carry rotates, binary16,
  the table executors), interpreter fixes and the rep-loop exit rule. The core's old JIT
  (`jit.rs`, used only with `FM1_ENGINE=upstream` or `FM1_ENG_CORE1=0`) stays the port's own; upstream's
  rewrite of it is not taken. The patch is now `engine/core-vs-upstream-80943d6.patch`.
- The button printed SEL on the FM-1 is now called SEL on the play screen and in the docs (it
  was SCL, Felucca's name for it, as upstream renamed it). Control files that say `SCL` still
  work.
- In NAVIGATE (the slider down), a tap on R2 now hands the buttons to KEYS, as in PLAY. Before,
  the strip showed KEYS but the buttons still navigated.

### Tested
- On the Mac: the engine in lockstep against upstream `80943d6`, SAME on all eleven corpus
  firmwares (3 guest s each); the engine's tests pass; speed is unchanged (within 1%).
- On the Brick: SHRUB and Baud Girl v102 at 1.00x real time with 0 missed refills (emulation
  67-75% busy), both the release build and the PGO build; NAVIGATE + R2 plays KEYS.

### Known issues
- The core's old JIT fails upstream's new test
  `a_compiled_branch_to_a_rep_loops_end_leaves_the_loop` (a branch from inside a rep loop to
  the loop's own end): its compiled rep loops (`FM1_JIT_REP`) and another path leave the loop
  running. Upstream `59842ca`, which the earlier core was built on, had this bug too (upstream's
  commit `06f7dd0` fixed it for upstream's own JIT). The port runs both cores on the new engine,
  which is not affected; the old JIT runs only with `FM1_ENGINE=upstream` or `FM1_ENG_CORE1=0`. Upstream's
  `a_rep_loop_compiled_whole_matches_the_interpreter` also fails, but only on its check of how
  much runs as whole compiled loops, a feature of upstream's JIT that the port's doesn't have.

## 1.0.0 - 2026-12-30

The first release. It bundles everything built since the first benchmark in December 2026; the
newest work is listed first.

### Added

**The play screen as the FM-1's panel**
- The FM-1's screen in the middle and its 14 buttons as tiles on both sides, in the synth's own
  order. Each tile shows the Brick buttons that press it, and a dot that lights as the firmware
  lights that button's LED.
- A bottom strip with the eight knobs (SELECT, PRESETS, ALGORITHM, KNOB1-4, MASTER): left/right
  choose, up/down turn, and the pointer moves as you turn. PRESETS is chosen at the start.
- **KEYS:** tap R2 to switch the strip to eight notes of a scale, played with the D-pad and the
  face buttons. Eight scales: MAJOR, MINOR, DORIAN, MIXOLYDIAN, PENTATONIC, MINOR PENT, BLUES,
  CHROMATIC. L2 + R2 changes the root and the scale.
- **Zoom:** R2 + SELECT, or View in the port menu, shows the FM-1's screen alone at 768 px.

**Port menu**
- **Latency:** Balanced (as before), Stable (twice the buffer, for firmwares that click) or Fast
  (about 25 ms less delay).
- **Sound:** the Brick's output, a USB DAC or headphones, or both at once.
- Both settings are kept in `fm1/ui.ini`. `FM1_AUDIO_SAMPLES`, `FM1_AUDIO_OUT` and
  `FM1_AUDIO_DEVICE` override them.

**USB**
- The Brick as a USB MIDI instrument: "FM-1 Brick" on a computer, played from a DAW.
- USB audio to the computer, so a DAW can record the Brick's sound over the same cable.
- USB MIDI keyboards plugged into the Brick play the firmware.

**Firmware picker**
- **LOCAL:** firmware packages from `fm1/firmware/`, each with its own screen as you last left it.
- **HUB:** every FM-1 firmware on The Firmware Hub, downloaded from its maker's GitHub release,
  checked against the list's SHA-256 and installed into LOCAL. Updates and withdrawn versions are
  marked.
- The picker is styled after the hub (its colours, cards with the makers' pictures).
- Preboot: the firmwares used last boot behind the picker.
- Preset carry-over to a new version of the same firmware.

**Controls**
- Layers on the shoulders: L2 FUNCTION, R2 knobs, L2 + R2 keyboard. A help map appears when one
  is held.
- Function buttons stay down while held; R2 latches them, and a tap on L2 lets every latch go.
- Brick Pro: sticks turn the knobs, F1 goes back to the picker, F2 latches, and the slider picks
  PLAY or NAVIGATE.
- Per-firmware button layouts, with an on-device editor.
- The F1/F2 LEDs show REC.

**Engine**
- `fm1-eng`, a translating engine for FM-1 code on ARM64, with core 1 on its own thread and I/O
  handled in translated code. Ten of the eleven firmwares tested run at full speed at 240 MHz,
  with no per-firmware tricks.
- `FM1_RENDER=<folder>` draws the UI's pictures for the documentation, without a firmware.

### Changed
- Only the parts of the screen that changed are drawn and uploaded. A note or a knob click costs
  4–6 ms on the Brick instead of a 14 ms full redraw.
- The documentation was reorganised.

### Known issues
- Melodee 1.6.1 runs at 0.87× real time.
- X0X 1.3.1 keeps up at 97–98 % CPU, so a heavy pattern may still fall behind.
- Only eleven firmwares have been tested. Hub firmwares that were never run here are marked
  "untested here"; one that draws nothing and plays nothing for 20 s is stopped and marked
  "does not run".
- With the slider in NAVIGATE, a tap on R2 shows the KEYS strip, but the face buttons still
  navigate.
- The release binary is built without profile-guided optimisation, because the profiles are
  trained on firmware runs and are not published. The speeds in the README come from a PGO build,
  so the release may need a little more CPU. This binary was built from the same source as the
  PGO build that was tested on a Brick Pro on 2026-12-30 (SHRUB V2.68 at 1.00x, 0 missed), but it
  has not itself been run on a device yet.
- Upstream fm1-emu has 72 commits since the core this release is built on (`59842ca`); they are
  not merged yet.

[1.2.3]: ../../releases/tag/v1.2.3
[1.2.2]: ../../releases/tag/v1.2.2
[1.2.1]: ../../releases/tag/v1.2.1
[1.2.0]: ../../releases/tag/v1.2.0
[1.1.1]: ../../releases/tag/v1.1.1

# Testing

Upstream fm1-emu is the reference. The engine is correct if it does what upstream does: exactly
in precise mode, and by function (screens, notes, controls, saves) in perf mode. Speed is
measured on the Brick with the real port.

All of this needs your own firmware files in `build/` (the "corpus"; eleven firmwares were used
here). None are in the repository.

## Levels

| Level | Tool | What it compares |
|---|---|---|
| L0 op differential | `l0fuzz [trials] [sequences]` (engine bin) | Each encoding the corpus contains, alone and in random sequences of 2–6, from random register, flag and memory states. Translated code against upstream's interpreter: registers, flags, construct state, clock, all of RAM. `FM1_L0_PERF` runs it in perf mode, and `FM1_L0_KINDS` limits it to some op kinds. |
| L1 lockstep | `lockstep <pkg> <guest ms> [chunk] [ram every]`, `tools/l1-corpus.sh` | The engine in **precise mode** against upstream's `Machine` interpreted, same package and played notes. Full state of both cores every 10,000 instructions, and RAM, SRAM2 and the overlay byte for byte at intervals. A divergence is re-run and bisected (`divtrace`). |
| L2 function | the port, run twice | The engine in **perf mode** against upstream exact, by function (below). |
| L3 soak | `lockstep` with `ENG_FLUSH_EVERY` | Long runs, and the fault handler under load on the Brick (below). |
| Brick port runs | the port with `FM1_TEST_KEYS` or `FM1_TEST_SCRIPT` | The port on the device: speed, load, dropouts, stalls, sound. |

Diagnosis tools for differences between perf and precise mode (engine bins): `perfdiff` (perf
against precise), `watchw` (a watched memory word), `slicediff` (two slicings of the same run).

## L2: by function

Each firmware runs several workloads (chord, played notes, MIDI, a panel run with button taps and
encoder bursts) on both sides, and each check passes or fails:

| Check | Pass when |
|---|---|
| screens | LCD frames at fixed moments are identical. |
| notes | Every upstream onset has one in the engine's run within 5 ms, with no extra ones, and the level 50 ms after each onset is within 0.5 dB (90th percentile). Some firmwares' onsets are chaotic under any timing change, so a result is **TIMING** (accepted) when the engine differs from upstream no more than upstream at 241 MHz differs from itself. |
| input | The LCD frames after each input step of the panel run are equal. |
| flash | The flash image at the end of the panel run is equal. |
| refills | Missed audio refills: the engine's count is at most upstream's. |
| soak | S guest seconds of random input: the engine runs to the end, misses no more refills than upstream, and sounds like upstream in the last 10 s. |

Last results: screens, notes, input and flash pass or are TIMING for all eleven firmwares. One
input step in 19 is known to be flaky on two of them. 300 s soaks with core 1 on its own thread
miss no more refills than upstream.

## L3: soak on the Brick

`lockstep` runs natively on the Brick (`tools/brick-build.sh`). With `ENG_FLUSH_EVERY=1000` the
code arena is flushed every 10 M guest instructions, so every block is translated again and every
I/O site faulted and patched again. The longest run was 5 × 12 min: 2,940 flushes, 247,040 faults
handled, every segment state-identical.

## Brick port runs

The port prints a line every 5 s to its log (`fm1/fm1.log` on the device). A run waits 25 s in
the picker (so preboot happens), then plays the chosen firmware with scripted played notes
(`FM1_TEST_KEYS=play`, a note every 250 ms, with `FM1_AUTOSTART=<index>`), and the windows from 20 s
after the choice are read ("steady"):

| Reported | Meaning |
|---|---|
| × real time | Mean and minimum of the `Performance:` lines |
| busy | Share of the emulator thread's time spent emulating. Under 100 % means there is headroom. |
| missed refills | Audio halves the firmware did not refill in time, upstream's `refill` detector. Misses while the output is near silent are counted apart, since the detector over-counts them. |
| empty | ms the device's audio queue was empty |
| longest stall | The longest single run of the emulator thread, in ms |
| core 0 / core 1 M/s | Guest instructions a second per core |
| audio | Mean and peak level in dBFS and the number of note onsets: confirms that the run actually made sound |

Upstream is measured in the same session with `FM1_ENGINE=upstream`, so both sides share the
same binary and conditions.

### Scripted input: `FM1_TEST_SCRIPT`

`FM1_TEST_SCRIPT="<ms>:<what>;<ms>:<what>;…"` sends input at that many ms after the program
starts (the picker and a running firmware alike), through SDL's event queue. `<what>` is:

- a button's name (`up down left right A B X Y L1 R1 L2 R2 start select menu L3 R3 F1 F2`) for a
  60 ms press, with `+` or `-` after it for the press or the release alone;
- `lx=<v>` (`ly`, `rx`, `ry`): a stick axis to v (-32768..32767);
- `slider=0` or `slider=1`: the slider;
- `shot=<path>`: what is on the screen, as a BMP;
- `lcd`: a hash of the LCD and what was sent to the firmware, in the log;
- `quit`: ends the program.

This works on the Mac build with SDL's dummy drivers as well as on the Brick.

## Brick safety rules

The Brick is someone's device with someone's saves. Test runs here followed these rules:

- **Never while the user's port runs.** Nothing starts while `fm1-brick` or another session's test
  process runs. During a run, a watchdog checks every 0.25 s. If the SSH session is gone, or
  `fm1-brick` appears (the user starts FM-1), it kills the run. In the second case the run is
  also marked INVALID.
- **One session at a time.** Every SSH call takes `/tmp/fm1-brick-lock` on the device (`mkdir`)
  and releases it after. A busy device is polled every 60 s for up to 30 min. A lock older than
  15 min with no `fm1-` process running is treated as stale.
- **Test copies only.** Binaries, scripts, data folders and logs use a per-session prefix
  (`fm1-test-*`). Runs use a copied data folder with its own saves, never the real `fm1/saves`.
- **EmulationStation is paused** with `SIGSTOP` for a run and continued with `SIGCONT` on every
  exit path: normal end, the watchdog's abort, and a lost SSH session.
- **The CPU cap is restored.** A run raises `scaling_max_freq` to the maximum and puts the old
  value back on every exit. The cap is checked after each run.
- **Saves are checksummed.** The test copy's saves are hashed before and after each run: a firmware
  booted behind the picker and not chosen must not change its save. The installed `FM-1.sh`,
  `fm1-brick`, `fm1.last`, saves and firmware are hashed at the start and end of a session, and
  must match.
- **Cleanup.** Every test file is removed at the end of a session.
- **Credentials stay out of the repository.**
- **Nothing from firmware is committed.** Firmware, saves, profiles trained on firmware runs,
  audio captures and logs stay in `build/`, which git ignores.

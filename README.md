<div align="center">

<img src="docs/images/banner.jpg" alt="FM-1 on two Brick Pro-style handhelds, white and black, over a neon synthwave grid">

# FM-1 for the TrimUI Brick

**Run M-VAVE FM-1 synthesizer firmwares in real time on a handheld.**
Load your own firmware from the SD card, or browse and install firmwares from
[The Firmware Hub](https://thefirmwarehub.com) right on the device.

[![Release](https://img.shields.io/badge/release-v1.2.2-42f5f5?style=flat-square)](CHANGELOG.md)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-5fe3a1?style=flat-square)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-KNULLI%20%C2%B7%20Brick%20%2F%20Brick%20Pro%20%2F%20Smart%20Pro-f2c46d?style=flat-square)](#install)
[![Rust](https://img.shields.io/badge/rust-stable-ff7a59?style=flat-square)](docs/building.md)
[![Firmwares tested](https://img.shields.io/badge/firmwares%20tested-11-a39a94?style=flat-square)](#compatibility)

[Install](#install) · [Features](#features) · [MIDI](#connecting-midi) · [Controls](#controls) · [Compatibility](#compatibility) · [Build](#build-from-source) · [Docs](#documentation) · [Changelog](CHANGELOG.md)

</div>

---

FM-1 for the TrimUI Brick is a KNULLI port that turns the Brick, the Brick Pro and the TrimUI
Smart Pro into an M-VAVE FM-1. It runs the synth's firmware on its own engine, `fm1-eng`, which translates FM-1 code to
ARM64 on the fly, so ten of the eleven firmwares tested run at full speed, at their real 240 MHz
clock. Around the FM-1's screen it draws the synth's panel: its 14 buttons with their LEDs, its
knobs, and a keyboard you play with the D-pad and face buttons. On the Smart Pro the FM-1's
screen fills the middle of the 1280x720 display, enlarged with smooth edges, with the controls on
both sides.

> **No firmware is included.** You bring your own `.fwsc` packages, or download them through the
> HUB tab straight from their makers' releases.

## Features

### Local and remote firmware

- **LOCAL:** drop `.fwsc` update packages into `ports/fm1/firmware/` and they appear in the
  picker, each with the picture of its own screen as you last left it. Files copied in, replaced
  or deleted while FM-1 runs are picked up by themselves.
- **HUB (remote):** the HUB tab lists every FM-1 firmware on
  [The Firmware Hub](https://thefirmwarehub.com), with its maker, version, licence and
  description. Press A and the port downloads the package from the maker's GitHub release,
  checks its size and SHA-256 against the list, and installs it into LOCAL. Updates and withdrawn
  versions are marked. The list is read at most once a day, and nothing about you or the device
  is sent ([docs/hub.md](docs/hub.md)).
- **Updates over the air:** SELECT in the picker shows the latest release; A downloads it,
  checks its SHA-256 and installs it, keeping the version before to go back to
  ([docs/updates.md](docs/updates.md)).
- **Preboot:** the firmwares you used last boot behind the picker, so choosing one is instant.
- **Preset carry-over:** move your saved presets to a new version of the same firmware.

### Plays like the hardware

- **Real time:** a translating engine with core 1 on its own thread runs firmwares at their real
  clock, with no per-firmware tricks ([what makes it fast](docs/what-we-built.md)).
- **The panel around the screen:** the FM-1's 14 buttons as tiles, laid out as on the synth, each
  with the Brick buttons that press it and an LED that lights as the firmware lights it.
- **KNOBS and KEYS:** tap R2 to switch the bottom strip between eight knobs (left/right choose,
  up/down turn) and eight notes of a scale (MAJOR, MINOR, DORIAN, MIXOLYDIAN, PENTATONIC,
  MINOR PENT, BLUES, CHROMATIC).
- **Layers on the shoulders:** L2 gives the FM-1's function buttons, R2 the knobs, both together
  the keyboard's root and scale. Function buttons stay down while held, and R2 latches them.
- **Zoom:** R2 + SELECT shows the FM-1's screen alone, as big as it fits.
- **Brick Pro:** the sticks turn the knobs, F1 goes back to the picker, F2 latches, and the
  slider switches between PLAY and NAVIGATE.
- **Smart Pro:** the same zip on a TrimUI Smart Pro: the FM-1's screen fills the height of its
  1280x720 display, enlarged with smooth edges, its sticks turn the knobs, and in KEYS each note
  is drawn where its button is.
- **Your own layout per firmware:** remap any button in an on-device editor, saved next to the
  firmware's save.

### Sound and MIDI

- **USB MIDI keyboard or controller:** plug one into the Brick and play the firmware. Notes play
  the keys with their velocity, knobs (MIDI CCs) turn the FM-1's eight knobs and can hold its
  buttons, as `fm1/midi.ini` says, and program changes turn PRESETS.
- **A real FM-1 as the controller:** with [CTL-1](https://github.com/charlesvestal/fm1-ctl) on an
  FM-1, its keys, knobs and PRESETS play the firmware on the Brick, with no setup. Flash the FM-1
  once and try firmware after firmware on the Brick from the FM-1's own panel
  ([how](docs/midi.md#use-case-try-firmwares-on-the-brick-play-them-on-the-fm-1)).
- **MIDI view:** while a controller is plugged in, the on-screen buttons make room for the FM-1's
  screen at 768x768 and a panel with the knobs and their CCs, the latest messages and the held keys.
- **The Brick as a USB MIDI instrument:** connected to a computer, it shows up as "FM-1 Brick",
  and a DAW plays it.
- **USB audio to the computer:** record the Brick's sound over the same cable.
- **USB DAC or headphones:** send the sound to a USB-C DAC instead of the Brick's output, or to
  both at once.
- **Latency setting, per firmware:** Balanced, Stable (for firmwares that click) or Fast
  (about 25 ms less delay).

How to cable a controller and a computer, the CTL-1 setup and `midi.ini`:
[docs/midi.md](docs/midi.md).

## Screenshots

<table>
<tr>
<td width="50%"><img src="docs/images/brick-front-white.jpg" alt="The KEYS strip on a white handheld"></td>
<td width="50%"><img src="docs/images/brick-desk-black.jpg" alt="The FUNCTION layer, the device on a desk"></td>
</tr>
<tr>
<td><img src="docs/images/ui/play-knobs.png" alt="The play screen with the knob strip"></td>
<td><img src="docs/images/ui/play-keys.png" alt="The play screen with the KEYS strip"></td>
</tr>
<tr>
<td><img src="docs/images/ui/function.png" alt="L2 held: the FM-1's function buttons"></td>
<td><img src="docs/images/ui/help-knobs.png" alt="The help map of the R2 layer"></td>
</tr>
<tr>
<td><img src="docs/images/ui/zoom.png" alt="Zoom: the FM-1's screen alone"></td>
<td><img src="docs/images/ui/menu.png" alt="The port menu"></td>
</tr>
<tr>
<td><img src="docs/images/ui/midi.png" alt="The MIDI view: the FM-1's screen at 768x768, the controller's knobs, messages and keys"></td>
<td></td>
</tr>
</table>

On the Smart Pro:

<table>
<tr>
<td width="50%"><img src="docs/images/smart-pro/play-knobs.png" alt="The Smart Pro's play screen with the knobs"></td>
<td width="50%"><img src="docs/images/smart-pro/play-keys.png" alt="The Smart Pro's play screen with the KEYS notes where its buttons are"></td>
</tr>
<tr>
<td><img src="docs/images/smart-pro/midi.png" alt="The Smart Pro's MIDI view"></td>
<td></td>
</tr>
</table>

<sub>The screens are drawn by the port itself (`FM1_RENDER`), with a made-up synth screen where a
firmware's LCD would be, so no firmware's screen is shown. The device is a 3D model in the style
of a Brick Pro ([docs/images/device/handheld.py](docs/images/device/handheld.py)), without its
maker's names and logos. The banner at the top puts two of those renders on the ports-list
artwork's scene ([port/art/cover.py](port/art/cover.py)).</sub>

## Install

You need a TrimUI Brick, Brick Pro or Smart Pro running [KNULLI](https://knulli.org). The same zip
works on all of them: the port takes the Smart Pro's layout when the display is 16:9
(`FM1_DEVICE` sets it by hand, [docs/configuration.md](docs/configuration.md)).

1. Download `FM-1-Brick-v1.2.2.zip` from the [latest release](../../releases/latest).
2. Unzip it onto the SD card's `roms/` share, so that you get `roms/ports/FM-1.sh` and
   `roms/ports/fm1/`. On the device the folder is `/userdata/roms/ports`.
3. Put your firmware packages (`.fwsc`) into `roms/ports/fm1/firmware/`, or skip this step and
   use the HUB tab later (it needs Wi-Fi).
4. In EmulationStation, update the game lists, then open **FM-1** under **Ports**.
5. Optional, for the cover art in the list: PortMaster picks up `ports/fm1/gameinfo.xml` itself.
   Without it, run this once over SSH while EmulationStation is running (it merges the entry
   into the list EmulationStation keeps, which then saves it):

   ```sh
   sed 's#\./#/userdata/roms/ports/#g' /userdata/roms/ports/fm1/gameinfo.xml |
     curl -s -X POST -H 'Content-Type: application/xml' --data-binary @- http://127.0.0.1:1234/addgames/ports
   ```

The port keeps its saves, logs and settings in `ports/fm1/`
([docs/configuration.md](docs/configuration.md)). To update: from 1.2.1 on, press SELECT in the
picker ([docs/updates.md](docs/updates.md)). Older versions need `FM-1.sh` and `fm1/fm1-brick`
replaced by hand once. Your firmware and saves stay as they are either way.

## Connecting MIDI

On a Brick Pro, each of its two USB-C ports has its own job:

| Port | Plug in | For |
|---|---|---|
| on the back | an FM-1 with CTL-1 (its USB-C cable), a USB MIDI keyboard (an OTG adapter for a USB-A plug), or a USB DAC | playing the Brick from a controller; the Brick is USB host |
| lower (the charging port) | a computer, with a USB-C data cable | "FM-1 Brick" as a MIDI instrument and audio input in a DAW, and charging |

Both can be used at the same time. Plug a controller in before or after starting FM-1; the MIDI
view comes up when it is found. A controller in the lower port, or a computer in the back port,
does nothing. Tested on a Brick Pro with an FM-1 running CTL-1 and a Mac; the Brick and the Smart
Pro have not been tried with a controller yet. Everything else:
[docs/midi.md](docs/midi.md).

## Controls

| Brick | Nothing held (KNOBS) | Tap R2 (KEYS) | Hold L2 (FUNCTION) | Hold R2 | Hold L2 + R2 |
| --- | --- | --- | --- | --- | --- |
| D-pad up / down | turn the knob | E / D | GLO / SEL | turn the knob | scale |
| D-pad left / right | choose a knob | C / F | ALGORITHM | ALGORITHM | root key |
| Y X B A | four notes | G B A C | EDIT ENV FX LFO | KNOB1–4 | four notes |
| L1 / R1 | OCT- / OCT+ | OCT- / OCT+ | ARP / SEQ | MASTER | octave |
| START / SELECT | PLAY / HOME | PLAY / HOME | REC / SAVE | PLAY / zoom | menu / HOME |

MENU opens the port menu (help, customize buttons, mode, view, latency, sound, back to the
firmwares). Hold L2 or R2 for a moment and a map of that layer appears. The full reference,
including per-firmware layouts, is in [port/CONTROLS.md](port/CONTROLS.md).

On the Smart Pro the buttons are the same, without F1/F2 (MENU's "Back to the firmwares" does
F1's job) and without stick clicks. Its sticks turn KNOB1–4, and in KEYS each note is drawn where
its button is.

## Compatibility

Measured on a Brick (KNULLI, 1.8 GHz while the port runs) with the PGO-built port: 60 s of played
notes each, steady state from 20 s after the firmware was chosen, every firmware at its real
240 MHz clock. "Missed" counts audio blocks the firmware did not write in time.

| Firmware | Speed (× real time) | Missed audio | Status |
|---|---|---|---|
| SHRUB v1.92 | 1.000 | 0 | ✅ |
| new SHRUB | 1.000 | 0 | ✅ |
| SHRUB V2.90 | 1.000 | 0 | ✅ (72 % CPU) |
| Baud Girl FM-1+VA v102 and 1.0.3 | 1.000 | 10 in 105 s (the same on upstream fm1-emu) | ✅ from 1.2.1 (the CPU held at its top clock, below) |
| stock FM-1_015 | 0.994 | 2 | ✅ |
| Hortator 1.0.1 | 1.000 | 0 | ✅ |
| Felucca 1.8.5 | 1.000 | 0 | ✅ |
| SLOOP 2.8.5 | 1.000 | 0 | ✅ |
| DX747 0.1 | 0.999 | 0 | ✅ |
| OberVave 3.9 | 0.999 | 0 | ✅ |
| X0X 1.3.1 | 0.999 | 0 | ✅ (at 97–98 % CPU) |
| Melodee 1.6.1 | 0.867 | 0 | ⚠️ does not keep up yet (measured before 1.2.2) |
| SHRUB 2026-12-13 | 0.93 | – | ⚠️ 0.87 before 1.2.2; short of CPU on the FM-1's second core |
| CoralFlower 8.1 | 0.80 | – | ⚠️ does not keep up yet (0.72 before 1.2.2) |

**Clicks in a firmware?** From 1.2.1, `FM-1.sh` holds the CPU at its top clock while the port
runs. KNULLI's governor used to lower the clock while the emulator slept between its runs, and
the run after that took up to three times as long. With the default Latency (Balanced), Baud
Girl's sound queue then ran empty about 11 times in 2 minutes; held at the top clock, it never
did, for v102 or 1.0.3 (a Brick Pro with sound, 2026-12-31). This costs some battery while FM-1
runs, and `FM1_CPU_FLOOR=0` turns it off. If a firmware still clicks, open the port menu (MENU)
while it plays and set **Latency** to **Stable**. That gives a bigger audio buffer, for that firmware only,
from its next start, with about 60 ms more delay. Baud Girl still misses about 10 audio blocks in
105 s of its own; upstream fm1-emu misses them at the same moments, so engine speed is not the
cause. SHRUB 2026-12-13 (0.93x from 1.2.2) and CoralFlower 8.1 (0.80x) are short of CPU even at
the top clock; Latency cannot help them.

The Smart Pro has the Brick's chip. Its layout was tried on one Smart Pro (the Smart Pro S is
untested); there, the LCD's smoothing also takes time, and the heaviest firmwares can drop sound.
`FM1_MHZ=180` in `FM-1.sh` runs the FM-1 slower and can help.

A firmware from the hub that was never run here is marked "untested here". If it draws nothing
and plays nothing for 20 s, the port stops it and marks it "does not run". See
[Known issues](CHANGELOG.md#known-issues).

## Build from source

The port is cross-built on a Mac (Apple silicon) for `aarch64-unknown-linux-gnu` with Rust and
Zig as the linker. The short version:

```sh
# the core: upstream fm1-emu 80943d6 with this repository's patch, in build/core
# the build tree: engine/port/ copied into build/port, with core -> ../core
build/port/build.sh                         # a plain release build
build/port/build.sh "-Cprofile-use=…"       # a PGO build (train your own profile)
```

[docs/building.md](docs/building.md) has every step, the tools and the PGO recipe. On a Mac the
same source builds a desktop version for testing (`cargo build --release`, SDL2 from Homebrew),
and `FM1_TEST_SCRIPT` drives it from a script ([docs/testing.md](docs/testing.md)).

## Documentation

| Document | What it covers |
|---|---|
| [port/CONTROLS.md](port/CONTROLS.md) | Every control, the port menu, the Smart Pro, per-firmware layouts, USB audio |
| [docs/midi.md](docs/midi.md) | MIDI: cabling, a real FM-1 with CTL-1, the MIDI view, `midi.ini`, the computer link, troubleshooting |
| [docs/hub.md](docs/hub.md) | The Firmware Hub client and the rules it follows |
| [docs/updates.md](docs/updates.md) | Updates over the air: what is checked, going back, the files |
| [docs/configuration.md](docs/configuration.md) | `FM1_*` switches and the files in `fm1/` |
| [docs/what-we-built.md](docs/what-we-built.md) | What this project adds to fm1-emu and what makes it fast |
| [docs/architecture.md](docs/architecture.md) | How the pieces fit: upstream, the engine, the port |
| [docs/building.md](docs/building.md) | Cross-building for the Brick, PGO, Mac builds |
| [docs/testing.md](docs/testing.md) | How correctness and speed are checked, and the rules for testing on a device |
| [docs/history.md](docs/history.md) | Timeline from the first benchmark to the current release |
| [port/UI-DESIGN.md](port/UI-DESIGN.md) | Design of the controls, the picker and the play screen |
| [engine/README.md](engine/README.md) | What the engine snapshot in `engine/` contains |

## FAQ

**Does this include any firmware?** No. The repository and the release contain no firmware, no
saves and nothing made from firmware. Load packages you got from their makers, or use the HUB tab.

**Does it work on other handhelds?** It is built for the TrimUI Brick and Brick Pro (1024 × 768)
and the TrimUI Smart Pro (1280 × 720) on KNULLI, all Cortex-A53. Other ARM64 Linux handhelds with
SDL2 may work but are untested.

**Can I try firmwares without flashing my FM-1 each time?** Yes: put CTL-1 on the FM-1 once,
plug it into the Brick, and play every firmware on the Brick from the FM-1's keys and knobs,
switching in seconds ([docs/midi.md](docs/midi.md#use-case-try-firmwares-on-the-brick-play-them-on-the-fm-1)).
Check a firmware on the hardware before you keep it there: this is emulation, and a few of the
firmwares tested do not keep up yet.

**Is it the real firmware or a recreation?** The real firmware, emulated: the port runs the
firmware's own code on an emulated FM-1. It starts from Joakim Eriksson's
[fm1-emu](https://github.com/joakimeriksson/fm1-emu).

**Does it write anything to my FM-1?** No. It never talks to a hardware FM-1; saves stay on the
Brick.

## Contributing

Bug reports, firmware test results and pull requests are welcome. Please read
[CONTRIBUTING.md](CONTRIBUTING.md) first; it explains how to report a firmware that misbehaves
without sharing the firmware itself. This project follows a [code of conduct](CODE_OF_CONDUCT.md).
Security issues: see [SECURITY.md](SECURITY.md).

## Credits and licences

- **Allan Noer**, © 2026, MIT licence: everything in this repository not listed below as
  someone else's. That covers the `fm1-eng` engine, the Brick port and its UI, preset carry-over,
  per-firmware layouts, the Firmware Hub client, the test tools, the device model, and all
  changes to fm1-emu recorded in the patch files.
- **nullband**: the Smart Pro's layout, its LCD smoothing (`engine/port/smooth.rs`) and its
  buttons, from <https://github.com/nullband/fm1-smart-pro>, taken in with their agreement.
- **AMD FidelityFX Super Resolution 1**, MIT licence, © 2021 Advanced Micro Devices: the Smart
  Pro's LCD smoothing follows its EASU and RCAS filters, written anew for the CPU
  (`licenses/FidelityFX-FSR-LICENSE`; the release includes it).
- **fm1-emu** by Joakim Eriksson, MIT licence, © 2026 Joakim Eriksson:
  <https://github.com/joakimeriksson/fm1-emu>. The engine reuses its `fm1-isa` crate unchanged and
  builds on `fm1-core` and `fm1-soc`, with the changes recorded in
  `engine/fm1-eng/engine-api.patch` and `engine/core-vs-upstream-80943d6.patch`. Any binary you
  distribute must carry fm1-emu's licence text (`licenses/fm1-emu-LICENSE`; the release includes it).
- **Firmwares** belong to their makers and are not part of this repository. The port shows each
  hub firmware's maker and repository.
- **The Firmware Hub**: the port uses its firmware list (`catalog.json`), licensed CC BY 4.0. The
  HUB tab credits it: "Firmware list: The Firmware Hub - https://thefirmwarehub.com", the licence,
  and what was changed (FM-1 entries only, texts cut to fit).
- **Fonts**: Barlow and Press Start 2P, both SIL Open Font License 1.1 (`port/font/`).
- **The play screen's layout** takes its idea from Roam-FM1's play screen
  (<https://aliencharm.github.io/Roam-FM1/>); none of its code is used.
- Rust crates: `sdl2`, `sha2`, `font8x8`, and `libc` in the engine.

M-VAVE, FM-1, TrimUI, Brick, Smart Pro and KNULLI are names of their owners. This project is not affiliated
with or endorsed by any of them.

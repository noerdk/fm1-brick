# MIDI: controllers, a real FM-1, and a computer

The port speaks MIDI in two directions over USB:

- **Into the Brick:** a USB MIDI keyboard or controller plugged into the Brick plays the firmware.
  Its notes play the FM-1's keys, its knobs (MIDI CCs) turn the FM-1's knobs, and while one is
  plugged in the screen can show a MIDI view instead of the on-screen buttons. A real FM-1 running
  the CTL-1 controller firmware is such a controller, set up out of the box.
- **From a computer:** while FM-1 runs, the Brick is a USB MIDI instrument, "FM-1 Brick", and a
  USB audio input carrying its sound. A DAW plays it and records it over one cable.

Both can be used at the same time on a Brick Pro.

## Use case: try firmwares on the Brick, play them on the FM-1

Flashing an FM-1 takes a computer, the maker's installer and a few minutes for each firmware, and
you get one firmware at a time. With [CTL-1](https://github.com/charlesvestal/fm1-ctl) on the FM-1
and the FM-1 plugged into the Brick, you flash the FM-1 once and then try any number of firmwares
on the Brick, played from the FM-1's own keys and knobs, switching between them in seconds.

**What you need:** an FM-1, a Brick Pro (the setup below was tested on one), the FM-1's USB-C
cable, and optionally a computer and a second USB-C data cable to record what you hear.

**Set up once**

1. Install CTL-1 on the FM-1 with its web installer
   ([charlesvestal.github.io/fm1-ctl/install](https://charlesvestal.github.io/fm1-ctl/install/)).
   CTL-1's manual says how to put M-VAVE's firmware back later.
2. Silence the FM-1's own sound, so you only hear the Brick: on CTL-1 press EDIT (the Sound page)
   and turn KNOB 1 to **Off**. While you are there, turn KNOB 3 from Volume to controller **76**:
   then CTL-1's MASTER knob turns the Brick's MASTER (`cc 76 = MASTER` in `midi.ini`).
3. Put the firmwares you want to try into `roms/ports/fm1/firmware/` on the Brick's SD card, or
   install them from the HUB tab (Wi-Fi).
4. Plug the FM-1 into the Brick Pro's USB-C port on the back. For recording, plug the computer
   into the lower one.

**Try firmwares**

1. Start FM-1 from the Ports menu and choose a firmware in the picker. The MIDI view shows its
   screen at 768 x 768 next to the knobs and the messages.
2. Play it from the FM-1: the keys, KNOB1-4 (bank A), SELECT, PRESETS, ALGORITHM and MASTER (bank
   B on CTL-1's knobs; FX or SELECT on CTL-1 switches banks), PRESETS for its presets. The
   firmware's own buttons (FX, EDIT, HOME, ...) are on the Brick's buttons as always; hold L2 for
   them ([CONTROLS.md](../port/CONTROLS.md)).
3. To try the next one, MENU on the Brick, then "Back to the firmwares" (F1 on a Brick Pro), and
   choose another. The two used last boot behind the picker, so going back and forth between two
   firmwares opens them at once; any other takes a few seconds to boot.

**What makes it quick**

- No flashing between firmwares: the FM-1 keeps CTL-1, the Brick runs each firmware's own code.
- Every firmware keeps its own save (its presets and settings) beside it on the SD card, so
  switching back finds it as you left it. A new version of a firmware can take a copy of the
  older one's save when you first choose it (the picker asks; the old save is only read).
- The picker shows each firmware's screen as you last left it, and the HUB tab marks updates.
- New builds go straight in: copy a `.fwsc` into `roms/ports/fm1/firmware/` while FM-1 runs and
  the picker lists it (below), with no restart.
- With a computer in the lower port, record every firmware into the DAW from "FM-1 Brick"'s audio
  input to compare them, playing the same part on the FM-1.
- `fm1.log` tells whether a firmware keeps up on the Brick (its `Performance:` lines) and stops
  one that draws and plays nothing for 20 s, marking it "does not run" in the picker.

**Good to know**

- A firmware copied into `firmware/` while FM-1 runs (over SSH, `scp`, or the SD card's share)
  shows up in the picker by itself: within a few seconds while the picker is shown, and as soon
  as you go back to it from a firmware. Copy a new build of your own over the old file, with the
  same name, and the picker takes the new one (its save, kept under the package's checksum, is
  then that of a new firmware: the picker offers to carry the old build's over).
- This is emulation. Most firmwares tested run in real time, a few do not keep up yet
  ([Compatibility](../README.md#compatibility)); one that does not keep up sounds slower or drops
  sound on the Brick, not on an FM-1. Before you put a firmware on your FM-1 for good, or ship
  one you made, check it on the hardware.
- The firmware's MIDI OUT does not leave the Brick, and the FM-1's screen shows CTL-1, not the
  firmware (the firmware's screen is on the Brick).

## Cabling

The Brick is USB host for a controller (it powers it and reads it, as a computer would) and USB
device for a computer (the computer is the host). A port can only be one of the two at a time,
and two hosts or two devices joined by a cable do nothing. So which port a cable goes in matters.

### Brick Pro (two USB-C ports)

```
                      ┌──────────────── Brick Pro ────────────────┐
 FM-1 with CTL-1 ─────┤ USB-C on the back      (host: controllers, │
 or a MIDI keyboard   │                         a USB DAC)         │
                      │                                            │
 computer ────────────┤ lower USB-C            (device: the        │
 (DAW, charging)      │                         computer link,     │
                      │                         and charging)      │
                      └────────────────────────────────────────────┘
```

| Port | What goes in it | Cable |
|---|---|---|
| The USB-C port on the back | A MIDI controller or keyboard (an FM-1 with CTL-1, a USB MIDI keyboard), or a USB DAC | The controller's own USB cable: USB-C to USB-C for an FM-1, or a USB-C (male) to USB-A (female) adapter for a keyboard with a USB-A plug |
| The lower USB-C port (the one you charge from) | A computer, for MIDI from the computer and the Brick's sound on the computer | A USB-C data cable (charge-only cables carry no data) |

The back port powers what is plugged into it from the Brick's battery. The FM-1 draws little, but
a long session drains the battery faster; with a computer in the lower port the Brick charges at
the same time.

An FM-1 in the lower port does not work: both ends wait for the other to be host (the Brick's log
shows the port turning host for a moment and back). A computer in the back port does not work
either: both ends are hosts.

Status (2026-12-31, a Brick Pro on KNULLI): an FM-1 with CTL-1 in the back port and a Mac in the
lower port at the same time. The Brick found "CTL-1 FM-1", its keys played with their velocity
and its PRESETS knob turned the presets; the Mac's notes played the keys, and its CCs and
program changes reached the firmware's MIDI IN.

### Brick and Smart Pro

Not tried yet with a controller. The rule is the same: the port the controller is in has to be
USB host. Where there is a single USB-C port, a USB-C OTG adapter or cable (USB-C male to USB-A
female, with the controller's USB-A cable) tells the device to be host, and the controller and the
computer link cannot be used at the same time. Please report what you find.

## Playing the Brick from a controller

1. Plug the controller into the Brick (the back port on a Brick Pro). It can be plugged in before
   or after FM-1 starts, and unplugged and plugged in again: the port looks for MIDI devices
   every 2 seconds.
2. Start a firmware. When the controller is found, the screen switches to the MIDI view (below)
   and `fm1.log` says `MIDI: reading /dev/snd/midiC1D0 (<its name>; fm1/midi.ini)`.
3. Play. What a controller does, as `fm1/midi.ini` says (the defaults):

| From the controller | On the FM-1 |
|---|---|
| Notes | the FM-1's keys, with their velocity (F3, MIDI note 53, to G5; notes outside are moved by octaves) |
| Aftertouch (poly or channel) | pressure on the held keys |
| CC 74, 71, 1, 7 | KNOB1, KNOB2, KNOB3, KNOB4 |
| CC 73, 72, 75 | SELECT, PRESETS, ALGORITHM |
| CC 76 | MASTER |
| Program change | turns PRESETS by as many steps as the program number moved |
| Channel 10 (drums) | the firmware's MIDI IN, as it is |
| Every other CC, pitch bend, clock | the firmware's MIDI IN, as it is |

The Brick's own buttons keep working as always, so you can play from both at once.

### A real FM-1 as the controller (CTL-1)

[CTL-1](https://github.com/charlesvestal/fm1-ctl) by Charles Vestal turns an FM-1 into a USB
(and Bluetooth) MIDI controller: its keys, knobs and buttons send MIDI instead of making sound.
With it, the FM-1's own panel plays the firmware on the Brick.

1. Install CTL-1 on the FM-1 with its web installer
   ([charlesvestal.github.io/fm1-ctl/install](https://charlesvestal.github.io/fm1-ctl/install/),
   Chrome or Edge, the FM-1 on a computer by USB). Either package works over USB: `ctl-usb` or the
   one with Bluetooth.
2. Plug the FM-1 into the Brick Pro's back port with a USB-C cable. It shows up as
   "CTL-1 FM-1".
3. Start a firmware on the Brick and play the FM-1.

`midi.ini`'s defaults follow CTL-1's own CC numbers. CTL-1's KNOB 1-4 send CCs in four banks
(FX or SELECT on CTL-1 moves to the next bank; its screen shows which):

| On CTL-1 | It sends | On the Brick |
|---|---|---|
| Keys | notes, velocity, aftertouch with Touch on | the keys, with velocity and pressure |
| KNOB 1-4 in bank A | CC 74, 71, 1, 7 | KNOB1, KNOB2, KNOB3, KNOB4 |
| KNOB 1-4 in bank B | CC 73, 72, 75, 76 | SELECT, PRESETS, ALGORITHM, MASTER |
| KNOB 1-4 in banks C and D | CC 16-19, 20-23 | the firmware's MIDI IN (give them a job in `midi.ini`) |
| PRESETS | program change | PRESETS, a step for each program |
| ENV | CC 64 (sustain) | the firmware's MIDI IN |
| LFO | CC 1, up to 127 and back | KNOB3 (the same CC as bank A's KNOB 3): turned up and back |
| REC | all notes off | the firmware's MIDI IN |
| PLAY, the clock | MIDI start / stop, clock | the firmware's MIDI IN |
| The sequencer's drums | notes on channel 10 | the firmware's MIDI IN |
| ALGORITHM | (sets CTL-1's MIDI channel) | nothing: every channel but 10 is mapped |
| MASTER | (CTL-1's own volume) | nothing |
| Its other buttons | (open CTL-1's pages) | nothing |

CTL-1 sends where a knob is (Absolute) unless set otherwise, and the port turns an encoder by the
change between two values, so nothing jumps. A CTL-1 knob stops at 0 and 127, though, and so does
the encoder it turns that way. For knobs without ends, set CTL-1's Setup page, Knobs, to
**Relative 1** (GLO, then SELECT three clicks, or two in the USB version; KNOB 1 to Relative 1) and
put `mode = rel1` in `midi.ini`. To keep LFO off KNOB3, give bank A's KNOB 3 another CC on CTL-1
(hold FX, turn KNOB 3) and the same number to `cc … = KNOB3` in `midi.ini`.

## The MIDI view

| Brick (1024 x 768) | Smart Pro (1280 x 720) |
|---|---|
| ![The MIDI view on the Brick: the FM-1's screen at 768 x 768 at the left, the knobs, messages and keys at the right](images/ui/midi.png) | ![The MIDI view on the Smart Pro: the knobs at the left, the FM-1's screen in the middle, the messages and keys at the right](images/smart-pro/midi.png) |

<sub>Drawn by the port (`FM1_RENDER`) with a made-up synth screen in place of a firmware's.</sub>

While a controller is plugged in, the play screen leaves the on-screen buttons out and uses the
room for the FM-1's screen and the controller:

- the FM-1's screen as big as it fits: 768 x 768 on the Brick (3.2 times the FM-1's 240 x 240,
  against 2.1 times with the buttons), the full height on the Smart Pro;
- the controller's name and the firmware's;
- the FM-1's eight knobs with the CC numbers that turn them; KNOB1-4 light while they turn;
- the latest messages and what each did (`CC74 52  KNOB1 +3`, `PC 5  PRESETS +1`,
  `CC64 127  thru`);
- the FM-1's 27 keys, the held ones lit (from the controller or the Brick's buttons).

It comes by itself when a controller is found and goes when the controller is unplugged. **View**
in the port menu (MENU) cycles it with the screen with the controls and the FM-1's screen alone;
a view chosen there is kept (`view = …` in `fm1/ui.ini`). `midi_view = off` in `ui.ini`: the MIDI
view never comes by itself (View still offers it).

## `fm1/midi.ini`

Written with the defaults above the first time a controller is found, and read each time one is
plugged in. Edit it on the SD card (`roms/ports/fm1/midi.ini`) or over SSH; delete it to get the
defaults back. Lines that cannot be read are named in `fm1.log` and left out.

```ini
# a CC on an encoder: KNOB1-4, SELECT, PRESETS, ALGORITHM
cc 74 = KNOB1
# a mode per line: abs (the default), rel1 (1 up, 127 down), rel2 (65 up, 63 down),
# rel3 (1 up, 65 down)
cc 16 = KNOB1 rel1
# MASTER: abs sets where it is (0-127 over its range), the relative modes move it
cc 76 = MASTER
# a button, held while the value is 64 or more:
# OCT- OCT+ FX SEL ENV LFO EDIT GLO HOME SAVE ARP SEQ PLAY REC
cc 20 = SAVE
# to the firmware's MIDI IN (as every CC not listed)
cc 64 = thru

mode = abs             # the mode of cc lines that name none
program = PRESETS      # or thru: program changes to the firmware
notes = keys           # or thru: notes and aftertouch to the firmware's MIDI IN
channel = any          # or 1-16: only that channel is mapped, the others go through
thru_channels = 10     # these channels go through as they are (several: 9, 10; none: none)
```

How the modes turn an encoder:

| Mode | A value means | For |
|---|---|---|
| `abs` | where the knob is; the change since the last value turns the encoder by as many clicks (the first value only sets where it is) | knobs that send 0-127, CTL-1's default |
| `rel1` | 1-63 up, 127-65 down (two's complement) | CTL-1's Relative 1, most "relative" knobs |
| `rel2` | above 64 up, below 64 down (binary offset) | CTL-1's Relative 2 |
| `rel3` | 1-63 up, 65-127 down (sign and magnitude) | CTL-1's Relative 3 |

`FM1_MIDI=midi` (in `FM-1.sh`) skips the file: everything a controller sends goes to the
firmware's MIDI IN as it is, notes too. `FM1_MIDI=0`: no MIDI at all.

## Playing the Brick from a computer

1. Connect the computer to the Brick Pro's lower USB-C port with a USB-C data cable.
2. Start FM-1 from the Ports menu. While it runs, the computer lists a USB MIDI device and a
   USB audio input, "FM-1 Brick" (macOS names the audio input "Capture Inactive"; Audio MIDI
   Setup can rename it).
3. In the DAW, send a MIDI track to "FM-1 Brick", and record from its audio input.

What the computer sends: notes play the FM-1's keys (as a controller's do), and everything else,
CCs and program changes included, goes to the firmware's MIDI IN as it is. `midi.ini` is not used
for the computer, and it does not bring up the MIDI view. The firmware's MIDI OUT does not go back
to the computer. The device is taken away again when FM-1 ends; `FM1_USB_MIDI=0` leaves it off,
and `FM1_USB_AUDIO=0` leaves out the audio input. More in [CONTROLS.md](../port/CONTROLS.md).

## When it does not work

`roms/ports/fm1/fm1.log` says what the port found. Look for:

- `MIDI: reading /dev/snd/midiC…D0 (<name>; fm1/midi.ini)`: the controller was found. No such
  line: the Brick does not see it (see below).
- `MIDI: <name> connected`, then the first 32 messages (`MIDI: C4 96`, `MIDI: CC74 52  KNOB1 +3`):
  what it sent and what each did. A knob that shows `thru` is not in `midi.ini`.
- `MIDI: midi.ini line …: not understood`: a line the port could not read.
- `USB MIDI: on (…, shows up as "FM-1 Brick")`: the computer link is up. `the USB port is not in
  device mode`: nothing (or a controller) is in the lower port.

Over SSH, `lsusb` lists what the Brick sees as host (a controller shows up there with its name),
and `cat /proc/asound/cards` its sound and MIDI cards. If the controller is not listed:

- On a Brick Pro, it is in the lower port: move it to the back port.
- The cable is charge-only: try another (a cable that works between the controller and a
  computer works here).
- On a Brick or Smart Pro with one USB-C port: try an OTG adapter or cable.

Starting `FM-1.sh` by hand over SSH works too, with sound (it sets `XDG_RUNTIME_DIR` to where
PipeWire is, as EmulationStation does).

# FM-1 on the Brick: controls and the firmware picker

Button names are the ones printed on the Brick.

## The screen

The FM-1's screen sits in the middle. Left and right of it are the FM-1's 14 buttons as tiles,
laid out as on its panel (HOME SAVE ARP SEQ PLAY REC OCT- on the left, FX SEL ENV LFO EDIT GLO
OCT+ on the right). Each tile shows the Brick buttons that press it (for example `L2 B` for FX),
and a dot that lights as the firmware lights that button's LED. When L2 or R2 is held, the tiles
that layer reaches stay lit and the others dim. Two lines under the screen say what the buttons do
now. The bottom strip shows either the eight knobs (the chosen one ringed, each pointer turning as
you turn it) or the eight notes of a scale.

**Tap R2** (press and let go within 0.4 s, nothing else pressed) to switch the strip between
KNOBS and KEYS. Holding R2 still gives the R2 layer, as before. The choice is kept from one
firmware to the next.

**R2 + SELECT** zooms to the FM-1's screen alone, as big as it goes (the port menu's View row
does the same). Hold L2 or R2 for a moment without pressing anything else and a big map of that
layer appears.

## While a firmware runs

Nothing held is KNOBS or KEYS (whichever the strip shows). L2 and R2 add three more layers.

| Brick button | KNOBS (nothing held) | KEYS (nothing held, R2 tapped) | FUNCTION (hold L2) | R2 held | L2 + R2 held |
| --- | --- | --- | --- | --- | --- |
| D-pad up / down | turn the chosen knob + / - | E / D | GLO / SEL | turn the chosen knob + / - | shape (KEYS: scale) - / + |
| D-pad left / right | choose the knob left / right | C / F | ALGORITHM - / + | ALGORITHM - / + | root - / + (a key) |
| Y | note 1 | G | EDIT | choose KNOB1 | note 1 |
| X | note 4 | B | ENV | choose KNOB2 | note 4 |
| B | note 2 | A | FX | choose KNOB3 | note 2 |
| A | note 3 | C an octave up | LFO | choose KNOB4 | note 3 |
| L1 / R1 | OCT- / OCT+ | OCT- / OCT+ | ARP / SEQ | MASTER - / + | root - / + (an octave) |
| START | PLAY | PLAY | REC | PLAY | port menu |
| SELECT | HOME | HOME | SAVE | zoom | HOME |
| MENU | port menu | port menu | port menu | port menu | port menu |

The knobs in the strip are SELECT, PRESETS, ALGORITHM, KNOB1-4 and MASTER. PRESETS is chosen when
a firmware starts, so up/down step through the presets straight away.

In KNOBS the four notes start as C4 E4 G4 C5 (root and shape in the L2 + R2 layer: MAJOR, MINOR,
FIFTHS, ROW). In KEYS the eight notes are a scale from the root: MAJOR, MINOR, DORIAN,
MIXOLYDIAN, PENTATONIC, MINOR PENT, BLUES or CHROMATIC (L2 + R2 and up/down). The D-pad plays the
first four (C D E F in C MAJOR), Y X B A the next four (G A B C).

D-pad directions repeat while held: PRESETS about eight steps a second and no faster (Baud Girl
loads a preset per step), the others a little faster the longer you hold.

**Function buttons stay down while you hold them.** Hold L2, press Y (EDIT), then let L2 go: EDIT
stays down for as long as you keep Y down, so the face buttons, D-pad and knobs can do what the
firmware does with EDIT held.

**Latching.** Press R2 while holding a function button and it stays down after you let go (shown in
amber). Pressing the same Brick button in FUNCTION again takes the latch over. A tap on L2 alone
lets every latch go. `latch = off` in a layout's `[settings]` turns R2 latching off.

**REC** blinks the F1 LED red while it is on, where the LEDs can be driven (see below).

### Brick Pro additions (a standard Brick needs none of them)

| Control | Does |
| --- | --- |
| left stick up/down, left/right | KNOB1, KNOB2 (every layer) |
| right stick up/down, left/right | KNOB3, KNOB4 (every layer) |
| sticks with R2 held | left: PRESETS / MASTER, right: ALGORITHM / SELECT |
| L3 / R3 (press a stick) | SEL / SEQ |
| F1 | back to the firmware picker, saved first |
| F2 | latch the held function button, or let it go if it is latched |

A stick turns faster the further it is pushed (about 2 to 40 steps a second). The dead zone is 25 %
of the travel (`stick_deadzone` in a layout, 5..80).

### TrimUI Smart Pro

The same port runs on the Smart Pro (1280 x 720): it takes the Smart Pro's layout on a 16:9
display (`FM1_DEVICE=smartpro` or `brick` chooses by hand). The FM-1's screen fills the height in
the middle, enlarged with smooth edges, with the 14 tiles on both sides. The buttons are the
Brick's, with these differences:

| Control | On the Smart Pro |
| --- | --- |
| F1, F2 | none: the port menu's "Back to the firmwares" does F1's job, and nothing latches (hold the function button instead) |
| sticks | turn KNOB1-4 as on the Brick Pro (R2 held: PRESETS, MASTER, ALGORITHM, SELECT) |
| L3 / R3 | none |
| KEYS | each note is drawn where its button is on the Smart Pro |

The help pages, the button editor and the button map leave out what the Smart Pro does not have.
It has the Brick's chip; on it the LCD's smoothing also takes time, and the heaviest firmwares can
drop sound (`FM1_MHZ=180` in `FM-1.sh` runs the FM-1 slower and can help). MIDI and the MIDI view
work the same way; how to cable a controller to it has not been tried yet
([docs/midi.md](../docs/midi.md)).

### The slider: PLAY or NAVIGATE

The slider on the Pro switches what "nothing held" means. Up is PLAY (the table above). Down is
NAVIGATE, for browsing a firmware's menus: the same as PLAY except

| Button | NAVIGATE |
| --- | --- |
| A | SEL |
| B | HOME |
| X | EDIT |
| Y | SAVE |

Each firmware can change its NAVIGATE layer (the `[navigate]` section, below). A Brick without the
slider has the same switch in the port menu (Mode).

A tap on R2 switches the strip to KEYS in NAVIGATE too, and then KEYS takes over: the D-pad and
face buttons play the scale until R2 is tapped again (back to NAVIGATE).

### The port menu (MENU, or L2 + R2 + START)

| Row | Does |
| --- | --- |
| Help | every layer on a picture of the Brick (left/right pages through the layers) |
| Customize buttons | the editor (below) |
| Mode | PLAY or NAVIGATE (the slider's job on a Pro) |
| View | the screen with the controls, the FM-1's screen alone, or the MIDI view (below) |
| Latency | for the firmware playing: Balanced (as the port always ran), Stable (twice the buffer and the lead, for a firmware that clicks; Baud Girl needed it before 1.2.1 held the CPU at its top clock) or Fast (about 25 ms less delay; it may click). "(this firmware)" when it has its own |
| Sound | Brick, USB DAC, or Brick + USB DAC |
| Back to the firmwares | saved first |
| Quit FM-1 | saved first |
| Close | |

Latency and Sound are kept in `fm1/ui.ini` and take effect when a firmware next starts. Latency is
kept for each firmware (from 1.2.1): set Stable while a firmware that clicks plays, and the others keep theirs.
A firmware without its own uses `latency` in `ui.ini` (Balanced if there is none).
`FM1_AUDIO_SAMPLES` and `FM1_AUDIO_LEAD_MS` still override Latency. While the menu is open no
button reaches the firmware. If MENU does not reach the port, L2 + R2 + START always works.

**Sound to a USB DAC or headphones.** Plug a USB-C DAC or USB headphones into the Brick before you
start a firmware. "USB DAC" plays through it alone (the DAC sets the pace, so the delay is the
same as on the Brick). "Brick + USB DAC" plays through both: the Brick's output as always, and the
same samples to the DAC (when the two clocks drift apart, a little sound is left out on the DAC,
or it starts again with a moment of silence). The DAC is the audio device whose name says USB;
`FM1_AUDIO_DEVICE=<part of a name>` picks another, and `FM1_AUDIO_OUT=brick|usb|both` overrides
the menu. With no DAC every choice plays on the Brick. The Brick Pro has two USB-C ports: the DAC
goes in the one on the back, while the lower one carries the USB link to a computer (below). A MIDI
controller also goes in the back port, so a DAC and a controller need a USB hub there (not tried).

SELECT no longer leaves the firmware. Leave with F1 or with the port menu.

**USB MIDI keyboard or controller, or a real FM-1.** Plugged into the Brick (on a Brick Pro, the
USB-C port on the back), its notes play the panel's keys with their velocity, its knobs (CCs) turn
the FM-1's knobs as `fm1/midi.ini` says, program changes turn PRESETS, and the rest goes to the
firmware's MIDI IN. An FM-1 running [CTL-1](https://github.com/charlesvestal/fm1-ctl) works out of
the box. While a controller is plugged in, the play screen shows the **MIDI view**: the FM-1's
screen as big as it fits and, in place of the on-screen buttons, the knobs with their CCs, the
latest messages and the held keys. View in the port menu cycles it with the other two views.
Cabling, the CTL-1 setup, `midi.ini` and what to look for when it does not work:
[docs/midi.md](../docs/midi.md).

**The Brick as a MIDI instrument for a computer.** While FM-1 runs, `FM-1.sh` also makes the Brick
a USB MIDI device (Linux's USB MIDI gadget). Plugged into a computer with a USB-C data cable (on a
Brick Pro, the lower USB-C port, the one it charges from), it
shows up there as "FM-1 Brick", and what a DAW or a keyboard on the computer plays reaches the
firmware's keys as a USB MIDI keyboard's notes would; its CCs and program changes go to the
firmware's MIDI IN (`midi.ini` is for controllers plugged into the Brick, and the computer does
not bring up the MIDI view). The sound stays on the Brick. The device is taken away
again when FM-1 ends. `FM1_USB_MIDI=0` leaves it off. Status (2026-12-16, Brick Pro and a Mac): the Mac
lists "FM-1 Brick" as a MIDI destination, notes sent from it arrive byte for byte, and the port
reads them while SHRUB runs (1.00x real time, 0 missed). Started from KNULLI's Ports menu with the
installed `FM-1.sh` and played from the Mac, it works. The firmware's MIDI OUT does not go back to
the computer (the device model has no MIDI OUT pin yet).

**The Brick's sound on the computer.** The same USB device is also an audio input (Linux's UAC2
gadget: 44.1 kHz, 16 bit, stereo), so a DAW can record what FM-1 plays straight off the cable.
macOS names the input "Capture Inactive" (the kernel's default name; this kernel cannot set
another; Audio MIDI Setup can rename it). The Brick's own speaker and headphones play as before:
the port copies the samples it queues for them into a ring of about 120 ms, and a thread feeds
them to `aplay` on the gadget's sound card at the computer's pace; when the computer falls
behind, the oldest go, so the emulator never waits. When the computer starts recording, the link
starts again, and about the first second is lost (a DAW keeps its input running, so this happens
only when the input is chosen). `FM1_USB_AUDIO=0`: MIDI only. Tested 2026-12-16 on a Brick Pro and
a Mac: two phrases played from the Mac over MIDI and recorded back over USB audio (the second
whole, 7 notes 0.45 s apart; the first missing its first second), the Brick at 1.00x real time
with 0 missed.

## Your own layout per firmware

Each firmware can have its own layout that changes only what differs from the default. It is kept
in `fm1/saves/<sha256 of the .fwsc>.controls`, beside the firmware's save.

**In the port**: port menu, Customize buttons.

| Row | Does |
| --- | --- |
| Change a button | hold L2, R2 or both (or switch to NAVIGATE first) to pick the layer, press the Brick button or move the stick to change, then pick the FM-1 control from the list (A takes it, B goes back) |
| Nothing held means | PLAY or NAVIGATE (the slider's job on a Pro) |
| PRESETS repeat | how fast PRESETS steps while held (default 120 ms) |
| R2 latches held buttons | on / off |
| Stick dead zone | 5..80 % (Pro) |
| Four notes start at | the root and shape you have now become this firmware's start |
| Reset to default | asks first, then removes the file |
| Done | back to the port menu |

Every change is saved at once. L2, R2, MENU and L2 + R2 + START cannot be changed. Sticks only take
encoders, MASTER and the knob turn.

**The file** is plain text. Lines are `button = control` under a section per layer.

```ini
[play]          ; nothing held
R1 = PRESETS+
[function]      ; L2 held
Y = FX
[knobs]         ; R2 held
stick-l-v = KNOB1+
[keys]          ; L2 and R2 held
[scale]         ; nothing held, the strip in KEYS
Y = scale8
[navigate]      ; the slider down (or "Nothing held means NAVIGATE")
A = SEL
[labels]        ; shown beside a control's name: "KNOB1 = Cutoff"
KNOB1 = Cutoff
[settings]
presets_repeat_ms = 200   ; 40..1000
root = A3                 ; F3..G5
shape = MINOR             ; MAJOR, MINOR, FIFTHS, ROW
scale = DORIAN            ; KEYS: MAJOR, MINOR, DORIAN, MIXOLYDIAN, PENTATONIC, MINOR PENT, BLUES, CHROMATIC
latch = off               ; R2 does not latch
stick_deadzone = 30       ; percent
```

Buttons: `up down left right A B X Y L1 R1 start select L3 R3 F1 F2`, and the stick axes
`stick-l-v stick-l-h stick-r-v stick-r-h`.

Controls:

- `none`;
- the 14 buttons `OCT- OCT+ FX SEL ENV LFO EDIT GLO HOME SAVE ARP SEQ PLAY REC` (down while the
  Brick button is held). `SCL`, the name used before, still works for `SEL`;
- `note1`..`note4`, `scale1`..`scale8` (the KEYS strip's notes), and `key C4` for a fixed key
  from F3 to G5;
- the encoders `SELECT+ SELECT- PRESETS+ PRESETS- ALGORITHM+ ALGORITHM- KNOB1+` .. `KNOB4-` and the
  pot `MASTER+ MASTER-` (they repeat while held);
- `focus KNOB1` .. `focus KNOB4`, `focus ALGORITHM`, `focus MASTER` (choose what `knob-up` and
  `knob-down` turn), and `knob-prev knob-next`;
- `root-down root-up root-octave-down root-octave-up shape-prev shape-next`;
- `menu`, `firmwares` (back to the picker), `latch-held`, `unlatch-all`, `play-navigate`, `zoom`
  (the FM-1's screen alone, or back), `knobs-keys` (switch the strip).

Old files keep working. `[panel]` is read as `[function]`. The old cursor lines (`cursor-up`,
`press-cursor`, `latch`, ...) no longer mean anything: each is left out with a line in `fm1.log`.
The editor rewrites the file and keeps no comments.

## F1, F2, the slider and the LEDs (`fm1/input.conf`)

The port reads F1 (key 59, the left LED button), F2 (key 60, the right one) and the slider
(switch 1, SW_TABLET_MODE: 0 with the slider up, which is PLAY, and 1 with it down, which is
NAVIGATE; checked on the device) from the Brick's input devices. Any key or switch it does not know is written to `fm1.log` as
`unknown input code N`. If your Brick's codes differ, put them in `fm1/input.conf`:

```ini
f1 = 59
f2 = 60
slider = 1
slider_play = 0   ; the slider's value for PLAY (0: up)
leds = on         ; off, auto, on (on: the default)
led_f1 = 9        ; sunxi_led<n> under F1 (the left button)
led_f2 = 8        ; sunxi_led<n> under F2 (the right button)
```

All of these defaults were checked on a Brick (2026-12-14): F1 and F2 by pressing them, the
slider by moving it, and the LEDs with `knulli-rgb` paused (`sunxi_led9r` lit the left button red,
`sunxi_led8g` the right one green).

**The LEDs** (checked on a Brick Pro with `knulli-rgb` paused, 2026-12-14):

| sunxi_led | Where | Shows while a firmware runs |
|---|---|---|
| 9 | under F1 (left, below the screen) | blinks red while REC is on |
| 8 | under F2 (right) | amber while a function button is latched |
| 10-13 | the ring round the left stick | lights when KNOB1 or KNOB2 turns, fades over 1 s; in KNOBS faintly while KNOB1/2 is chosen |
| 14-17 | the ring round the right stick | the same for KNOB3/KNOB4 |
| 0-7 | the back, along the top (seen from the back, 4-7 top left, 0-3 top right) | the layer held, dimmed: FUNCTION amber, KNOBS cyan, KEYS pink; nothing in PLAY or NAVIGATE; blinks red with REC |
| 18-22 | the rear shoulder buttons | as the back |

The colours are the hub's amber, cyan and pink, mixed for the LEDs (255/110/0, 0/150/255, 255/15/50): the screen's #f2c46d, #42f5f5 and #f4c0cb look green on them, because their green is much brighter than their red and blue. The port writes the LEDs
from a thread of its own, at most 30 times a second and only what changed. Which side the back's
two groups are on, seen from the front, was not certain, so they always show the same.

KNULLI's RGB service (`knulli-rgb`) redraws every LED 30 times a second. With `leds = on` (the
default) the port pauses the service only while it shows something on an LED, and lets it go on
(with the LEDs as they were) as soon as all are dark, when you leave the firmware, and on every
exit, a crash included: the port continues it on SIGTERM, SIGINT, SIGHUP, SIGSEGV and SIGABRT, and
`FM-1.sh` continues it again after the port in every case. `leds = auto` leaves the LEDs alone
while the service runs and uses them only when it does not. `leds = off` never touches them.

## The firmware picker

**LOCAL** shows one card per firmware family: a firmware and its other versions (same hub id, or
the same name once version words like `v1.92`, `new`, `beta` are left out). The cards look like
The Firmware Hub's: a square picture, a line in the firmware's colour, the name and version, the
maker and licence, tags and two lines about it. The picture is the firmware's own screen as you
last left it here, else the hub's picture of it (fetched once, see `docs/hub.md`), else art made
from the name. Chips on the picture: the kind (or LOCAL), and READY or BOOTING (the firmwares boot
behind the picker), UPDATE x when the hub has a newer version, or WITHDRAWN. Tags: the save's date,
the last speed here ("1.00x", amber under 0.95x, "does not run", "not tried"), "+N versions".

| Button | Does |
| --- | --- |
| left / right | previous / next family |
| up / down | version (shown as pills under the card) |
| A or START | play. A firmware that is still booting starts the moment it is ready (B cancels) |
| Y | everything about it |
| X | delete: asks first, then asks about its save (Y deletes it, B keeps it) |
| L1 / R1 | LOCAL / HUB |
| SELECT | updates of the port: this version, the latest release, download and install, go back ([docs/updates.md](../docs/updates.md)) |
| B | exit |

**A new version keeps your presets.** When you play a firmware that has no save yet and another
version of it has one, a sheet asks *Take presets from SHRUB v1.92?* A copies that save (and its
button layout), B starts empty, up/down chooses the source. The other save is only read. You are
asked once per firmware (`fm1/saves/<sha>.carry`). Saves of deleted firmwares count too
(`<sha>.name` beside every save). Whether old presets work in a new version is up to the firmware.

The first start shows a short hint about L2, R2, MENU and F1 once (remembered in `fm1/ui.ini`).

**HUB** shows the FM-1 firmwares on The Firmware Hub (https://thefirmwarehub.com) as a grid of
the same cards, smaller: the maker's picture where the hub's list names one (PNG or JPEG; WebP
pictures keep the art), the kind, and INSTALLED, UPDATE, BETA or NEW. Needs wifi.

| Button | Does |
| --- | --- |
| D-pad | move |
| A | download into LOCAL (a bar on the card; B cancels) |
| Y | maker, licence, description, source |
| X | sort: most installed, newest, by name |
| START | read the hub's list again |
| L1 / B | back to LOCAL |

- The list is kept on the device and read from the hub at most once a day (the hub's rule). Its
  age is shown top right. Without wifi the tab says OFFLINE and shows the list it has.
- A download comes from the maker's own GitHub release and is kept only if it is exactly the file
  the hub lists (same size, same SHA-256).
- "not here" means no open licence or no release to download from. "maker's site" means the maker
  gives it out on their own page only.
- Everything on the hub is untested here until you have run it. A firmware that shows nothing and
  plays nothing for 20 s is ended and marked "does not run".
- Files you copied in yourself are never touched by the hub.
- Pictures are fetched only for the cards on the screen and the next row, once per firmware
  version, and kept in `fm1/hub/pics/`. Without wifi the cards keep the art, and no picture is
  tried again that day (unless the hub's list is read again in the meantime).

The picker uses the hub's colours. Its fonts are Barlow and, for the headings and tabs, the hub's
pixel font Press Start 2P (both SIL Open Font License 1.1: `font/OFL-Barlow.txt` and
`font/OFL-PressStart2P.txt` beside the source).

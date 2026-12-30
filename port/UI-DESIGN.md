# FM-1 on the Brick: next UI (proposal, implemented)

**Implemented (u1/u2, 2026-12-13; the play screen redone in u4, below).** Both stages are in `engine/port/main.rs`; `port/CONTROLS.md`
describes what was built. Where the build differs from this proposal:

- The user's decisions replaced some of section 3: L2 is FUNCTION (Y/X/B/A = EDIT/ENV/FX/LFO,
  L1/R1 = ARP/SEQ, up/down = GLO/SCL, left/right = ALGORITHM, START = REC, SELECT = SAVE), R2 is
  KNOBS, L2+R2 is KEYS. R2 pressed while a function is held latches it, and a tap on L2 alone lets
  every latch go. The overlay appears after L2 or R2 has been held for 0.4 s with nothing else.
- The Pro's sticks turn KNOB1-4 in every layer (with R2: PRESETS/MASTER and ALGORITHM/SELECT),
  L3/R3 = SCL/SEQ, F1 = back to the picker, F2 = latch toggle. The slider (SW_TABLET_MODE) picks
  PLAY or NAVIGATE (`[navigate]` per firmware). The same switch is in the port menu.
- MENU opens a port menu (help, customize, PLAY/NAVIGATE, back to firmwares, quit). L2+R2+START
  stays as the fallback. SELECT no longer leaves the firmware.
- Picker as in section 4, with three differences: L1/R1 switch the tabs, START reads the hub's
  list again (there is no refresh row), and the coach hint is shown at the first start of the
  picker, not at the first firmware. The font is Barlow (OFL), rasterised once into an atlas.

**The hub's look and real pictures (u3, 2026-12-14).** The picker was brought closer to The
Firmware Hub (its home page, read once for layout, and the tokens in its `kb` page):

- Colours are the hub's: background #151213, panels #221e1f / #2e2a2b with a #3a3435 line, text
  #efe8e1 / #d8d0c9 / #a39a94, accents cyan #42f5f5 (selection, tabs, version pill), pink
  (UPDATE, NEW), green #5fe3a1 (READY, INSTALLED), amber #f2c46d (BOOTING, notices), orange (BETA).
  The play screen keeps its own colours.
- "FM-1", the tabs and the empty-state headings are in Press Start 2P (SIL OFL 1.1, Reserved Font
  Name "Press Start 2P"; rasterised into the atlas at 16 and 24 px with hard edges). Card titles
  stay in Barlow Bold, as the hub's are in a bold sans.
- A card is laid out like the hub's: a square picture (320 px on LOCAL, 220 x 130 on HUB) with
  the picture contained on a blurred, darkened cover of itself; a 3 px line in the firmware's
  colour (the list's `color`, else the art's hue); chips on the picture (kind, state); the name
  with the version beside it; "by maker · licence"; tags as tinted text on a faint wash of the
  same colour; two lines of description. The selection outline and the version pill are cyan.
- The info panel is the hub's dialog: its panel colour, a line round it, a 4 px line of the
  firmware's colour along the top, and the card's picture beside the title.
- Pictures, best first. LOCAL: the firmware's own screen as last left here
  (`saves/<sha>.screen`), the hub's picture, the art. HUB: the hub's picture, the firmware's
  screen if it ran here, the art. The art is unchanged from u2 (no firmware's pictures in it).
  This replaces section 4's "no firmware screenshots and no hub images in v1": the hub's list now
  names each maker's picture (`fmhub.data.image`) in the maker's own repository, so the port
  fetches it from GitHub, never from the hub (`docs/hub.md`). WebP is still not decoded.
- Cost: pictures are fetched, decoded and scaled on two worker threads; a card's texture is drawn
  once when its picture arrives, so a frame still only copies textures.

**The play screen as the FM-1's panel (u4, 2026-12-30).** The layout follows the idea of
Roam-FM1's play screen (aliencharm.github.io/Roam-FM1; nothing of its code is used): the panel
around the LCD instead of a column beside it.

- The LCD at 512 px in the middle (x 256, y 8). The 14 buttons as tiles left and right of it in
  the FM-1's own order, each 236 x 70: the Brick buttons that press it in a chip (cyan where they
  work in the layer held, dimmed otherwise), the name in Barlow Bold, a layout's label under it,
  and an LED dot. The dot follows the firmware's LED, scaled as fm1-live does: the panel scans
  its LEDs, so a fully lit LED is on about 1 tick in 11; brightness is sqrt(level / 0.08) in
  eighths, read every 50 ms.
- Two status lines under the LCD (the layer, what the D-pad does, the notes or the latches, how
  to switch and zoom), and a strip along the bottom: eight knobs (SELECT PRESETS ALGORITHM
  KNOB1-4 MASTER, the chosen one ringed, the pointer turned by the clicks sent) or eight scale
  notes. A tap on R2 switches the strip; holding R2 still gives the R2 layer.
- New controls: the KEYS strip (a SCALE layer when nothing is held: the D-pad and face buttons
  play eight notes of one of eight scales), the knob strip's left/right choosing and up/down
  turning (PRESETS chosen at the start), R2 + SELECT zoom (the LCD alone at 768 px).
- The port menu adds View, Latency (Balanced/Stable/Fast: 1024/2048/512 frames and 40-80,
  80-160, 25-60 ms of lead) and Sound (Brick, a USB DAC, or both). Both are in `fm1/ui.ini`.
- Cost: the screen is split into 25 parts (header, 14 tiles, status, the strip and its eight
  tiles). Each part's inputs are hashed; only the parts that changed are drawn again and only
  their rectangles are uploaded to the texture. A full screen is about 4 ms on an M-series Mac;
  a note or a knob click is about 0.3 ms. Pointer and note changes are drawn at most every 80 ms.

The rest of this document is the proposal as it was written.

Status (of the proposal): design only. Mockups (1024x768) are in
`port/ui-mockups/`
(picker-local.png, picker-hub.png, play-standard.png, play-pro.png, overlay-function.png),
drawn by `mock.py` in the same folder. That folder is temporary: copy them into the repo if
they should be kept.

**Summary.** Function buttons stop being a cursor grid. Hold L2 and every Brick button *is* one
of the FM-1's function buttons, laid out by meaning. A function button stays down for as long as
you hold its Brick button, even after you let go of L2, which is the FM-1's own
"hold a button + key/knob" idiom. R2 is the encoder layer (knobs and ALGORITHM). The Brick's
SELECT becomes HOME, and leaving the firmware moves to MENU. On the Pro, the two sticks are
KNOB1-4 in every layer, and L3/R3 are SCL and SEQ. The picker becomes a carousel of
generated cards, one per firmware family, with versions stacked behind each card. It is drawn
with GPU-composited textures, so animation costs almost no CPU while firmwares preboot behind it.

## 1. Findings

**Hardware (checked on the user's device, read-only).** The device tree says `trimui,brick-pro`
and the framebuffer is 1024x768 (virtual 1024x1536, double-buffered). KNULLI (Batocera 44-dev
base) runs `trimui_inputd`, which creates one pad, *"TRIMUI Brick Pro Controller"*
(045e:028e, an Xbox 360 id). SDL's mapping, as the port logged it:
`a:b5 b:b6 y:b7 x:b8 leftshoulder:b9 rightshoulder:b10 lefttrigger:b11 righttrigger:b12
back:b13 start:b14 guide:b15 leftstick:b16 rightstick:b17 leftx:a0 lefty:a1 rightx:a2
righty:a3 dpad:hat0`. L2 and R2 are digital: SDL reports them as trigger axes at full scale,
which the port already handles.

The evdev key bits also carry KEY_F1, KEY_F2, KEY_VOLUMEDOWN, KEY_VOLUMEUP and KEY_HOMEPAGE,
which are raw joystick buttons b0-b4 in SDL. The GameController mapping leaves them out, so they
only arrive as `JoyButtonDown`. I could not find out which physical controls F1 and F2 are (see
the open questions).

**Brick vs Pro.** Both have a 1024x768 screen (the Brick's is 3.2", the Pro's about 3.95").
Both have a D-pad, ABXY, L1/R1, digital L2/R2, SELECT, START, MENU, a toggle switch (KNULLI owns
it: mute, LED or airplane mode), power and volume. The Pro adds two Hall-effect sticks with
L3/R3 clicks. Base scheme rule: nothing may need sticks, L3/R3 or F1/F2.

**SHRUB guide (shrub.audio/guide, public text only).** In practice SHRUB works like this:

- The section buttons EDIT, ENV, LFO and FX (plus GLO and HOME) open a section, and pressing
  the same button again steps to its next page. These are pressed constantly, as single presses.
- PRESETS browses, and the sound loads when you stop turning. SELECT turns pages within a
  section. ALGORITHM is "a context knob" (wavetable, filter type, arp pattern, category jump on
  HOME). KNOB1-4 change on every page.
- SEQ is a whole modifier layer. SEQ + EDIT/GLO/FX/HOME/ENV/SCL/REC/KNOB1-4/keys/OCT does
  something different in each case. SCL is a second modifier (SCL + ALGORITHM/PRESETS/SELECT/keys
  on DRUMS). HOME and GLO have one-second holds, OCT- and OCT+ together latch, and LFO + OCT±
  edits points.
- The release notes add SEQ + ARP (song screen) and double-tap SEQ (latch pattern keys).

So the frequent things are PRESETS, KNOB1-4, single presses of the section buttons, PLAY/REC,
and two hold-modifiers (SEQ and SCL) combined with keys and knobs.

**Baud Girl FM-1+VA manual (baudgirl.com).** Its "Start Here" names the five most common
actions: turn PRESETS, play keys, turn KNOB1, press SAVE and press EDIT. Navigation works like
this:

- SELECT moves the highlight, ALGORITHM changes the value, and the SCL button (which Baud Girl
  calls *SEL*) enters. HOME goes back.
- Holds: HOME + knob reassigns the knob, HOME + SELECT changes the knob bank, SEL + PRESETS/
  ALGORITHM/SELECT/knob/key are sequencer edits, and OCT± + ALGORITHM transposes. ENV and PLAY
  also have one-second holds.

So in Baud Girl, SCL is an Enter key used all the time, not a scale button.

**Stock FM-1 and the hub.** The official manual PDF refused automated fetch, so I took the panel
facts from the guides above and the port's own matrix. The Firmware Hub lists about 35 FM-1
firmwares (grooveboxes, drum machines, chord instruments, samplers). Its page describes no
firmware controls. Cards there have 160 px WebP thumbnails from each project's repository,
with no stated reuse terms. They are probably firmware screenshots, and the port's hub list
(`hub::Entry`) has no image field.

## 2. What is wrong with the current scheme

1. **The function buttons, the heart of the FM-1, cost three steps:** hold L2, steer a cursor
   over a 14-cell grid, then press A. Only HOME, EDIT and SAVE have shortcuts. SHRUB's most
   common gesture, pressing ENV again to step pages, means find ENV, then A, then A again.
2. **"Hold a function button + X" needs a ritual:** L2, cursor, L1 to latch, release, play,
   then L2+R1 to unlatch. It is invisible unless you read the side column.
3. **Knobs are choose-then-turn with a cycling selector:** under R2, D-pad left/right walks
   ALGORITHM > KNOB1 > ... > MASTER, so KNOB4 is four presses away. Nothing shows the choice
   except a column line.
4. **The names clash:** Brick SELECT leaves the firmware, while the FM-1's SELECT encoder is on
   the D-pad. "SELECT" means two things on one screen, and the button you can press by accident
   is the one that ejects you.
5. **The layer names are port words** (PANEL, KNOBS, KEYS), not FM-1 words, and the L2+R2 chord
   for KEYS is hard to find.
6. **Help is text.** MENU may not reach the port (hence the L2+R2+START fallback), and the
   column is a list of abbreviations with no sense of where a button is.

## 3. Control scheme

### Principles

- **One frequent action is one press.** PRESETS, SELECT, notes, OCT, PLAY and HOME need no
  modifier.
- **L2 is the FM-1's function row, R2 its encoders.** The two modifiers stay the same in every
  firmware, and the per-firmware files only change what sits under them.
- **A held button keeps the meaning it was pressed with until it is released.** This one rule
  gives every "hold X + Y" combo of both firmwares (see the table below).
- **The screen shows what the next press does.** The column uses button-position glyphs, not
  letters (see play-standard.png). Holding L2 or R2 swaps the column to that layer at once. The
  big overlay (overlay-function.png) appears only if you hold a modifier for 0.4 s without
  pressing anything (hesitation), or during your first three sessions, and the first press hides
  it so the firmware's own screen stays visible.
- **The Pro's extra inputs only shorten what the base scheme already does.**

### Standard Brick (base scheme, also on the Pro)

| Brick | Nothing held (PLAY) | L2 held (FUNCTION) | R2 held (KNOBS) |
| --- | --- | --- | --- |
| D-pad up / down | PRESETS + / - | GLO / SCL | turn focused knob + / - |
| D-pad left / right | SELECT - / + | ALGORITHM - / + | ALGORITHM - / + |
| Y | note 1 (root) | EDIT | focus KNOB1 |
| X | note 4 (octave) | ENV | focus KNOB2 |
| B | note 2 (third) | FX | focus KNOB3 |
| A | note 3 (fifth) | LFO | focus KNOB4 |
| L1 / R1 | OCT- / OCT+ | ARP / SEQ | MASTER - / + |
| START | PLAY | REC | PLAY |
| SELECT | HOME | SAVE | HOME |
| MENU | port menu: help, customize, keys, back to firmwares | | |
| L2+R2 (KEYS) | D-pad left/right moves the root a semitone, L1/R1 an octave, up/down changes the shape, START opens the port menu (the fallback if MENU is eaten) | | |

All 14 function buttons, the 7 encoders and MASTER are reachable. The 27 keys are reached
through the four notes plus KEYS (root and shape, as now), and a key strip at the bottom of the
column always shows which four keys the face buttons play.

**Why these places:**

- PRESETS and SELECT stay on the D-pad, as now. They are SHRUB's top two encoders, and the
  current users already know them.
- Under L2 the face buttons are the four sound sections, clockwise from Y in signal-path order
  (EDIT, ENV, LFO, FX). These are the buttons the SHRUB guide presses repeatedly to step pages,
  and repeat-pressing L2+X is easy.
- SEQ sits on R1 because SEQ is SHRUB's big hold-modifier. You keep R1 down with your index
  finger after letting go of L2, and the thumb is then free for notes (SEQ + key), the D-pad,
  SELECT (SEQ + HOME = DRUMS) or L2+B (SEQ + FX = mute).
- START is transport: PLAY alone, REC with L2. SELECT is the preset slot: HOME alone, SAVE with
  L2. This pairs each frequent button with its companion.
- ALGORITHM sits on left/right under *either* shoulder. Then "SCL + ALGORITHM" (SHRUB random
  bassline, Baud Girl's ten-step jump) is: L2+down (SCL), then R2 (latches SCL, see below), then
  left/right.
- Under R2, focus a knob with the face button in the same reading order (Y=1, X=2, B=3, A=4)
  and turn it with up/down. The focus is kept, so knob work after the first time is R2 +
  up/down. The column shows the focused knob and its `[labels]` name ("KNOB1 = Cutoff").

**Holding and latching.** Holding is the main mechanism: a function button is held for as long
as the Brick button you pressed it with is held, whatever happens to L2. Latching is for when
your hands are needed elsewhere. *Press R2 while any function button is held, and that function
latches* (amber in the column and on the key strip header). This is what you need anyway when a
combo goes on to the knobs. To let all latches go, tap L2 alone. Pressing a latched function's
combo again lets just that one go.

Example combos:

- SEQ + KNOB1 (swing): L2+R1, let go of L2, R2 (SEQ latches), Y, up.
- HOME + KNOB2 (Baud Girl knob assign): hold SELECT, R2, X, up.
- OCT+ + ALGORITHM (Baud Girl transpose): hold R1, R2, right.

One trade-off: an R2 press latches even if you only meant a knob. The amber state and the
one-tap release keep this cheap, and `.controls` can switch auto-latch off (`latch = off`).

### Pro additions (direct shortcuts, never required)

| Pro input | Does (in every layer) |
| --- | --- |
| Left stick up/down, left/right | KNOB1, KNOB2 |
| Right stick up/down, left/right | KNOB3, KNOB4 |
| With R2 held: left stick | PRESETS (up/down), MASTER (left/right) |
| With R2 held: right stick | ALGORITHM (up/down), SELECT (left/right) |
| L3 (click) | SCL, held while clicked |
| R3 (click) | SEQ, held while clicked |
| F1 / F2 | unassigned until we know what they are; bindable in `.controls` |

- **Sticks as rate encoders.** Deflection past a 25 % deadzone sends clicks at a rate that
  grows with deflection (about 2 to 40 per second). The first axis to leave the deadzone owns the
  gesture until the stick returns to centre, so diagonals don't turn two knobs. The column
  shows a small bar per knob for the last turn direction (play-pro.png).
- **Why sticks for KNOB1-4.** Knobs are the second most used control in both guides and the
  slowest thing on the standard scheme. Working in every layer, the sticks make "hold function +
  turn knob" one-handed: for example R3 (SEQ) + left stick = SEQ + KNOB1/KNOB2.
- **Why L3/R3 are SCL and SEQ.** They are the two modifiers that SHRUB and Baud Girl combine
  with keys and knobs most.

The Pro rows are shown only when the pad reports sticks (its name contains "Pro", or axis
events have been seen).

### Per-firmware `.controls`

These stay, with the same file format and the same editor. Changes:

- The layer sections become `[play] [function] [knobs] [keys]`. The old `[panel]` is read as
  `[function]`, and its `cursor-*`, `press-cursor` and `latch` lines are logged and ignored.
- New controls: `stick-l-v stick-l-h stick-r-v stick-r-h` (as binding targets: a stick axis
  can be bound to any encoder), the buttons `L3 R3 F1 F2`, `focus KNOBn`, and the settings
  `latch = auto|off` and `stick_deadzone = 25`.
- **Built-in family defaults.** The port ships a small default for a firmware *family* (same
  family rule as the presets carry-over), and a user file overrides it. The SHRUB default is the
  base scheme. Baud Girl's starting point, untested and to be tried on the device:
  - In PLAY: up/down = SELECT, left/right = ALGORITHM, L1/R1 = PRESETS, START = SCL
    (SEL, Enter), SELECT = HOME (back).
  - Under L2: L1/R1 = OCT-/OCT+, START = PLAY, left/right = SEQ/REC, up/down = ARP/GLO.

  This makes Baud Girl's list navigation (SELECT moves, ALGORITHM changes, SEL enters, HOME goes
  back) work like a menu on a game pad. Other firmwares get the base scheme.

## 4. Firmware picker

**Concept (picker-local.png).** One card per firmware *family*, in a horizontal carousel. The
selected card is large and centred, its neighbours smaller and dimmed, and the background is
tinted by its hue.

- **Card art is generated from the name only.** The hue comes from a hash. An "operator" motif
  (rings and an FM-modulated wave, its ratio and index taken from the hash) and a monogram are
  drawn once into the card's texture. There are no firmware screenshots and no hub images in v1.
  Hub thumbnails could come later if the hub's list grows an image field and its terms allow it.
  That would need a WebP decoder.
- **What the card shows:**
  - name, version, maker or source ("from hub");
  - badges: save date or "no save", the last run ("1.00x" green, under 0.95x amber, "does not
    run" red, "not tried" gray), "+2 versions";
  - top right: preboot state (READY green, BOOTING amber with a progress ring) or UPDATE x.y
    from the hub.
- **Versions** of a family (the existing `family()` / `name_stem` rules) stack behind the card.
  Up/down picks one, shown as pills under the card. The last used version is in front.

**Buttons, LOCAL.**

| Button | Does |
| --- | --- |
| left/right | previous/next family |
| up/down | version |
| A | play |
| Y | info: the card flips to a full panel (size, sha, save, run history, hub maker/licence/description) |
| X | delete: the card flips to the confirmation, then the save question, as now |
| L1/R1 | LOCAL/HUB tab |
| B | exit |

**HUB (picker-hub.png).** A 4x2 grid of the same cards, smaller. Badges: INSTALLED, UPDATE x.y,
new, licence, or "maker's site" for link-only entries.

| Button | Does |
| --- | --- |
| D-pad | moves in 2D |
| A | download: a progress bar on the card, B cancels |
| X | sort (shown top left) |
| Y | info |
| START | read the list again (when the once-a-day rule allows; the age is shown top right) |
| L1/R1 | tabs |
| B | back |

OFFLINE is a banner, and the cached list stays visible.

**Load flow.**

1. Press A. If there is no save and there are carry-over candidates, a sheet slides up over the
   card: *"Take presets from SHRUB v1.92?"*, showing the source card's mini art and save date.
   A takes the presets, B starts empty, up/down chooses the source. This is the existing
   `carry_candidates` / `carry_over` / `carry_decline`. The running preboot of that firmware
   must then be discarded and restarted from the new save, and `Preboots::discard` exists for
   it (check that `carry_over` already does this).
2. If the preboot is READY, the card zooms into the LCD area (about 200 ms) and play starts at
   once. If it is BOOTING, the ring keeps filling and play starts the moment it is ready. B
   backs out.
3. Not preboot-ranked: "starting..." on the card, then as in step 2.

**First run.**

- With no firmware, the carousel shows one card: "No firmware yet. Copy .fwsc files into
  fm1/firmware/, or press R1 for the HUB."
- The first time a firmware starts, one coach overlay explains L2 = function buttons,
  R2 = knobs and MENU = help. Any button dismisses it, and it is remembered in `fm1/ui.ini`.

**Cost.** A full software redraw of the picker takes 14-20 ms today (port log, cores 0/1 while
the emulator threads sit on cores 2/3), so animating by redrawing is out. Instead:

- Each card is drawn once with the existing `Surf` code into its own small streaming texture
  (about 350x470), and redrawn only when its state changes (preboot, download, run record).
- The background is one static texture.
- An animation (180 ms ease-out on left/right, a version flip, the zoom) is only `canvas.copy`
  of about 6 textures with moving rects. That is GPU work on the opengles2 renderer, under 1 ms
  of CPU a frame.
- 60 fps only while something moves, then back to the current redraw-on-change plus 1 Hz
  present.

**Font.** font8x8 at scale 2-3 is the current look. The mockups use a proportional font. A
bitmap atlas of an OFL font (rasterized at build time, for example with `fontdue`, at two or
three sizes) would give this look with the same `Surf::text` call. It is optional, the layout
works with font8x8 too.

## 5. Implementation plan

| Step | What | Reuses | Effort |
| --- | --- | --- | --- |
| 1 | Input: `Pad` gains L3, R3, F1, F2 and stick axes (`ControllerAxisMotion` LeftX..RightY, `JoyButtonDown` b0/b1 for F1/F2), Pro detection | `PadIn::read`, `controller_button` | 0.5 day |
| 2 | Controls: layers FUNCTION/KNOBS/KEYS, direct function binds, "held keeps its binding", auto-latch on R2, tap-L2 release, knob focus, stick rate encoders, `.controls` migration and new keys, family defaults | `Bind`, `Profile`, `Controls::event/step/tick`, latch code | 2-3 days |
| 3 | Side column with glyphs and key strip, hesitation overlay, port menu on MENU (help, customize, keys, MASTER, back to firmwares) | `draw_side`, `draw_help`, editor | 1.5-2 days |
| 4 | Picker: card textures, carousel and grid, family grouping and version stack, flip views (info/delete/carry), zoom into play, empty state | `Menu` state machine, `View`, `Picker::family`, `Preboots::status`, hub client | 3-4 days |
| 5 | Optional font atlas | `gfx` | 1 day |
| 6 | Device tests (standard Brick if one is around, Pro), update CONTROLS.md | harness scripts | 1-2 days |

About 9-13 working days in all. Steps 1-3 can ship before the picker.

**Risks.**

- MENU (guide) may be taken by KNULLI's hotkey handling. The L2+R2+START fallback must stay,
  and it is shown in the port menu and the coach overlay.
- Moving "leave firmware" off SELECT breaks current muscle memory. It is mitigated by a
  one-time notice. Leaving needs MENU, then a confirmation row, so it is never one accidental
  press.
- Ergonomics of R1-held + thumb combos and auto-latch must be tried by hand. They are easy to
  change in the defaults.
- The Baud Girl family default is a guess from its manual. Ship it only after a device test.
- Stick drift. The deadzone is configurable.
- The physical identity of F1/F2 is unknown.
- Texture streaming with the `mali` SDL driver is used today for one full-screen texture.
  Several small ones should be fine, but this needs a quick device test early in step 4.

## 6. Open questions

1. What are F1/F2 on your Pro? They are on the pad as KEY_F1/KEY_F2 (they may be the toggle
   switch or rear buttons). A short `evtest /dev/input/event3` while pressing things would tell.
2. Is moving "back to firmwares" from SELECT to MENU (with L2+R2+START as fallback) acceptable?
   Does MENU reach the port on your device?
3. Should the default favour Baud Girl-style menu navigation (A = enter, B = back) over playing
   notes on the face buttons, or keep notes and leave navigation to the family profile as
   proposed?

Sources: shrub.audio/guide and /editor/notes.html; baudgirl.com/work/FM-1+VA and /manual;
thefirmwarehub.com (front page, read once); timeextension.com and retrohandhelds.gg Brick Pro
reviews; the device itself.

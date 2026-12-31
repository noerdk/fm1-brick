# Updates over the air

From version 1.2.1 the port updates itself from this repository's
[GitHub releases](../../../releases), over the handheld's Wi-Fi. There's no need to copy files by hand any more,
and the version before is kept so you can go back.

To get the updater, install 1.2.1 once by hand ([README](../README.md#install)). It comes in the
new `FM-1.sh`; 1.2.0 and older cannot update themselves.

## Using it

Press **SELECT** in the picker (LOCAL or HUB). The **FM-1 updates** panel shows:

| Row | What it says |
|---|---|
| here | the version you are running |
| latest | the latest release and its date, or "this is the latest" |
| asked | when GitHub was last asked, and whether that happens by itself once a day |
| new | the release's notes, when it is newer than yours |
| before | the version kept to go back to, after an update |

| Button | Does |
|---|---|
| A | **Check now**, then **Download** once a newer version is known, then **Install now** |
| Y | **Go back** to the version before (only after an update) |
| X | **Daily check** on or off |
| B | Back to the picker (during a download: cancel it) |

When the picker finds a newer version, the header says `Update: v1.2.2` and a note says
"FM-1 v1.2.2 is out: SELECT shows it." Nothing is downloaded until you press A.

**Install now** ends FM-1, puts the new files in place and starts FM-1 again, all in a few
seconds. The picker then says "Updated from 1.2.1 to 1.2.2".

## What is checked

1. GitHub's API is asked for the latest release:
   `https://api.github.com/repos/noerdk/fm1-brick/releases/latest`. This happens at most once a day
   while the picker is shown (`updates = daily` in `fm1/ui.ini`, the default), or when you press A.
   Nothing about you or the device is sent, only the request itself with the
   `User-Agent` the HUB tab uses.
2. On **Download**, the release's `SHA256SUMS` is fetched first, then
   `FM-1-Brick-v<version>.zip`. Both have to come from
   `https://github.com/noerdk/fm1-brick/releases/download/`.
3. The zip is kept only if all of these hold:
   - its size is the one GitHub lists;
   - its SHA-256 is the one in `SHA256SUMS`, and the one in GitHub's own digest of the file where
     the API gives one;
   - its `fm1-brick` says the release's version (`fm1-brick-version=<version>`, which
     `tools/package-release.sh` also checks).
4. Only the launcher `FM-1.sh` and the plain files directly in `fm1/` are unpacked, into
   `fm1/update/staged/`. Never written by an update:
   - the firmware folder;
   - `saves/` and `hub/`;
   - the settings (`*.ini`), `fm1.last`, `fm1.runs` and the logs.

If any check fails, nothing is changed, and the panel says why, for example "Not downloaded: the zip
(3463769 bytes) is not the release's: its sha256 is not the one in SHA256SUMS. Nothing was
changed."

The trust comes from HTTPS and this repository's GitHub releases. The releases are not signed
with a key of their own.

## Putting it in place, and going back

The port never replaces its own files while it runs. `FM-1.sh` does it before the port starts:

1. **Install now** ends the port with exit status 42.
2. `FM-1.sh` copies each file the update replaces into `fm1/update/previous/`, moves the new files
   in, writes `fm1/update/trial` and starts again (now the new `FM-1.sh`, too).
3. If the new version ends with an error within 15 s, `FM-1.sh` puts the version before back at
   once and starts it. The picker then says "1.2.2 ended at once (status …): back on 1.2.1".
   Once the new version has run 15 s, or quits normally, the trial is over.
4. **Go back** (Y) does the same by hand: the files in `fm1/update/previous/` go back, and the
   ones the update added are removed.
5. If a file cannot be moved halfway through, the files already moved are put back, and the
   picker says "1.2.2 could not be put in place: nothing was changed".

The log of each step is in `fm1.log` (`Update:` lines). The step done before a restart is in
`fm1.log.1`.

## Settings

| Where | Setting |
|---|---|
| `fm1/ui.ini` | `updates = daily` (default: GitHub is asked once a day while the picker is shown) or `off` (only when you press A). X in the panel switches it. |
| `FM1_HUB_NET=0` | No network use at all: no updates, no HUB. |
| `FM1_UPDATE_URL` | Another address for the release's JSON, for testing. A `file://` address also allows `file://` assets. |

## Files

| File | What it is |
|---|---|
| `fm1/VERSION` | The version installed (from the release zip). |
| `fm1/update/latest.json`, `checked` | GitHub's last answer, and when it was asked. |
| `fm1/update/staged/` | A downloaded update waiting for the next start (`.files` lists what goes where, `.ready` is written last). |
| `fm1/update/previous/` | The files the last update replaced, to go back (`.version`, `.files`, `.added`). |
| `fm1/update/trial`, `result`, `back` | Between the port and `FM-1.sh`: a version on trial, what was done at this start, a request to go back. |

## Making a release that updates

`tools/package-release.sh <binary> v<version>` refuses a binary whose `update::VERSION` in
`engine/port/main.rs` is not `<version>`. It also writes `fm1/VERSION` into the zip. Upload the
zip and `SHA256SUMS` as the release's assets, under exactly those names. The release's notes
appear in the panel; Markdown headings are left out.

The updater was tested on a Mac through `FM-1.sh` with a `file://` release:
- an update, then going back with Y;
- a new version that exits at once, which was put back by itself;
- a zip with one byte changed, which was refused with nothing changed;
- firmware and settings left untouched.

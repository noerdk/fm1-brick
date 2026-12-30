# The Firmware Hub

The picker's HUB tab lists the FM-1 firmwares on [The Firmware Hub](https://thefirmwarehub.com)
and downloads them into the LOCAL folder. The client is the `hub` module in
`engine/port/main.rs`. How to use the tab is in [port/CONTROLS.md](../port/CONTROLS.md).

## The hub's rules, and how the port keeps them

The hub states its rules for apps under "For app and tool makers" at
<https://thefirmwarehub.com/kb/>, read 2026-12-12.

| Rule | In the port |
|---|---|
| Read `catalog.json` at most once a day, with a User-Agent that says who you are | The list is kept in `fm1/hub/catalog.json`, with the time it was read in `catalog.fetched`. It is read again only when the HUB tab is opened or its refresh row is pressed, and the copy is missing or over 24 h old. A failed attempt is not repeated within a minute. If the clock is set back, the copy counts as fresh until the clock has passed it. The refresh row says when the next read is allowed. |
| (User-Agent) | `fm1-brick-port/0.1`, for the list and the downloads. Nothing else is sent: no name, no device id, no cookies. |
| Don't read the pages | Only `catalog.json` is requested from the hub. The pages are never read, and neither are the hub's own card pictures (`card`, under `/fw/`). |
| Download the packages from the makers' releases, not from the hub | A package comes from its maker's GitHub release (`repo`, `tag`) in this order: (1) the release's direct download address, when the file name is known (`assetPkg` is a plain name, or the hub's own file name is tried); (2) GitHub's API by the asset's id; (3) the release's asset list, taking the `.fwsc` of the listed size from `github.com`. GitHub's anonymous rate limit is reported with the time to wait. |
| Install only a package whose sha256 matches the list | A download goes to a hidden `.fm1-get-<id>.part` file in `firmware/`. It is renamed to `<name> <version>.fwsc` only if its size and SHA-256 equal the list's. Otherwise it is deleted and nothing is kept. Cancelling also keeps nothing. |
| Never a package marked `chip: old` on an FM-1 with the newer flash chip | The port is an emulator and never writes to an FM-1. The chip is shown with the hub's warning. |
| Drop what drops out of the list | A package downloaded here whose firmware the list no longer has is marked "withdrawn" and is not loaded any more. Deleting it is left to the user (X). |
| Name the hub with its address, the licence, and whether you changed anything | The HUB screen shows "Firmware list: The Firmware Hub - https://thefirmwarehub.com" and "Licence CC BY 4.0. Changed here: FM-1 only, texts cut to fit." |
| Name each firmware's maker and link its repository | Each row and its details (Y) show the maker and repository. |

**robots.txt.** The code does not read or check `robots.txt`. The copy saved during development
(`build/hub-dev/robots.txt`) allows everything except `/fw/` and `/src/`. The port requests
neither: it fetches only `/catalog.json` from the hub, and packages from GitHub.

## What is shown, and what cannot be downloaded

Only entries whose `devices` include `m-vave-fm-1` and that have an id, a name, a size and a valid
SHA-256 are kept. A `repo` that is not `owner/name` is cleared. An entry is shown as "not here",
with the reason, when:

- the maker gives it out on their own page only (`linkOnly`);
- no open licence is stated (`lic` missing);
- it has no release to download from (no `repo` or `tag`).

Everything from the hub is "untested here" until it has run on the device. If it draws nothing and
plays nothing for 20 s, it is stopped and marked "does not run" (`FM1_WATCHDOG_SECS`).

Files you copied in yourself are matched to hub entries by SHA-256, only to show maker, version
and "update available". The hub client never changes or deletes them.

## Pictures on the cards

A card shows a real picture where there is one, else the art the port makes from the name.

- **LOCAL:** the firmware's own screen as you last left it here, then the hub's picture of it,
  then the art.
- **HUB:** the hub's picture, then the firmware's own screen if it has run here, then the art.

**The firmware's own screen.** When you leave a firmware (F1, the port menu), the port writes its
LCD as it was to `fm1/saves/<sha>.screen` (240 x 240, RGB565, about 113 KB). A blank screen is not
kept. It is made from the firmware, so like the saves it stays on the device and is never
committed or uploaded.

**The hub's picture** is the maker's own card picture: the file named by `image` in the maker's
`fmhub.json`, as the hub's list carries it (`fmhub.data.image`). The hub's copies (`card`, under
`/fw/`, which its `robots.txt` keeps clients out of) are never requested.

| | |
|---|---|
| From where | `https://raw.githubusercontent.com/<repo>/HEAD/<image>`: the maker's GitHub repository (`repo` in the list), not the hub. |
| How | The same `curl`/`wget` child process as the downloads, User-Agent `fm1-brick-port/0.1`, nothing else sent. Only HTTP 200 is kept, at most 4 MB. |
| When | Only for cards on the screen or the next row (LOCAL: the cards in view), on two worker threads at most. A card that has left the screen for 2 s is not fetched. |
| How often | Once per firmware and hub commit (`fmhub.sha`): the picture is scaled down once to at most 320 x 320 and kept as `fm1/hub/pics/<id>-<sha>.png`. The original is not kept. When the list carries a new `fmhub.sha`, the new picture is fetched and the older file of that id is deleted. |
| Formats | PNG and JPEG (`png` and `zune-jpeg`). WebP (10 of 360 pictures in the list of 2026-12-13) is not decoded: those cards keep the art. |
| On failure | A picture that cannot be had (HTTP error, not PNG/JPEG, over 4 MB) is not tried again the same day (UTC), noted in `<id>-<sha>.fail`. Without a connection, no picture is tried again that day (`pics/offline`), unless the hub's list is read again successfully in the meantime. The card quietly keeps the art. |
| `FM1_HUB_NET=0` | No picture is fetched. Pictures already kept are still shown. |

The log has one line per picture fetched (`Pics: <id>-<sha>: N bytes from <repo> in X ms`) and
one line per HUB visit: pictures asked for, read from the cache, fetched (KB), failed, and when
the first was asked for and the last was ready.

The pictures belong to their makers (see Licence). They are shown as the hub shows them and kept
only on the device.

## Network

- Requests run in `curl` (or `wget` if there is no curl) child processes on their own threads,
  never on the picker's thread. Pictures are decoded and scaled on those threads too, and are
  uploaded to the GPU once, as part of their card's texture. Timeouts: connect 15 s, a whole request 600 s.
- Without a connection the tab says OFFLINE and shows the list kept on the device.
- `FM1_HUB_NET=0` turns off all network use. `FM1_HUB_URL` points the list at another address
  (testing, also `file://`).
- The JSON parser is the port's own, small one. The port has no JSON crate.

## Licence

The hub's list (its selection, checks, identities, chips, loaders and versions) is licensed
CC BY 4.0. The makers' texts and pictures in it belong to the makers. The firmware packages are
the makers', under the licences they state. None of them are in this repository.

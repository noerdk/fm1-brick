#!/bin/sh
# package-release.sh <fm1-brick binary> <version>: the release zip, laid out as KNULLI's roms/
# share (docs/building.md, "Packaging a release"), into build/release/.
set -eu
bin=$1
version=$2
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
out="$root/build/release"
stage="$out/FM-1-Brick-$version"
# (the binary has to say the version it is packaged as: an update checks it, see docs/updates.md)
grep -a -q "fm1-brick-version=${version#v}" "$bin" || { echo "$bin does not say fm1-brick-version=${version#v} (update::VERSION in main.rs)" >&2; exit 1; }
rm -rf "$stage"
mkdir -p "$stage/ports/fm1/firmware"
cp "$root/port/FM-1.sh" "$stage/ports/FM-1.sh"
cp "$bin" "$stage/ports/fm1/fm1-brick"
chmod 755 "$stage/ports/FM-1.sh" "$stage/ports/fm1/fm1-brick"
# (what FM-1.sh says it replaced when an update goes in)
echo "${version#v}" > "$stage/ports/fm1/VERSION"
cp "$root/LICENSE" "$stage/ports/fm1/LICENSE.txt"
cp "$root/licenses/fm1-emu-LICENSE" "$stage/ports/fm1/LICENSE-fm1-emu.txt"
cp "$root/licenses/FidelityFX-FSR-LICENSE" "$stage/ports/fm1/LICENSE-FidelityFX-FSR.txt"
cp "$root/port/font/OFL-Barlow.txt" "$root/port/font/OFL-PressStart2P.txt" "$stage/ports/fm1/"
# the launcher's artwork and its entry (PortMaster's gameinfo.xml; the same <game> goes in
# ports/gamelist.xml for EmulationStation without PortMaster)
cp "$root/port/art/cover.png" "$root/port/art/marquee.png" "$root/port/gameinfo.xml" "$stage/ports/fm1/"
cat > "$stage/ports/fm1/firmware/README.txt" <<'TXT'
Put your FM-1 firmware packages (.fwsc) here, or download them with the HUB tab.
No firmware comes with this port.
TXT
cat > "$stage/README.txt" <<TXT
FM-1 for the TrimUI Brick $version (Brick, Brick Pro and Smart Pro)

Copy the "ports" folder onto the SD card's roms/ share (on the device: /userdata/roms/ports),
put .fwsc firmware packages into ports/fm1/firmware/ (or use the HUB tab), update the game
lists in EmulationStation and open FM-1 under Ports. For the artwork in the list, copy the
<game> entry of ports/fm1/gameinfo.xml into ports/gamelist.xml (PortMaster does this itself).

MIDI on a Brick Pro: a controller (an FM-1 running CTL-1, a USB MIDI keyboard) goes in the USB-C
port on the back; a computer (FM-1 Brick as a MIDI instrument and audio input) in the lower one.
Both work at once. More: https://github.com/noerdk/fm1-brick/blob/main/docs/midi.md
TXT
zip="$out/FM-1-Brick-$version.zip"
rm -f "$zip"
(cd "$stage" && zip -q -r -X "$zip" README.txt ports)
(cd "$out" && shasum -a 256 "FM-1-Brick-$version.zip" > SHA256SUMS && cp "$stage/ports/fm1/fm1-brick" "fm1-brick-$version-aarch64" && shasum -a 256 "fm1-brick-$version-aarch64" >> SHA256SUMS)
echo "$zip"
cat "$out/SHA256SUMS"

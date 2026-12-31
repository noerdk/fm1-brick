#!/bin/sh
set -eu

dir="$(dirname "$0")/fm1"
mkdir -p "$dir/firmware"
# The last five logs are kept: fm1.log is this launch, fm1.log.1 the one before, up to fm1.log.4
# (a session that lagged used to be overwritten by the next launch).
i=4
while [ "$i" -gt 0 ]; do
    prev=$((i - 1))
    from="$dir/fm1.log"
    [ "$prev" -gt 0 ] && from="$dir/fm1.log.$prev"
    [ -f "$from" ] && mv -f "$from" "$dir/fm1.log.$i"
    i=$prev
done
exec >"$dir/fm1.log" 2>&1
printf 'FM-1 started %s\n' "$(date '+%Y-%m-%d %H:%M:%S' 2>/dev/null)"
# Updates of the port itself (the picker's SELECT, docs/updates.md). The port downloads a release,
# checks it and unpacks its files into fm1/update/staged/, then ends with status 42; here those
# files are put in place (only the ones listed in staged/.files: this script and plain files of
# fm1/), the ones they replace kept in fm1/update/previous/, and FM-1 starts again. A new version
# that ends with an error in its first 15 s (it removes fm1/update/trial once it has run that
# long) is put back at once by the version before; fm1/update/back (Y in the panel) goes back by
# hand. FM1_UPDATER tells the port that this script does this.
export FM1_UPDATER=1
upd="$dir/update"
ports="$(dirname "$0")"
upd_ok() { # a path an update may write: relative, no "..", no hidden names
    case "$1" in "" | /* | *..* | .* | */.*) return 1 ;; esac
}
upd_restore() { # $1: a backup made by upd_apply: its files back in place, the ones added removed
    [ -f "$1/.added" ] && while IFS= read -r rel; do upd_ok "$rel" && rm -f "$ports/$rel"; done < "$1/.added"
    [ -f "$1/.files" ] && while IFS= read -r rel; do
        upd_ok "$rel" && [ -f "$1/$rel" ] && mv -f "$1/$rel" "$ports/$rel"
    done < "$1/.files"
    chmod 755 "$ports/FM-1.sh" "$dir/fm1-brick" 2>/dev/null
    return 0
}
upd_apply() {
    new=$(cat "$upd/staged/.version" 2>/dev/null)
    old=$(cat "$dir/VERSION" 2>/dev/null || echo "the version before")
    b="$upd/previous.new"
    rm -rf "$b" && mkdir -p "$b" || return 1
    : > "$b/.files"; : > "$b/.added"; echo "$old" > "$b/.version"
    ok=1
    while IFS= read -r rel; do
        upd_ok "$rel" || continue
        [ -f "$upd/staged/$rel" ] || { ok=0; break; }
        if [ -f "$ports/$rel" ]; then
            mkdir -p "$b/$(dirname "$rel")" && cp -p "$ports/$rel" "$b/$rel" || { ok=0; break; }
            echo "$rel" >> "$b/.files"
        else
            echo "$rel" >> "$b/.added"
        fi
    done < "$upd/staged/.files"
    if [ "$ok" = 1 ]; then
        while IFS= read -r rel; do
            upd_ok "$rel" || continue
            mkdir -p "$ports/$(dirname "$rel")" && mv -f "$upd/staged/$rel" "$ports/$rel" || { ok=0; break; }
        done < "$upd/staged/.files"
    fi
    if [ "$ok" = 1 ]; then
        chmod 755 "$ports/FM-1.sh" "$dir/fm1-brick" 2>/dev/null
        rm -rf "$upd/previous" && mv "$b" "$upd/previous"
        echo "$new" > "$upd/trial"
        echo "updated $old $new" > "$upd/result"
        printf 'Update: %s put in place (was %s); the files it replaced are in fm1/update/previous\n' "$new" "$old"
    else
        upd_restore "$b"; rm -rf "$b"
        echo "error $new" > "$upd/result"
        printf 'Update: %s could not be put in place; %s kept as it was\n' "$new" "$old"
    fi
    rm -rf "$upd/staged"
}
upd_back() { # $1: back (asked for) or failed; $2: the exit status
    [ -f "$upd/previous/.files" ] || return 1
    cur=$(cat "$dir/VERSION" 2>/dev/null || echo "this version")
    was=$(cat "$upd/previous/.version" 2>/dev/null || echo "the version before")
    upd_restore "$upd/previous"
    rm -rf "$upd/previous" "$upd/trial" "$upd/staged"
    echo "$1 $cur $was ${2:-}" > "$upd/result"
    printf 'Update: %s put back (%s: %s)\n' "$was" "$1" "$cur"
}
if [ -z "${FM1_UPDATE_PASS:-}" ]; then
    if [ -f "$upd/back" ]; then
        rm -f "$upd/back"
        upd_back back && FM1_UPDATE_PASS=1 exec /bin/sh "$0" "$@"
    elif [ -f "$upd/staged/.ready" ] && [ -f "$upd/staged/.files" ]; then
        upd_apply
        FM1_UPDATE_PASS=1 exec /bin/sh "$0" "$@"
    fi
fi
unset FM1_UPDATE_PASS
# KNULLI's TrimUI SDL2 build exposes its framebuffer/EGL backend as "mali".
export SDL_VIDEODRIVER="${FM1_SDL_VIDEODRIVER:-mali}"
# PipeWire's socket is in /var/run: EmulationStation sets this, a shell over SSH does not (no sound)
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/var/run}"
export FM1_KNULLI_LAYOUT=1
# The new engine runs every firmware by default; FM1_ENGINE=upstream
# (or 0) runs upstream's emulator instead.
export FM1_THREADED_CORE1="${FM1_THREADED_CORE1:-1}"
# Experiments, untested on the Brick:
# - the emulator thread and the core 1 worker each on a core of their own, at nice -10
#   (FM1_PIN=0 turns this off; FM1_NICE=<n> changes the nice value; FM1_RT=<1..99> uses SCHED_FIFO)
export FM1_EMU_CPU="${FM1_EMU_CPU:-2}"
export FM1_CORE1_CPU="${FM1_CORE1_CPU:-3}"
# - deep6, all left at their defaults here: FM1_BOOT_AHEAD=1
#   runs a boot unpaced and muted until the emulator keeps ahead of real time (default off);
#   FM1_AUDIO_LEAD_MS sets the audio kept ahead (default 40). The port logs a "Switches:" line
#   with what took effect.
# - deep8 (section 12), defaults in the binary: the audio lead grows by 5 ms each time the
#   device's queue runs empty, up to FM1_AUDIO_LEAD_MAX_MS (default 80; 40 keeps it fixed), and
#   shrinks again after 5 s without; FM1_SDL_SLEEP_US (default 4000) is the SDL thread's poll
#   interval; FM1_FPS (default 30) the most LCD frames a second; FM1_SDL_CPUS=auto keeps SDL's and
#   the audio client's threads off the emulator's CPUs (default off: no gain measured).
#   Core: FM1_JIT_REP=0 and FM1_CORE1_THROUGH=0 turn off the two exact deep8 changes.
# - preboot (section 13): while the picker is shown, the firmwares (at most two) boot behind it,
#   muted, undrawn and without input, the one chosen last on the emulator's CPUs and the other on
#   the two CPUs left at nice FM1_PREBOOT_NICE (default 10). Each parks once its boot is over and
#   it has kept ahead of real time for two steady guest seconds (its threads then use no CPU);
#   the chosen one resumes with a warm JIT, the other is dropped unsaved. Chosen before that, the
#   boot goes on in view, muted until the firmware's boot is over. FM1_PREBOOT=seq boots them one
#   after the other, FM1_PREBOOT=0 boots a firmware when it is chosen, as before. The last choice
#   is remembered in fm1/fm1.last.
export FM1_PREBOOT="${FM1_PREBOOT:-1}"
#   FM1_PREBOOT_WARM=<n> (default 0: off) also plays n muted notes to each firmware once it is
#   ready and waits for them to die away, so that a played note's code is compiled too: a
#   firmware's first 5 s after a choice then ran at 0.98x instead of 0.90x under played notes. Off
#   because the firmware has then heard keys nobody pressed: nothing is saved, but its screen may
#   not be the picture it had before the notes.
export FM1_PREBOOT_WARM="${FM1_PREBOOT_WARM:-0}"
# - deep10 (section 14): every 5 s the log says where the emulator thread's time went ("Thread
#   time", "Core 1", "CPUs busy", "New code", "Audio queue", "Longest").
#   FM1_DIAG=0 leaves those lines out. Core: FM1_ISA_SCAN=1 decodes new guest
#   code as before deep10 (slower, same result); FM1_PAR_SPIN=1 makes the emulator thread spin
#   instead of yielding while it waits for core 1 (no gain measured; default off).
# - controls and menu (section 16, port/CONTROLS.md): the controller has layers (hold L2: the
#   panel's 14 buttons; hold R2: the knobs; both: where the four notes sit; MENU, or START
#   with both held: help).
#   FM1_CONTROLS=classic gives the mapping before that. The picker has two tabs, LOCAL (this
#   folder's firmware/) and HUB (The Firmware Hub's list, https://thefirmwarehub.com, kept in
#   fm1/hub/ and read from the hub at most once a day; packages come from their makers' GitHub
#   releases with curl and are installed only if their sha256 is the list's). FM1_HUB_NET=0: no
#   network use at all. fm1/fm1.runs remembers how each firmware ran here. A firmware that has
#   drawn nothing and played nothing FM1_WATCHDOG_SECS (default 20; 0: off) after its start is
#   ended and marked "does not run". A USB MIDI keyboard plays the panel's keys (FM1_MIDI=midi:
#   the firmware's MIDI IN instead; FM1_MIDI=0: off).
# - warm lists (sections 17, 19): saves/<sha256>.warm, what a firmware's sessions compiled, made ahead behind the picker; FM1_WARM=0: off.
printf 'FM-1 SDL video backend: %s\n' "$SDL_VIDEODRIVER"
# While FM-1 runs, let the CPU reach its top frequency (KNULLI caps it at 1.608 of 1.8 GHz;
# a firmware measured 8% faster). Put back as it was on the way out. FM1_CPU_MAX=0 leaves it alone.
# And keep it there (the lowest frequency raised to the top too): KNULLI's governor (schedutil)
# lowers the clock of all four cores while the emulator sleeps between its runs, and the run after
# such a sleep took up to three times as long (a Brick Pro, Baud Girl: ~12 runs a second of 8-12 ms
# instead of 3, and the sound's queue ran empty about 11 times in 2 minutes; held at the top, no
# run over 7 ms and no empty queue). FM1_CPU_FLOOR=0 leaves the lowest frequency alone.
restore=""
restore_min=""
if [ "${FM1_CPU_MAX:-1}" != 0 ]; then
    for policy in /sys/devices/system/cpu/cpufreq/policy*; do
        [ -w "$policy/scaling_max_freq" ] && [ -r "$policy/cpuinfo_max_freq" ] || continue
        restore="$restore $policy:$(cat "$policy/scaling_max_freq")"
        cat "$policy/cpuinfo_max_freq" > "$policy/scaling_max_freq" 2>/dev/null || true
        if [ "${FM1_CPU_FLOOR:-1}" != 0 ] && [ -w "$policy/scaling_min_freq" ]; then
            restore_min="$restore_min $policy:$(cat "$policy/scaling_min_freq")"
            cat "$policy/scaling_max_freq" > "$policy/scaling_min_freq" 2>/dev/null || true
        fi
        printf 'CPU %s max: %s kHz, min: %s kHz\n' "${policy##*/}" "$(cat "$policy/scaling_max_freq")" "$(cat "$policy/scaling_min_freq" 2>/dev/null)"
    done
fi
put_back() {
    # (the lowest first: it may not be put above the highest)
    for entry in $restore_min; do
        echo "${entry#*:}" > "${entry%%:*}/scaling_min_freq" 2>/dev/null || true
    done
    for entry in $restore; do
        echo "${entry#*:}" > "${entry%%:*}/scaling_max_freq" 2>/dev/null || true
    done
    # The port pauses KNULLI's LED daemon (SIGSTOP) while it lights LEDs (leds = on) and continues
    # it on every exit it sees; this continues it in any case (a crash, SIGKILL), unconditionally.
    rgb=$(cat /var/run/knulli-rgb.pid 2>/dev/null || true)
    [ -n "$rgb" ] && kill -CONT "$rgb" 2>/dev/null || true
}
# While FM-1 runs, the Brick is also a USB MIDI instrument and audio input: plugged into a computer with a USB-C
# data cable it shows up there as "FM-1 Brick" (Linux's USB MIDI gadget, f_midi), and what the
# computer plays on it reaches the port like a USB MIDI keyboard's notes (the port reads every
# /dev/snd/midiC*D*). Set up only if the USB port is in device mode and no other gadget uses it;
# taken down again on the way out, whatever way the port ends. FM1_USB_MIDI=0: never.
gadget=/sys/kernel/config/usb_gadget/fm1brick
usb_midi_up() {
    [ "${FM1_USB_MIDI:-1}" != 0 ] || return 0
    udc=$(ls /sys/class/udc 2>/dev/null | head -1)
    [ -n "$udc" ] || return 0
    grep -qs usb_device /sys/devices/platform/soc*/*.usbc0/otg_role || { echo "USB MIDI: the USB port is not in device mode"; return 0; }
    grep -qs " /sys/kernel/config " /proc/mounts || mount -t configfs none /sys/kernel/config 2>/dev/null || return 0
    for g in /sys/kernel/config/usb_gadget/*/UDC; do
        [ -f "$g" ] && [ "$g" != "$gadget/UDC" ] && [ -n "$(cat "$g" 2>/dev/null)" ] && { echo "USB MIDI: the USB port is used by another gadget"; return 0; }
    done
    mkdir -p "$gadget" 2>/dev/null || return 0
    (
        cd "$gadget" || exit 1
        echo 0x1d6b > idVendor; echo 0x0104 > idProduct; echo 0x0100 > bcdDevice; echo 0x0200 > bcdUSB
        mkdir -p strings/0x409 configs/c.1/strings/0x409 functions/midi.usb0 || exit 1
        # (u6) and a USB audio input for the computer: what FM-1 plays (44.1 kHz, 16 bit,
        # stereo; nothing from the computer to the Brick). FM1_USB_AUDIO=0: MIDI only.
        if [ "${FM1_USB_AUDIO:-1}" != 0 ] && mkdir -p functions/uac2.usb0 2>/dev/null; then
            echo 3 > functions/uac2.usb0/p_chmask; echo 44100 > functions/uac2.usb0/p_srate; echo 2 > functions/uac2.usb0/p_ssize
            echo 0 > functions/uac2.usb0/c_chmask 2>/dev/null || { echo 3 > functions/uac2.usb0/c_chmask; echo 44100 > functions/uac2.usb0/c_srate; echo 2 > functions/uac2.usb0/c_ssize; }
            [ -f functions/uac2.usb0/function_name ] && echo "FM-1 Brick" > functions/uac2.usb0/function_name
            [ -e configs/c.1/uac2.usb0 ] || ln -s functions/uac2.usb0 configs/c.1/
        fi
        echo "fm1-brick" > strings/0x409/manufacturer
        echo "FM-1 Brick" > strings/0x409/product
        echo "fm1brick" > strings/0x409/serialnumber
        echo "MIDI and audio" > configs/c.1/strings/0x409/configuration
        echo 100 > configs/c.1/MaxPower
        echo "FM-1 Brick" > functions/midi.usb0/id
        [ -e configs/c.1/midi.usb0 ] || ln -s functions/midi.usb0 configs/c.1/
        [ -n "$(cat UDC)" ] || echo "$udc" > UDC
    ) 2>/dev/null && echo "USB MIDI: on ($udc, shows up as \"FM-1 Brick\")" || { echo "USB MIDI: could not be set up"; usb_midi_down; }
}
usb_midi_down() {
    [ -d "$gadget" ] || return 0
    echo "" > "$gadget/UDC" 2>/dev/null
    rm -f "$gadget/configs/c.1/midi.usb0" "$gadget/configs/c.1/uac2.usb0"
    rmdir "$gadget/configs/c.1/strings/0x409" "$gadget/configs/c.1" "$gadget/functions/midi.usb0" "$gadget/functions/uac2.usb0" "$gadget/strings/0x409" "$gadget" 2>/dev/null
    return 0
}
trap 'put_back; usb_midi_down' EXIT
trap 'exit 1' INT TERM
usb_midi_up
status=0
"$dir/fm1-brick" "$dir" || status=$?
printf 'FM-1 exited with status %s\n' "$status"
# (an update to put in place or the version before to go back to: status 42; a new version that
# ended with an error before it had run 15 s: the version before back)
again=0
[ "$status" = 0 ] && rm -f "$upd/trial"
if [ "$status" = 42 ]; then
    again=1
elif [ -f "$upd/trial" ] && [ "$status" != 0 ] && upd_back failed "$status"; then
    again=1
fi
if [ "$again" = 1 ]; then
    put_back; usb_midi_down; trap - EXIT INT TERM
    exec /bin/sh "$0" "$@"
fi
exit "$status"

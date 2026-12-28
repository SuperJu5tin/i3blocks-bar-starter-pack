#!/usr/bin/env bash

ib_sys_root="${SYS_ROOT:-/sys}"
ib_proc_root="${PROC_ROOT:-/proc}"
ib_runtime="${XDG_RUNTIME_DIR:-/tmp}/i3blocks"

ib_mkdir_runtime() {
    mkdir -p "$ib_runtime" 2>/dev/null || ib_runtime="/tmp/i3blocks"
    mkdir -p "$ib_runtime" 2>/dev/null || true
}

ib_pango_escape() {
    local s="$1"
    s=${s//&/&amp;}; s=${s//</&lt;}; s=${s//>/&gt;}
    printf '%s' "$s"
}

ib_fmt_bytes() {
    awk -v b="$1" 'BEGIN { if (b>=1048576) printf "%.1fM/s",b/1048576; else if (b>=1024) printf "%.0fK/s",b/1024; else printf "%dB/s",b }'
}

ib_cpu_temp() {
    local hw name sensor temp
    for hw in "$ib_sys_root"/class/hwmon/hwmon*; do
        [[ -r "$hw/name" && -r "$hw/temp1_input" ]] || continue
        name=$(<"$hw/name")
        case "$name" in
            k10temp|coretemp|zenpower|cpu_thermal|soc_thermal)
                sensor=$(<"$hw/temp1_input"); temp=$(( sensor / 1000 ))
                [[ "$temp" =~ ^[0-9]+$ ]] && printf '%s' "$temp" && return 0
                ;;
        esac
    done
    for hw in "$ib_sys_root"/class/thermal/thermal_zone*; do
        [[ -r "$hw/type" && -r "$hw/temp" ]] || continue
        name=$(<"$hw/type")
        case "$name" in *cpu*|*x86*|*pkg*|*soc*)
            sensor=$(<"$hw/temp"); temp=$(( sensor / 1000 ))
            [[ "$temp" =~ ^[0-9]+$ ]] && printf '%s' "$temp" && return 0
        esac
    done
    return 1
}

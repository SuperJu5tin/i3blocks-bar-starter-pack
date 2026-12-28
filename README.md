# Portable i3 + i3blocks status bar

## Contents

- A fixed leading chevron
- Media play/pause title, hidden with no active MPRIS player
- Volume/mute and default audio device; Bluetooth device name receives blue inline Pango styling
- CPU utilization with optional AMD/Intel temperature
- RAM utilization
- Battery level and power profile on systems with a system battery (peripheral batteries are ignored); percentage and battery icon turn green while charging, amber at 30% or below, red at 15% or below
- GPU utilization/temperature for AMD, Intel, and NVIDIA; omitted entirely when no usable GPU metric exists
- Default-route network receive/transmit throughput
- Date and 24-hour time

## Hardware support

- **CPU:** reads `/proc/stat`. Temperature uses AMD `k10temp`/`zenpower`, Intel `coretemp`, common thermal zones, and CPU thermal hwmon names. If unavailable, only utilization is shown.
- **AMD or Intel GPU:** reads DRM `gpu_busy_percent` and associated hwmon temperature sysfs.
- **NVIDIA GPU:** uses `nvidia-smi` as a fallback if installed. The GPU block is omitted if neither a sysfs usage metric nor NVIDIA tooling is available.
- **No GPU:** the script exits without text, so i3blocks omits the block and it consumes no width.
- **Battery:** reads kernel power-supply entries at runtime. It accepts `scope=System` or standard `BATn` devices, ignores `scope=Device` peripherals, and hides the block when no likely system battery is found. Percentage/icon colors are green while charging, amber at 30% or below, and red at 15% or below.
- **Power profile:** if `powerprofilesctl get` succeeds, shows a rocket for `performance`, a speedometer for `balanced`, and a leaf for `power-saver`; unavailable/unknown profiles hide only that icon. The script does not change profiles or install a power manager.
- **Network:** resolves the default route with `ip`; counters come from `/sys/class/net`. It shows `󰈀 offline` without a route/counters.
- **Audio:** `pamixer` handles volume/mute; `pactl` resolves the friendly default sink. Missing tools yield `󰕾 n/a` rather than breaking the bar.
- **Media:** requires `playerctl` and an MPRIS player. Missing playerctl/player output produces no block.

## Packages

Typical Arch/CachyOS package names: `i3-wm i3blocks playerctl pamixer libpulse iproute2 procps-ng ttf-hack-nerd`.
Typical Debian/Ubuntu package names: `i3 i3blocks playerctl pamixer pulseaudio-utils iproute2 procps fonts-hack-nerd`.
Package names vary; use your distribution's package names for these tools and a Nerd Font.

Optional GPU tools:
- AMD/Intel: kernel DRM sysfs support
- NVIDIA: `nvidia-smi` from the NVIDIA driver package

## Install

1. Copy and extract this archive.
2. Install i3, i3blocks, Bash, iproute2, procps, a Nerd Font, and optional media/audio tools.
3. Run `./install.sh`. Existing `~/.config/i3blocks` is backed up under `~/.config/backups`.
4. Merge `i3-bar-snippet.conf` into `~/.config/i3/config`, replacing an existing bar block.
5. Run `i3 -C ~/.config/i3/config`, then reload i3.

The package does not install system packages, alter keybindings, change monitor layout, or copy wallpaper/session settings.

## Architecture

The scripts share `scripts/lib.sh` for Pango escaping, byte formatting, CPU temperature lookup, and runtime-state directory handling. Each script is executable and fails closed when its hardware/tool source is unavailable.

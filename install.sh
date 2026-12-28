#!/usr/bin/env bash
set -Eeuo pipefail
PACK_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
TARGET="${XDG_CONFIG_HOME:-$HOME/.config}/i3blocks"
BACKUP_ROOT="${XDG_CONFIG_HOME:-$HOME/.config}/backups"
mkdir -p "$BACKUP_ROOT"
if [[ -d "$TARGET" ]]; then
    stamp=$(date +%Y%m%d-%H%M%S)
    backup="$BACKUP_ROOT/i3blocks-portable-backup-$stamp.tar.gz"
    tar -czf "$backup" -C "$(dirname -- "$TARGET")" i3blocks
    printf 'Backed up existing config: %s\n' "$backup"
fi
mkdir -p "$(dirname -- "$TARGET")"
rm -rf "$TARGET"
cp -a "$PACK_DIR/i3blocks" "$TARGET"
chmod +x "$TARGET"/scripts/*
printf 'Installed: %s\n' "$TARGET"
printf 'Merge %s into your i3 config, then run: i3 -C\n' "$PACK_DIR/i3-bar-snippet.conf"

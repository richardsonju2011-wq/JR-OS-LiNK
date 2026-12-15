#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ $EUID != 0 ]]; then exec sudo bash "$0" "$@"; fi
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y live-build debootstrap xorriso squashfs-tools grub-efi-amd64-bin mtools dosfstools ca-certificates
chmod +x auto/config config/hooks/live/0100-enable-link.hook.chroot config/includes.chroot/usr/local/bin/jr-display
lb config noauto --mode debian --distribution trixie --architectures amd64 --binary-images iso-hybrid --bootloaders grub-efi --archive-areas 'main contrib non-free-firmware' --bootappend-live 'boot=live components quiet' --debian-installer live --debian-installer-gui true --apt-recommends false
grep -E 'LB_DISTRIBUTION=|LB_ARCHIVE_AREAS=' config/common config/bootstrap config/chroot 2>/dev/null || true
lb build

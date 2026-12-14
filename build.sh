#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ $EUID != 0 ]]; then exec sudo bash "$0" "$@"; fi
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y live-build debootstrap xorriso squashfs-tools grub-efi-amd64-bin mtools dosfstools ca-certificates
lb config
lb build

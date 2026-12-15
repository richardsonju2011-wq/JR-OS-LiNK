# JR OS LiNK Build 005 — internal installation

This image enables Debian's graphical live installer. Boot the USB in UEFI mode and choose the graphical installation entry if available. The live boot entry remains available for testing.

Back up all files before installation. Select the intended internal disk carefully. Guided whole-disk partitioning erases existing operating systems and data on that disk. Do not proceed unless you own the device and have permission to erase it. Keep the USB until the installed system has been verified.

The live installer is intended to copy the JR OS LiNK filesystem to the target and install a UEFI bootloader. No unattended partitioning or disk selection is configured. Installer boot, disk installation, and installed monitor-mode startup must be tested before this is considered production ready.

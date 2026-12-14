# JR OS LiNK — BARLA Build 001

Experimental Debian 13 (Trixie) x86-64 UEFI live USB operating system designed to use BARLA as a fullscreen USB capture-card monitor.

Build on GitHub: **Actions → Build JR OS LiNK → Run workflow**. Download the ISO artifact only if the build succeeds. This prototype has not been tested on BARLA.

**Safety:** Live boot only, no installer, no internal storage changes. Use a spare USB and carefully verify the destination before imaging. Do not flash or modify firmware.

Current prototype: Xorg + FFplay + UVC/V4L2; video only, audio pending. USB webcams can be incorrectly selected. Latency and 60 FPS are not verified. An unprivileged display session, verified Secure Boot support, and AMD GPU compatibility remain future work.

Build locally on a Debian 13 amd64 machine with `sudo bash ./build.sh`, or use the provided CI workflow.

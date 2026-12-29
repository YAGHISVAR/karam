#!/usr/bin/env bash
# Keep the ASUS laptop's fans at full speed while a training runs, then set them back to automatic.
# Changing the fans needs root: sudo sim/max_fans.sh
# Start it before the training. It ends when the training ends, or with Ctrl+C.
set -euo pipefail

for dir in /sys/class/hwmon/hwmon*; do
    [ "$(cat "$dir/name")" = asus ] && fans=$dir
done
[ -n "${fans:-}" ] || { echo "No ASUS fan control found" >&2; exit 1; }
[ -w "$fans/pwm1_enable" ] && [ "$(id -u)" = 0 ] || { echo "Run it with sudo: sudo sim/max_fans.sh" >&2; exit 1; }

set_all() { for fan in "$fans"/pwm[123]_enable; do echo "$1" > "$fan"; done; }   # 0 = full speed, 2 = automatic
trap 'set_all 2; echo "Fans are back to automatic."' EXIT
trap 'exit 130' INT TERM HUP

running() { pgrep -f 'python3 sim/cool_run.py' > /dev/null; }
set_all 0
echo "Fans are at full speed. Start the training now, or press Ctrl+C to go back to automatic."
until running; do sleep 1; done
while running; do sleep 2; done

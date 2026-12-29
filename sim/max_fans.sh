#!/usr/bin/env bash
# Keep the ASUS laptop's fans at 80% power while a training runs, then set them back to automatic.
# Changing the fans needs root: sudo sim/max_fans.sh
# Start it before the training. It ends when the training ends, or with Ctrl+C.
set -euo pipefail

POWER=80   # percent; 100 is louder and wears the fans faster

for dir in /sys/class/hwmon/hwmon*; do
    case "$(cat "$dir/name")" in
        asus) speeds=$dir ;;
        asus_custom_fan_curve) curves=$dir ;;
    esac
done
[ -n "${speeds:-}" ] && [ -n "${curves:-}" ] || { echo "No ASUS fan control found" >&2; exit 1; }
[ "$(id -u)" = 0 ] || { echo "Run it with sudo: sudo sim/max_fans.sh" >&2; exit 1; }

rpm() { cat "$speeds"/fan[123]_input | tr '\n' ' '; }
total() { cat "$speeds"/fan[123]_input | awk '{s += $1} END {print s}'; }
running() { pgrep -f 'python3 sim/cool_run.py' > /dev/null; }

automatic() {
    for fan in 1 2 3; do
        echo 3 > "$curves/pwm${fan}_enable" || true   # load the factory curve again
        echo 2 > "$curves/pwm${fan}_enable" || true   # and let the laptop control the fan
    done
    echo "Fans are back to automatic."
}
trap automatic EXIT
trap 'exit 130' INT TERM HUP

before=$(total)
echo "Fans now: $(rpm)RPM. Speeding up..."
for fan in 1 2 3; do
    # A fan curve has 8 points, from cool to hot. Ask for the same power (0-255) at all of them.
    for point in 8 7 6 5 4 3 2 1; do echo $((POWER * 255 / 100)) > "$curves/pwm${fan}_auto_point${point}_pwm"; done
    echo 1 > "$curves/pwm${fan}_enable"
done
sleep 10
echo "Fans now: $(rpm)RPM."
if [ "$(total)" -lt $((before * 5 / 4)) ]; then
    echo "The fans did not speed up much. Do not count on them." >&2
fi
echo "Start the training now, or press Ctrl+C to go back to automatic."
until running; do sleep 1; done
while running; do sleep 2; done

"""Run a training and pause it whenever the laptop gets too hot.

Pausing freezes the training where it is. It continues from the same step once the laptop has cooled down.
A training only starts while sudo sim/max_fans.sh is running in another terminal. Put it in front of any command:
python3 sim/cool_run.py env -u PYTHONPATH venvs/isaaclab/bin/python sim/lab.py train ...
"""

import ctypes
import os
import signal
import subprocess
import sys
import time
from collections import deque
from pathlib import Path

CPU_PAUSE = 85  # C, average over WINDOW readings, so that a one-second jump does not count
CPU_PAUSE_NOW = 95  # C, a single reading
GPU_PAUSE = 80  # C
CPU_RESUME, GPU_RESUME = 65, 60  # C, close to normal for this laptop when idle
WINDOW = 5  # readings, one per second
MAX_WAIT = 600  # s, give up if it has not cooled down by then
CORES = range(12, 20)  # the slower, cooler CPU cores of the Core Ultra 7 155H


def temps():
    """CPU and GPU temperature in C."""
    zone = next(z for z in Path("/sys/class/thermal").glob("thermal_zone*") if "x86_pkg_temp" in (z / "type").read_text())
    query = ["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader"]
    gpu = subprocess.run(query, capture_output=True, text=True, check=True, timeout=10).stdout
    return int((zone / "temp").read_text()) / 1000, int(gpu)


def fans_are_on():
    """Whether sim/max_fans.sh controls all the fans (1 means that our own fan curve is in use)."""
    for name in Path("/sys/class/hwmon").glob("hwmon*/name"):
        if name.read_text().strip() == "asus_custom_fan_curve":
            return all((name.parent / f"pwm{fan}_enable").read_text().strip() == "1" for fan in (1, 2, 3))
    return False


def prepare_child():
    os.setsid()  # its own group, so that we can pause all of it
    ctypes.CDLL(None).prctl(1, signal.SIGTERM)  # end the training if this tool dies
    os.nice(15)
    os.sched_setaffinity(0, CORES)


def say(text):
    print(f"\n[cool_run {time.strftime('%H:%M:%S')}] {text}", flush=True)


def run(command):
    temps()  # fail before starting if a temperature cannot be read
    child = subprocess.Popen(command, preexec_fn=prepare_child)

    def send(sig):
        try:
            os.killpg(child.pid, sig)
        except ProcessLookupError:
            pass

    def stop():
        send(signal.SIGCONT)  # a paused program cannot react
        for sig, wait in ((signal.SIGINT, 15), (signal.SIGTERM, 10), (signal.SIGKILL, 10)):
            send(sig)
            try:
                return child.wait(wait)
            except subprocess.TimeoutExpired:
                pass

    def interrupted(*_):
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, interrupted)
    signal.signal(signal.SIGHUP, interrupted)  # the terminal tab was closed
    recent, paused_at, pauses, waited, top = deque(maxlen=WINDOW), None, 0, 0.0, 0.0
    try:
        while child.poll() is None:
            cpu, gpu = temps()
            recent.append(cpu)
            top = max(top, cpu)
            average = sum(recent) / len(recent)
            if paused_at is None:
                if (len(recent) == WINDOW and average >= CPU_PAUSE) or cpu >= CPU_PAUSE_NOW or gpu >= GPU_PAUSE:
                    send(signal.SIGSTOP)
                    paused_at, pauses = time.time(), pauses + 1
                    say(f"PAUSED: CPU {cpu:.0f} C (average {average:.0f}), GPU {gpu} C. Waiting to cool down.")
            elif len(recent) == WINDOW and average <= CPU_RESUME and gpu <= GPU_RESUME:
                waited += time.time() - paused_at
                say(f"RESUMED after {time.time() - paused_at:.0f} s: CPU {cpu:.0f} C, GPU {gpu} C.")
                paused_at = None
                recent.clear()
                send(signal.SIGCONT)
            elif time.time() - paused_at > MAX_WAIT:
                say(f"Still CPU {cpu:.0f} C, GPU {gpu} C after {MAX_WAIT} s. Stopping: check the fans.")
                stop()
                return 1
            time.sleep(1)
    except KeyboardInterrupt:
        say("Stopping the training.")
        stop()
        return 130
    except Exception as error:  # never leave it running without a temperature check
        say(f"Cannot read the temperature ({error}). Stopping the training.")
        stop()
        return 1
    say(f"Finished. Paused {pauses} times, {waited:.0f} s in total. Highest CPU {top:.0f} C.")
    return child.returncode


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if "train" in sys.argv and not fans_are_on():
        sys.exit("The fans are not on, so the training was not started. First run in another terminal: sudo sim/max_fans.sh")
    sys.exit(run(sys.argv[1:]))

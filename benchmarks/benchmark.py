"""Time and CPU instructions of a whole evacuation, for 100 people and for 10,000.

Run with `uv run benchmarks/benchmark.py` while nothing else is running.
If perf is refused: sudo sysctl kernel.perf_event_paranoid=2
"""

import os
import signal
import subprocess
from random import Random
from time import perf_counter, sleep

from crowdmovement.heatmap import Heatmap
from crowdmovement.presets import PRESETS
from crowdmovement.simulation import Simulation


def measure(layout_name: str, crowd_size: int, evacuations: int) -> None:
    """Fill the room and evacuate it several times, then print the averages."""
    start = perf_counter()
    rooms = [fill_room(layout_name, crowd_size, seed) for seed in range(evacuations)]
    filling_time = perf_counter() - start

    perf = start_perf()
    start = perf_counter()
    for room in rooms:
        evacuate(room)
    evacuation_time = perf_counter() - start
    instructions = stop_perf(perf)

    print(f"{crowd_size} people in {layout_name}")
    print(f"  filling: {filling_time / evacuations:.3f} s")
    print(f"  evacuation: {evacuation_time / evacuations:.3f} s")
    print(f"  evacuation: {instructions / evacuations / 1e9:.1f} billion instructions")


def fill_room(layout_name: str, crowd_size: int, seed: int) -> Simulation:
    return Simulation.start(PRESETS[layout_name], crowd_size, Random(seed))


def evacuate(room: Simulation) -> None:
    heatmap = Heatmap.empty(room.layout.width, room.layout.height)
    room.run(heatmap.record)


def start_perf() -> subprocess.Popen[str]:
    """Start perf, which counts the instructions of this program until it is stopped."""
    command = ["perf", "stat", "--pid", str(os.getpid()), "--event", "instructions:u"]
    command += ["--field-separator", ",", "--log-fd", "1"]
    perf = subprocess.Popen(command, stdout=subprocess.PIPE, text=True)
    sleep(1)  # perf needs a moment to start
    return perf


def stop_perf(perf: subprocess.Popen[str]) -> int:
    """Stop perf and read how many instructions it counted."""
    perf.send_signal(signal.SIGINT)
    output, _ = perf.communicate()
    counts = [line.split(",")[0] for line in output.splitlines()]
    return sum(int(count) for count in counts if count.isdigit())


if __name__ == "__main__":
    os.sched_setaffinity(0, {0})  # always the same core
    measure("central-obstacle", crowd_size=100, evacuations=100)
    measure("hall", crowd_size=10_000, evacuations=1)

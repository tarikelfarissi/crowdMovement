"""Time of one step by crowd size, with people placed at random and almost nobody touching.

The central-obstacle room is enlarged to keep the density of 100 people.
"""

from copy import deepcopy
from math import sqrt
from random import Random
from time import perf_counter

from crowdmovement.geometry import convex_polygon
from crowdmovement.heatmap import Heatmap
from crowdmovement.layout import Layout
from crowdmovement.simulation import Simulation

STEPS = {100: 50, 1_000: 5, 10_000: 1}
REPETITIONS = 50  # the best one is kept: whatever else the machine does only adds time


def room(width: float) -> Layout:
    height = width * 9 / 16
    door_width = height / 2
    walls = convex_polygon(
        [
            (0, 0),
            (0, height),
            (width / 2 - door_width / 2, height),
            (width / 2 + door_width / 2, height),
            (width, height),
            (width, 0),
        ]
    )
    obstacle = convex_polygon([(4, 1.4), (6, 1.4), (6, 2.8), (4, 2.8)])
    return Layout.of(walls, [obstacle])


for crowd_size, steps in STEPS.items():
    layout = room(10 * sqrt(crowd_size / 100))
    started = Simulation.start(layout, crowd_size, Random(42))
    best = float("inf")
    for _ in range(REPETITIONS):
        simulation = deepcopy(started)
        record = Heatmap.empty(layout.width, layout.height).record
        start = perf_counter()
        for _ in range(steps):
            simulation.step(record)
        best = min(best, (perf_counter() - start) / steps)
    print(f"{crowd_size} people: {best * 1000:.2f} ms per step")

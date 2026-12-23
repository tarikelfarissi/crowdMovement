"""Time of one step by crowd size, in the central-obstacle room enlarged to keep its density.

People stand on a grid: spawning 10,000 of them one by one would take three minutes.
"""

from math import sqrt
from random import Random
from time import perf_counter

from crowdmovement.geometry import convex_polygon
from crowdmovement.heatmap import Heatmap
from crowdmovement.layout import Layout
from crowdmovement.person import Person
from crowdmovement.simulation import Simulation

SPACING = 0.5  # m, the mean diameter: about half the neighbours touch
MARGIN = 0.3  # m, kept from the walls and the obstacle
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


def crowd(layout: Layout, crowd_size: int) -> list[Person]:
    """Rows of people from the door wall, clear of the obstacle."""
    columns = int((layout.width - 2 * MARGIN) / SPACING) + 1
    rows = int((layout.height - 2 * MARGIN) / SPACING) + 1
    spots = [
        complex(MARGIN + column * SPACING, layout.height - MARGIN - row * SPACING)
        for row in range(rows)
        for column in range(columns)
    ]
    free = [
        spot
        for spot in spots
        if not (4 - MARGIN < spot.real < 6 + MARGIN and 1.4 - MARGIN < spot.imag < 2.8 + MARGIN)
    ]
    rng = Random(42)
    return [
        Person(
            spot,
            rng.uniform(
                Person.RADIUS_MEAN - Person.RADIUS_SPREAD, Person.RADIUS_MEAN + Person.RADIUS_SPREAD
            ),
        )
        for spot in free[:crowd_size]
    ]


for crowd_size, steps in STEPS.items():
    layout = room(10 * sqrt(crowd_size / 100))
    best = float("inf")
    for _ in range(REPETITIONS):
        simulation = Simulation(layout, crowd(layout, crowd_size))
        record = Heatmap.empty(layout.width, layout.height).record
        start = perf_counter()
        for _ in range(steps):
            simulation.step(record)
        best = min(best, (perf_counter() - start) / steps)
    print(f"{crowd_size} people: {best * 1000:.2f} ms per step")

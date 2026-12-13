"""The crowd spawns one by one, pushing its way in; checked with independent geometry."""

from itertools import combinations
from random import Random

import pytest

from crowdmovement.geometry import Polygon, convex_polygon
from crowdmovement.layout import Layout
from crowdmovement.presets import PRESETS
from crowdmovement.simulation import Simulation

SEEDS = range(10)
CROWD_SIZE = 100
LAYOUT = PRESETS["central-obstacle"]
OCTAGON = Layout.of(
    convex_polygon([(2, 0), (0, 2), (0, 4), (2, 6), (4, 6), (6, 4), (6, 2), (4, 0)]),
    [],
)


def started(seed: int, layout: Layout = LAYOUT) -> Simulation:
    return Simulation.start(layout, CROWD_SIZE, Random(seed))


def square(side: float) -> Layout:
    return Layout.of(convex_polygon([(0, 0), (0, side), (side, side), (side, 0)]), [])


def inside(p: complex, polygon: Polygon) -> bool:
    # Even-odd rule with a horizontal ray towards +x
    px, py = p.real, p.imag
    crossings = 0
    for wall in polygon.walls:
        ax, ay = wall.start.real, wall.start.imag
        bx, by = wall.end.real, wall.end.imag
        if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
            crossings += 1
    return crossings % 2 == 1


@pytest.mark.parametrize("seed", SEEDS)
@pytest.mark.parametrize("layout", [LAYOUT, OCTAGON], ids=["central-obstacle", "octagon"])
def test_the_whole_crowd_stands_in_the_room(layout: Layout, seed: int) -> None:
    people = started(seed, layout).people
    assert len(people) == CROWD_SIZE
    assert [p.position for p in people if not inside(p.position, layout.room)] == []


@pytest.mark.parametrize("seed", SEEDS)
def test_nobody_stands_in_an_obstacle(seed: int) -> None:
    blocked = [
        p.position
        for p in started(seed).people
        for obstacle in LAYOUT.obstacles
        if inside(p.position, obstacle)
    ]
    assert blocked == []


def test_a_crowd_too_dense_to_drop_in_still_pushes_its_way_in() -> None:
    assert len(Simulation.start(square(3), 30, Random(0)).people) == 30


def test_a_crowd_larger_than_the_room_is_refused() -> None:
    with pytest.raises(ValueError, match="3 people"):
        Simulation.start(square(0.6), 3, Random(0))


def test_filling_leaves_nobody_pressed_into_another() -> None:
    people = started(0).people
    deepest = max(
        a.radius + b.radius - abs(a.position - b.position) for a, b in combinations(people, 2)
    )
    assert deepest < 0.01  # m


def test_filling_leaves_no_stress_and_no_heat() -> None:
    simulation = started(0)
    assert all(person.stress == 0 for person in simulation.people)
    assert sum(map(sum, simulation.heatmap.cells)) == 0

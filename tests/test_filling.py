"""The crowd spawns at random places, then spreads out; checked with independent geometry."""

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
        end = wall.start + wall.length * wall.direction
        ax, ay = wall.start.real, wall.start.imag
        bx, by = end.real, end.imag
        if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
            crossings += 1
    return crossings % 2 == 1


@pytest.mark.parametrize("seed", SEEDS)
@pytest.mark.parametrize("layout", [LAYOUT, OCTAGON], ids=["central-obstacle", "octagon"])
def test_the_whole_crowd_stands_in_the_room_and_out_of_its_obstacles(
    layout: Layout, seed: int
) -> None:
    people = started(seed, layout).people
    blocked = [
        p.position for p in people for obstacle in layout.obstacles if inside(p.position, obstacle)
    ]
    assert len(people) == CROWD_SIZE
    assert [p.position for p in people if not inside(p.position, layout.room)] == []
    assert blocked == []


@pytest.mark.parametrize("seed", SEEDS)
def test_nobody_in_a_packed_room_is_pushed_through_a_wall(seed: int) -> None:
    layout = square(3)
    people = Simulation.start(layout, 63, Random(seed)).people  # 7 per m²
    assert len(people) == 63
    assert [p.position for p in people if not inside(p.position, layout.room)] == []


def test_filling_leaves_nobody_pressed_into_another() -> None:
    people = started(0).people
    deepest = max(
        a.radius + b.radius - abs(a.position - b.position) for a, b in combinations(people, 2)
    )
    assert deepest < 0.01  # m


def test_filling_leaves_no_stress() -> None:
    assert all(person.stress == 0 for person in started(0).people)

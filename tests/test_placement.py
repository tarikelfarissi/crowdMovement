"""Invariants of the initial placement, checked independently of the simulation's own geometry."""

import random
from math import hypot

import pytest

from crowdmovement.geometry import TOLERANCE, Polygon, Vec, convex_polygon
from crowdmovement.layout import Layout
from crowdmovement.person import Person
from crowdmovement.placement import place_people
from crowdmovement.presets import PRESETS

SEEDS = range(10)
LAYOUT = PRESETS["central-obstacle"]
OCTAGON = Layout.of(
    convex_polygon(
        [(200, 0), (0, 200), (0, 400), (200, 600), (400, 600), (600, 400), (600, 200), (400, 0)]
    ),
    [],
)


def placed(seed: int, layout: Layout = LAYOUT) -> list[Person]:
    random.seed(seed)
    return place_people(layout, 100)


def segment_distance(p: Vec, a: Vec, b: Vec) -> float:
    (px, py), (ax, ay), (bx, by) = p, a, b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return hypot(px - (ax + t * dx), py - (ay + t * dy))


def segments(polygon: Polygon) -> list[tuple[Vec, Vec]]:
    return [(wall.start, wall.end) for wall in polygon.walls]


def inside(p: Vec, polygon: Polygon) -> bool:
    # Even-odd rule with a horizontal ray towards +x
    px, py = p
    crossings = 0
    for (ax, ay), (bx, by) in segments(polygon):
        if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
            crossings += 1
    return crossings % 2 == 1


@pytest.mark.parametrize("seed", SEEDS)
def test_people_do_not_overlap(seed: int) -> None:
    people = placed(seed)
    overlaps = [
        (i, j)
        for i, a in enumerate(people)
        for j, b in enumerate(people[i + 1 :], start=i + 1)
        if a.radius + b.radius - hypot(a.position[0] - b.position[0], a.position[1] - b.position[1])
        > TOLERANCE
    ]
    assert overlaps == []


@pytest.mark.parametrize("seed", SEEDS)
@pytest.mark.parametrize("layout", [LAYOUT, OCTAGON], ids=["central-obstacle", "octagon"])
def test_people_are_inside_the_room(layout: Layout, seed: int) -> None:
    room = layout.room
    outside = [
        p.position
        for p in placed(seed, layout)
        if not inside(p.position, room)
        or any(segment_distance(p.position, a, b) < p.radius for a, b in segments(room))
    ]
    assert outside == []


@pytest.mark.parametrize("seed", SEEDS)
def test_people_are_clear_of_obstacles(seed: int) -> None:
    blocked = [
        p.position
        for p in placed(seed)
        for polygon in LAYOUT.obstacles
        if inside(p.position, polygon)
        or any(segment_distance(p.position, a, b) <= p.radius for a, b in segments(polygon))
    ]
    assert blocked == []


def test_places_the_whole_crowd_when_it_fits() -> None:
    hall = Layout.of(convex_polygon([(0, 0), (0, 500), (500, 500), (500, 0)]), [])
    assert len(place_people(hall, 5)) == 5


def test_gives_up_when_the_crowd_does_not_fit() -> None:
    booth = Layout.of(convex_polygon([(0, 0), (0, 60), (60, 60), (60, 0)]), [])
    assert len(place_people(booth, 3)) == 1

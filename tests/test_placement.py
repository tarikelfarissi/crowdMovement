"""Invariants of the initial placement, checked independently of the simulation's own geometry."""

import random
from math import hypot
from types import ModuleType

import pytest

from crowdmovement import layout
from crowdmovement.geometry import TOLERANCE, Polygon, Vec
from crowdmovement.person import Person

SEEDS = range(10)


@pytest.fixture
def simulation() -> ModuleType:
    import crowdmovement.simulation as sim

    return sim


def placed(sim: ModuleType, seed: int) -> list[Person]:
    random.seed(seed)
    return sim.place_people()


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
def test_people_do_not_overlap(simulation: ModuleType, seed: int) -> None:
    people = placed(simulation, seed)
    overlaps = [
        (i, j)
        for i, a in enumerate(people)
        for j, b in enumerate(people[i + 1 :], start=i + 1)
        if a.radius + b.radius - hypot(a.position[0] - b.position[0], a.position[1] - b.position[1])
        > TOLERANCE
    ]
    assert overlaps == []


@pytest.mark.parametrize("seed", SEEDS)
def test_people_are_inside_the_room(simulation: ModuleType, seed: int) -> None:
    sim = simulation
    outside = [
        (x, y, p.radius)
        for p in placed(sim, seed)
        for x, y in [p.position]
        if not (
            p.radius <= x <= layout.room_width - p.radius
            and p.radius <= y <= layout.room_height - p.radius
        )
    ]
    assert outside == []


@pytest.mark.parametrize("seed", SEEDS)
def test_people_are_clear_of_obstacles(simulation: ModuleType, seed: int) -> None:
    blocked = [
        p.position
        for p in placed(simulation, seed)
        for polygon in layout.obstacles
        if inside(p.position, polygon)
        or any(segment_distance(p.position, a, b) <= p.radius for a, b in segments(polygon))
    ]
    assert blocked == []


def test_a_body_is_clear_when_farther_than_its_radius_from_a_corner(simulation: ModuleType) -> None:
    corner_x, corner_y = layout.obstacles[0].walls[0].start
    radius = Person((0, 0)).radius
    person = Person((corner_x - 0.5 * radius, corner_y - 1.2 * radius), radius)
    assert simulation.is_clear(person, [])


def test_a_body_is_blocked_when_touching_a_corner(simulation: ModuleType) -> None:
    corner_x, corner_y = layout.obstacles[0].walls[0].start
    radius = Person((0, 0)).radius
    person = Person((corner_x - 0.6 * radius, corner_y - 0.6 * radius), radius)
    assert not simulation.is_clear(person, [])


def test_a_body_is_blocked_inside_an_obstacle(simulation: ModuleType) -> None:
    (ax, ay), (bx, by) = layout.obstacles[0].walls[0].start, layout.obstacles[0].walls[1].end
    assert not simulation.is_clear(Person(((ax + bx) / 2, (ay + by) / 2)), [])

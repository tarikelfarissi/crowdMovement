"""People head for the closest door and leave as they cross it."""

import pytest

from crowdmovement.exits import exit_direction, has_left
from crowdmovement.geometry import convex_polygon
from crowdmovement.layout import Layout
from crowdmovement.person import Person
from crowdmovement.presets import PRESETS

LAYOUT = PRESETS["central-obstacle"]
DOWN = 1j
ROOM = convex_polygon([(0, 0), (0, 10), (10, 10), (10, 0)])
SHAFT = convex_polygon([(3.5, 3.5), (6.5, 3.5), (6.5, 6.5), (5.5, 6.5), (4.5, 6.5), (3.5, 6.5)])
WITH_SHAFT = Layout.of(ROOM, [SHAFT])


def test_heads_straight_when_facing_the_door() -> None:
    assert exit_direction(Person(complex(LAYOUT.width / 2, 1)), LAYOUT) == pytest.approx(DOWN)


def test_heads_for_the_door_end_a_body_fits_through() -> None:
    person = Person(2 + 1j)
    post = LAYOUT.doors[0].start
    to_target = post + person.radius - person.position
    assert exit_direction(person, LAYOUT) == pytest.approx(to_target / abs(to_target))


def test_the_closest_door_wins() -> None:
    two_doors = PRESETS["two-doors"]
    person = Person(complex(1, two_doors.height / 2))
    assert exit_direction(person, two_doors) == pytest.approx(-1 + 0j)


def test_stays_put_without_a_door() -> None:
    assert exit_direction(Person(0.5 + 0.5j), Layout.of(ROOM, [])) == 0j


def test_heads_for_a_door_on_an_obstacle_from_behind() -> None:
    assert exit_direction(Person(5 + 2j), WITH_SHAFT) == pytest.approx(DOWN)


def test_left_once_past_the_door() -> None:
    assert has_left(Person(complex(LAYOUT.width / 2, LAYOUT.height + 0.01)), LAYOUT)


def test_not_left_before() -> None:
    assert not has_left(Person(complex(LAYOUT.width / 2, LAYOUT.height - 0.01)), LAYOUT)


def test_left_once_through_a_door_on_an_obstacle() -> None:
    assert has_left(Person(5 + 6.49j), WITH_SHAFT)


def test_not_left_behind_a_door_on_an_obstacle() -> None:
    assert not has_left(Person(5 + 2j), WITH_SHAFT)


def test_not_left_inside_an_obstacle_without_a_door() -> None:
    pillar = convex_polygon([(3.5, 3.5), (6.5, 3.5), (6.5, 6.5), (3.5, 6.5)])
    assert not has_left(Person(5 + 5j), Layout.of(ROOM, [pillar]))

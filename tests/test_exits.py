"""People head for the closest door and leave once far enough past it."""

import pytest

from crowdmovement import parameters as params
from crowdmovement.exits import exit_direction, has_left
from crowdmovement.geometry import convex_polygon, norm, scale, sub
from crowdmovement.layout import Layout
from crowdmovement.person import Person
from crowdmovement.presets import PRESETS

LAYOUT = PRESETS["central-obstacle"]
DOWN = (0, 1)
ROOM = convex_polygon([(0, 0), (0, 1000), (1000, 1000), (1000, 0)])


def test_heads_straight_when_facing_the_door() -> None:
    assert exit_direction(Person((LAYOUT.width / 2, 100)), LAYOUT) == pytest.approx(DOWN)


def test_heads_for_the_door_end_a_body_fits_through() -> None:
    person = Person((200, 100))
    post_x, post_y = LAYOUT.doors[0].start
    to_target = sub((post_x + person.radius, post_y), person.position)
    assert exit_direction(person, LAYOUT) == pytest.approx(scale(1 / norm(to_target), to_target))


def test_walks_straight_out_once_through() -> None:
    person = Person((LAYOUT.width / 2, LAYOUT.height + 8))
    assert exit_direction(person, LAYOUT) == pytest.approx(DOWN)


def test_the_closest_door_wins() -> None:
    two_doors = PRESETS["two-doors"]
    person = Person((100, two_doors.height / 2))
    assert exit_direction(person, two_doors) == pytest.approx((-1, 0))


def test_stays_put_without_a_door() -> None:
    assert exit_direction(Person((50, 50)), Layout.of(ROOM, [])) == (0, 0)


def test_left_once_far_enough_past_the_door() -> None:
    person = Person((LAYOUT.width / 2, LAYOUT.height + params.distance_outside + 1))
    assert has_left(person, LAYOUT)


def test_not_left_before() -> None:
    person = Person((LAYOUT.width / 2, LAYOUT.height + params.distance_outside - 1))
    assert not has_left(person, LAYOUT)

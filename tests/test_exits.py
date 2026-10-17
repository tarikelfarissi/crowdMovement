"""People head for the closest door and leave once far enough past it."""

import pytest

from crowdmovement import parameters as params
from crowdmovement.exits import exit_direction, has_left
from crowdmovement.geometry import Edge, norm, scale, sub
from crowdmovement.person import Person
from crowdmovement.presets import PRESETS

LAYOUT = PRESETS["central-obstacle"]
DOWN = (0, 1)


def test_heads_straight_when_facing_the_door() -> None:
    assert exit_direction(Person((LAYOUT.width / 2, 100)), LAYOUT.doors) == pytest.approx(DOWN)


def test_heads_for_the_door_end_a_body_fits_through() -> None:
    person = Person((200, 100))
    post_x, post_y = LAYOUT.doors[0].start
    to_target = sub((post_x + person.radius, post_y), person.position)
    assert exit_direction(person, LAYOUT.doors) == pytest.approx(
        scale(1 / norm(to_target), to_target)
    )


def test_walks_straight_out_once_through() -> None:
    person = Person((LAYOUT.width / 2, LAYOUT.height + 8))
    assert exit_direction(person, LAYOUT.doors) == pytest.approx(DOWN)


def test_the_closest_door_wins() -> None:
    near = Edge.between((100, 0), (0, 0))
    far = Edge.between((1100, 0), (1000, 0))
    assert exit_direction(Person((50, 50)), [far, near]) == pytest.approx((0, -1))


def test_stays_put_without_a_door() -> None:
    assert exit_direction(Person((50, 50)), []) == (0, 0)


def test_left_once_far_enough_past_the_door() -> None:
    person = Person((LAYOUT.width / 2, LAYOUT.height + params.distance_outside + 1))
    assert has_left(person, LAYOUT.doors)


def test_not_left_before() -> None:
    person = Person((LAYOUT.width / 2, LAYOUT.height + params.distance_outside - 1))
    assert not has_left(person, LAYOUT.doors)

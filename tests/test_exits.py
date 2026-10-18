"""People head for the closest door and leave as they cross it."""

import pytest

from crowdmovement.exits import exit_direction, has_left
from crowdmovement.geometry import convex_polygon, norm, scale, sub
from crowdmovement.layout import Layout
from crowdmovement.person import Person
from crowdmovement.presets import PRESETS

LAYOUT = PRESETS["central-obstacle"]
DOWN = (0, 1)
ROOM = convex_polygon([(0, 0), (0, 1000), (1000, 1000), (1000, 0)])
SHAFT = convex_polygon([(350, 350), (650, 350), (650, 650), (550, 650), (450, 650), (350, 650)])
WITH_SHAFT = Layout.of(ROOM, [SHAFT])


def test_heads_straight_when_facing_the_door() -> None:
    assert exit_direction(Person((LAYOUT.width / 2, 100)), LAYOUT) == pytest.approx(DOWN)


def test_heads_for_the_door_end_a_body_fits_through() -> None:
    person = Person((200, 100))
    post_x, post_y = LAYOUT.doors[0].start
    to_target = sub((post_x + person.radius, post_y), person.position)
    assert exit_direction(person, LAYOUT) == pytest.approx(scale(1 / norm(to_target), to_target))


def test_the_closest_door_wins() -> None:
    two_doors = PRESETS["two-doors"]
    person = Person((100, two_doors.height / 2))
    assert exit_direction(person, two_doors) == pytest.approx((-1, 0))


def test_stays_put_without_a_door() -> None:
    assert exit_direction(Person((50, 50)), Layout.of(ROOM, [])) == (0, 0)


def test_heads_for_a_door_on_an_obstacle_from_behind() -> None:
    assert exit_direction(Person((500, 200)), WITH_SHAFT) == pytest.approx(DOWN)


def test_left_once_past_the_door() -> None:
    assert has_left(Person((LAYOUT.width / 2, LAYOUT.height + 1)), LAYOUT)


def test_not_left_before() -> None:
    assert not has_left(Person((LAYOUT.width / 2, LAYOUT.height - 1)), LAYOUT)


def test_left_once_through_a_door_on_an_obstacle() -> None:
    assert has_left(Person((500, 649)), WITH_SHAFT)


def test_not_left_behind_a_door_on_an_obstacle() -> None:
    assert not has_left(Person((500, 200)), WITH_SHAFT)


def test_not_left_inside_an_obstacle_without_a_door() -> None:
    pillar = convex_polygon([(350, 350), (650, 350), (650, 650), (350, 650)])
    assert not has_left(Person((500, 500)), Layout.of(ROOM, [pillar]))

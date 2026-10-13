"""People rush to the closest door at a desired speed, with a bounded acceleration."""

import pytest

from crowdmovement import layout
from crowdmovement import parameters as params
from crowdmovement.contact import Contact
from crowdmovement.geometry import TOLERANCE, Edge, Vec, norm, scale, sub
from crowdmovement.person import Person
from crowdmovement.simulation import has_left
from crowdmovement.walk import along_wall, walk_to_exit
from crowdmovement.walls import Push

STEP = params.max_acceleration * params.dt  # speed gained in one step from rest


def test_acceleration_is_capped() -> None:
    person = Person((500, 100), velocity=(0, -100))
    walk_to_exit(person, [])
    assert abs(person.velocity[1] - (-100.0 + STEP)) < TOLERANCE


def test_fast_person_slows_down_to_desired_speed() -> None:
    person = Person((500, 100), velocity=(0, 400))
    for _ in range(500):
        walk_to_exit(person, [])
    assert abs(norm(person.velocity) - params.desired_speed) < 0.01 * params.desired_speed


def test_heads_straight_when_facing_the_door() -> None:
    person = Person((layout.room_width / 2, 100))
    walk_to_exit(person, [])
    assert person.velocity == pytest.approx((0, STEP))


def test_heads_for_the_door_end_a_body_fits_through() -> None:
    person = Person((200, 100))
    post_x, post_y = layout.room.doors[0].start
    to_target = sub((post_x + person.radius, post_y), person.position)
    walk_to_exit(person, [])
    assert person.velocity == pytest.approx(scale(STEP / norm(to_target), to_target))


def test_walks_straight_out_once_through() -> None:
    person = Person((layout.room_width / 2, layout.room_height + 8))
    walk_to_exit(person, [])
    assert person.velocity == pytest.approx((0, STEP))


def test_the_closest_door_wins(monkeypatch: pytest.MonkeyPatch) -> None:
    near = Edge.between((100, 0), (0, 0))
    far = Edge.between((1100, 0), (1000, 0))
    monkeypatch.setattr(layout, "doors", [far, near])
    person = Person((50, 50))
    walk_to_exit(person, [])
    assert person.velocity == pytest.approx((0, -STEP))


def push(direction: Vec, wall: Edge) -> Push:
    """Only the direction and the wall steer the walk."""
    return Push(direction, wall, Contact((0.0, 0.0), wall.start))


WALL = Edge.between((0, 0), (10, 0))  # pushes toward negative y
FROM_WALL = push((0, -1), WALL)


def test_along_wall_takes_the_side_the_wish_leans_to() -> None:
    assert along_wall((5, -1), (0.6, 0.8), FROM_WALL) == (1, 0)
    assert along_wall((5, -1), (-0.6, 0.8), FROM_WALL) == (-1, 0)


def test_along_wall_heads_for_the_nearer_end_when_the_wish_is_straight_in() -> None:
    assert along_wall((2, -1), (0, 1), FROM_WALL) == (-1, 0)
    assert along_wall((8, -1), (0, 1), FROM_WALL) == (1, 0)


def test_along_wall_heads_for_the_wall_start_when_both_ends_are_as_far() -> None:
    assert along_wall((5, -1), (0, 1), FROM_WALL) == (-1, 0)


def test_blocked_above_the_obstacle_goes_around_the_nearer_corner() -> None:
    top = layout.obstacles[0].walls[0]
    person = Person((450, 130))
    walk_to_exit(person, [push((0, -1), top)])
    assert person.velocity == pytest.approx((-STEP, 0))
    person = Person((550, 130))
    walk_to_exit(person, [push((0, -1), top)])
    assert person.velocity == pytest.approx((STEP, 0))


def test_keeps_heading_when_pushed_from_behind() -> None:
    person = Person((layout.room_width / 2, 100))
    walk_to_exit(person, [push((0, 1), layout.room.walls[0])])
    assert person.velocity == pytest.approx((0, STEP))


def test_walks_straight_out_whatever_the_pushes() -> None:
    person = Person((layout.room_width / 2, layout.room_height + 8))
    walk_to_exit(person, [push((0, -1), layout.room.walls[0])])
    assert person.velocity == pytest.approx((0, STEP))


def test_left_once_far_enough_past_the_door() -> None:
    person = Person((layout.room_width / 2, layout.room_height + params.distance_outside + 1))
    assert has_left(person)


def test_not_left_before() -> None:
    person = Person((layout.room_width / 2, layout.room_height + params.distance_outside - 1))
    assert not has_left(person)

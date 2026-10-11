"""People rush to the closest door at a desired speed, with a bounded acceleration."""

import pytest

from crowdmovement import layout
from crowdmovement import parameters as params
from crowdmovement.geometry import TOLERANCE, Edge, norm, scale, sub
from crowdmovement.person import Person
from crowdmovement.simulation import has_left, walk_to_exits

STEP = params.max_acceleration * params.dt  # speed gained in one step from rest


def test_acceleration_is_capped() -> None:
    person = Person((500, 100), velocity=(0, -100))
    walk_to_exits([person])
    assert abs(person.velocity[1] - (-100.0 + STEP)) < TOLERANCE


def test_fast_person_slows_down_to_desired_speed() -> None:
    person = Person((500, 100), velocity=(0, 400))
    for _ in range(500):
        walk_to_exits([person])
    assert abs(person.speed() - params.desired_speed) < 0.01 * params.desired_speed


def test_heads_straight_when_facing_the_door() -> None:
    person = Person((layout.room_width / 2, 100))
    walk_to_exits([person])
    assert person.velocity == pytest.approx((0, STEP))


def test_heads_for_the_door_end_a_body_fits_through() -> None:
    person = Person((200, 100))
    post_x, post_y = layout.room.doors[0].start
    to_target = sub((post_x + person.radius, post_y), person.position)
    walk_to_exits([person])
    assert person.velocity == pytest.approx(scale(STEP / norm(to_target), to_target))


def test_walks_straight_out_once_through() -> None:
    person = Person((layout.room_width / 2, layout.room_height + 8))
    walk_to_exits([person])
    assert person.velocity == pytest.approx((0, STEP))


def test_the_closest_door_wins(monkeypatch: pytest.MonkeyPatch) -> None:
    near = Edge.between((100, 0), (0, 0))
    far = Edge.between((1100, 0), (1000, 0))
    monkeypatch.setattr(layout, "doors", [far, near])
    person = Person((50, 50))
    walk_to_exits([person])
    assert person.velocity == pytest.approx((0, -STEP))


def test_left_once_far_enough_past_the_door() -> None:
    person = Person((layout.room_width / 2, layout.room_height + params.distance_outside + 1))
    assert has_left(person)


def test_not_left_before() -> None:
    person = Person((layout.room_width / 2, layout.room_height + params.distance_outside - 1))
    assert not has_left(person)

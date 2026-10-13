"""A body overlapping a wall is pushed off it, from the closest point, by a spring-damper."""

import pytest

from crowdmovement import layout
from crowdmovement import parameters as params
from crowdmovement.geometry import norm
from crowdmovement.person import Person
from crowdmovement.walls import push_off_walls

OVERLAP = 5  # cm
SPRING_KICK = params.dt * params.wall_stiffness * OVERLAP  # speed gained in one step from rest


def test_pushed_along_the_normal_of_a_wall() -> None:
    person = Person((person_radius() - OVERLAP, 300))
    push_off_walls(person, layout.room)
    assert person.velocity == pytest.approx((SPRING_KICK, 0))


def test_pushed_away_from_a_corner() -> None:
    corner_x, corner_y = layout.obstacles[0].walls[0].start
    away = person_radius() - OVERLAP
    person = Person((corner_x - 0.6 * away, corner_y - 0.8 * away))
    push_off_walls(person, layout.obstacles[0])
    assert person.velocity == pytest.approx((-0.6 * SPRING_KICK, -0.8 * SPRING_KICK))


def test_damper_resists_the_approach() -> None:
    person = Person((person_radius() - OVERLAP, 300), velocity=(-10, 0))
    push_off_walls(person, layout.room)
    damper_kick = params.dt * params.wall_damping * 10
    assert person.velocity == pytest.approx((-10 + SPRING_KICK + damper_kick, 0))


def test_never_pulls_a_body_moving_away() -> None:
    person = Person((person_radius() - 1, 300), velocity=(100, 0))
    push_off_walls(person, layout.room)
    assert person.velocity == (100, 0)
    assert person.stress == 0


def test_returns_the_pushes_with_their_wall() -> None:
    person = Person((person_radius() - OVERLAP, 300))
    (push,) = push_off_walls(person, layout.room)
    assert push.direction == pytest.approx((1, 0))
    assert push.wall == layout.room.walls[0]


def test_returns_the_force_where_the_body_touches_the_wall() -> None:
    person = Person((person_radius() - OVERLAP, 300))
    (push,) = push_off_walls(person, layout.room)
    assert norm(push.contact.force) == pytest.approx(person.mass * params.wall_stiffness * OVERLAP)
    assert push.contact.point == pytest.approx((0, 300))


def test_untouched_when_clear() -> None:
    person = Person((300, 300), velocity=(3, 4))
    assert push_off_walls(person, layout.room) == []
    assert push_off_walls(person, layout.obstacles[0]) == []
    assert person.velocity == (3, 4)


def test_stress_grows_with_the_contact_force() -> None:
    person = Person((person_radius() - OVERLAP, 300))
    push_off_walls(person, layout.room)
    force = person.mass * params.wall_stiffness * OVERLAP
    assert person.stress == pytest.approx(params.stress_per_force * force * params.dt)


def test_no_stress_when_clear() -> None:
    person = Person((300, 300))
    push_off_walls(person, layout.room)
    assert person.stress == 0


def person_radius() -> float:
    return Person((0, 0)).radius

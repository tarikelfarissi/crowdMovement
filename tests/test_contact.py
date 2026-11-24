"""Contacts push people apart and off walls; a wall turns the wish along it toward the door."""

import pytest

from crowdmovement.contact import (
    WALL_DAMPING,
    WALL_STIFFNESS,
    along_wall,
    force_between,
    overlaps,
    push_off_walls,
    push_people,
)
from crowdmovement.geometry import TOLERANCE, Edge, Vec, add, convex_polygon, norm, scale, sub
from crowdmovement.person import Person
from crowdmovement.presets import PRESETS
from crowdmovement.simulation import Simulation

LAYOUT = PRESETS["central-obstacle"]


def ignore(point: Vec, force: Vec, dt: float) -> None:
    pass


def momentum(people: list[Person]) -> Vec:
    total: Vec = (0.0, 0.0)
    for person in people:
        total = add(total, scale(person.mass, person.velocity))
    return total


def move(people: list[Person]) -> None:
    for person in people:
        person.move(Simulation.DT)


def test_no_force_without_overlap() -> None:
    people = [Person((1, 0)), Person((1 + 2 * Person.RADIUS_MEAN + 0.01, 0))]
    recorded: list[tuple[Vec, Vec]] = []
    push_people(people, Simulation.DT, lambda point, force, _: recorded.append((point, force)))
    move(people)
    assert recorded == []
    assert all(person.velocity == (0, 0) for person in people)


def test_conserves_momentum_with_unequal_masses() -> None:
    people = [
        Person((1, 0), 0.2, velocity=(0.8, 0)),
        Person((1.45, 0), 0.3, velocity=(-0.3, 0)),
    ]
    before = momentum(people)
    push_people(people, Simulation.DT, ignore)
    move(people)
    assert all(abs(d) < TOLERANCE for d in sub(momentum(people), before))


def test_same_squeeze_same_push_whatever_the_masses() -> None:
    light = (Person((1, 0), 0.2), Person((1.35, 0), 0.2))
    heavy = (Person((1, 0), 0.3), Person((1.55, 0), 0.3))
    assert force_between(*light) == pytest.approx(force_between(*heavy))


def test_each_person_of_a_pair_is_pressed_where_they_stand_in_opposite_ways() -> None:
    recorded: list[tuple[Vec, Vec]] = []
    push_people(
        [Person((2, 0)), Person((2.4, 0))],
        Simulation.DT,
        lambda point, force, _: recorded.append((point, force)),
    )
    (first_point, first_force), (second_point, second_force) = recorded
    assert (first_point, second_point) == ((2, 0), (2.4, 0))
    assert first_force == scale(-1, second_force)


def test_people_moving_apart_are_not_pulled_back_together() -> None:
    people = [
        Person((2, 0), velocity=(-1, 0)),
        Person((2.48, 0), velocity=(1, 0)),
    ]
    push_people(people, Simulation.DT, ignore)
    move(people)
    assert [person.velocity for person in people] == [(-1, 0), (1, 0)]


def test_a_contact_stresses_both_people() -> None:
    people = [Person((2, 0)), Person((2.4, 0))]
    push_people(people, Simulation.DT, ignore)
    assert all(person.stress > 0 for person in people)


OVERLAP = 0.05  # m
SPRING = WALL_STIFFNESS * OVERLAP  # push of the squeeze
SPRING_KICK = SPRING * Simulation.DT / Person.MASS_MEAN  # speed it gives a mean person in one step


def test_pushed_along_the_normal_of_a_wall() -> None:
    person = Person((person_radius() - OVERLAP, 3))
    push_off_walls(person, [LAYOUT.room], Simulation.DT, ignore)
    person.move(Simulation.DT)
    assert person.velocity == pytest.approx((SPRING_KICK, 0))


def test_pushed_away_from_a_corner() -> None:
    corner_x, corner_y = LAYOUT.obstacles[0].walls[0].start
    away = person_radius() - OVERLAP
    person = Person((corner_x - 0.6 * away, corner_y - 0.8 * away))
    push_off_walls(person, [LAYOUT.obstacles[0]], Simulation.DT, ignore)
    person.move(Simulation.DT)
    assert person.velocity == pytest.approx((-0.6 * SPRING_KICK, -0.8 * SPRING_KICK))


def test_pushed_once_near_an_obstacle_corner() -> None:
    corner_x, corner_y = LAYOUT.obstacles[0].walls[0].start
    person = Person((corner_x + 0.01, corner_y - (person_radius() - OVERLAP)))
    push_off_walls(person, [LAYOUT.obstacles[0]], Simulation.DT, ignore)
    person.move(Simulation.DT)
    assert person.velocity == pytest.approx((0, -SPRING_KICK))


def test_damper_resists_the_approach() -> None:
    person = Person((person_radius() - OVERLAP, 3), velocity=(-0.1, 0))
    push_off_walls(person, [LAYOUT.room], Simulation.DT, ignore)
    person.move(Simulation.DT)
    damper_kick = WALL_DAMPING * 0.1 * Simulation.DT / Person.MASS_MEAN
    assert person.velocity == pytest.approx((-0.1 + SPRING_KICK + damper_kick, 0))


def test_a_body_moving_away_is_not_pulled_back_to_the_wall() -> None:
    person = Person((person_radius() - 0.01, 3), velocity=(1, 0))
    push_off_walls(person, [LAYOUT.room], Simulation.DT, ignore)
    person.move(Simulation.DT)
    assert person.velocity == (1, 0)


def test_records_the_force_on_the_body_where_it_stands_over_the_step() -> None:
    person = Person((person_radius() - OVERLAP, 3))
    recorded: list[tuple[Vec, Vec, float]] = []
    push_off_walls(
        person,
        [LAYOUT.room],
        Simulation.DT,
        lambda point, force, step: recorded.append((point, force, step)),
    )
    ((point, force, step),) = recorded
    assert norm(force) == pytest.approx(SPRING)
    assert point == person.position
    assert step == Simulation.DT


def test_untouched_when_clear() -> None:
    person = Person((3, 3), velocity=(3, 4))
    assert push_off_walls(person, LAYOUT.polygons, Simulation.DT, ignore) is None
    person.move(Simulation.DT)
    assert person.velocity == (3, 4)


def test_a_wall_contact_stresses() -> None:
    person = Person((person_radius() - OVERLAP, 3))
    push_off_walls(person, [LAYOUT.room], Simulation.DT, ignore)
    assert person.stress > 0


def test_no_stress_when_clear() -> None:
    person = Person((3, 3))
    push_off_walls(person, [LAYOUT.room], Simulation.DT, ignore)
    assert person.stress == 0


def test_pushes_from_a_wall_and_a_person_add_up_in_any_order() -> None:
    assert velocity_between_wall_and_person(walls_first=True) == pytest.approx(
        velocity_between_wall_and_person(walls_first=False)
    )


def velocity_between_wall_and_person(walls_first: bool) -> Vec:
    person = Person((person_radius() - OVERLAP, 3), velocity=(-0.1, 0))
    people = [person, Person((person.position[0] + 0.4, 3))]
    if walls_first:
        push_off_walls(person, [LAYOUT.room], Simulation.DT, ignore)
    push_people(people, Simulation.DT, ignore)
    if not walls_first:
        push_off_walls(person, [LAYOUT.room], Simulation.DT, ignore)
    person.move(Simulation.DT)
    return person.velocity


def test_returns_the_wall_it_pushes_off() -> None:
    person = Person((person_radius() - OVERLAP, 3))
    wall = push_off_walls(person, LAYOUT.polygons, Simulation.DT, ignore)
    assert wall is not None
    assert (wall.start, wall.end) == ((0, 0), (0, LAYOUT.height))


TRIANGLE = convex_polygon([(6, 2.3), (7.5, 4.7), (6.6, 4.7), (5.4, 4.7), (4.5, 4.7)])


def test_at_a_sharp_corner_the_body_leans_on_the_side_it_faces() -> None:
    wall = push_off_walls(Person((4.3, 4.65)), [TRIANGLE], Simulation.DT, ignore)
    assert wall is not None
    assert (wall.start, wall.end) == ((4.5, 4.7), (6, 2.3))


def test_a_body_a_metre_off_a_sharp_corner_is_clear_of_the_obstacle() -> None:
    assert not overlaps(Person((3.5, 4.2)), TRIANGLE)


WALL = Edge.between((0, 0), (10, 0))


def test_along_wall_heads_for_the_end_nearer_the_target() -> None:
    assert along_wall((0, 1), WALL, (8, 5)) == (1, 0)
    assert along_wall((0, 1), WALL, (2, 5)) == (-1, 0)


def test_along_wall_ignores_where_the_wish_leans() -> None:
    assert along_wall((0.6, 0.8), WALL, (2, 5)) == pytest.approx((-1, 0))


def test_along_wall_keeps_the_strength_of_the_wish() -> None:
    assert along_wall((0, 0.5), WALL, (8, 5)) == (0.5, 0)


def person_radius() -> float:
    return Person((0, 0)).radius

"""Contacts push people apart and off walls; a wall turns the wish along it toward the door."""

from itertools import combinations
from random import Random

import pytest

from crowdmovement.contact import (
    WALL_DAMPING,
    WALL_STIFFNESS,
    PeopleGrid,
    along_wall,
    force_between,
    ignore,
    overlaps,
    push_off_walls,
    push_people,
)
from crowdmovement.geometry import TOLERANCE, Edge, convex_polygon
from crowdmovement.layout import Layout
from crowdmovement.person import Person
from crowdmovement.presets import PRESETS
from crowdmovement.simulation import Simulation

LAYOUT = PRESETS["central-obstacle"]


def momentum(people: list[Person]) -> complex:
    total: complex = 0j
    for person in people:
        total += person.mass * person.velocity
    return total


def move(people: list[Person]) -> None:
    for person in people:
        person.move(Simulation.DT)


def test_no_force_without_overlap() -> None:
    people = [Person(1 + 0j), Person(complex(1 + 2 * Person.RADIUS_MEAN + 0.01, 0))]
    recorded: list[tuple[complex, complex]] = []
    push_people(people, Simulation.DT, lambda point, force, _: recorded.append((point, force)))
    move(people)
    assert recorded == []
    assert all(person.velocity == 0j for person in people)


def test_conserves_momentum_with_unequal_masses() -> None:
    people = [
        Person(1 + 0j, 0.2, velocity=0.8 + 0j),
        Person(1.45 + 0j, 0.3, velocity=-0.3 + 0j),
    ]
    before = momentum(people)
    push_people(people, Simulation.DT, ignore)
    move(people)
    assert abs(momentum(people) - before) < TOLERANCE


def test_same_squeeze_same_push_whatever_the_masses() -> None:
    light = (Person(1 + 0j, 0.2), Person(1.35 + 0j, 0.2))
    heavy = (Person(1 + 0j, 0.3), Person(1.55 + 0j, 0.3))
    assert force_between(*light) == pytest.approx(force_between(*heavy))


def test_each_person_of_a_pair_is_pressed_where_they_stand_in_opposite_ways() -> None:
    recorded: list[tuple[complex, complex]] = []
    push_people(
        [Person(2 + 0j), Person(2.4 + 0j)],
        Simulation.DT,
        lambda point, force, _: recorded.append((point, force)),
    )
    (first_point, first_force), (second_point, second_force) = recorded
    assert (first_point, second_point) == (2 + 0j, 2.4 + 0j)
    assert first_force == -second_force


def test_people_moving_apart_are_not_pulled_back_together() -> None:
    people = [
        Person(2 + 0j, velocity=-1 + 0j),
        Person(2.48 + 0j, velocity=1 + 0j),
    ]
    push_people(people, Simulation.DT, ignore)
    move(people)
    assert [person.velocity for person in people] == [-1 + 0j, 1 + 0j]


def test_a_contact_stresses_both_people() -> None:
    people = [Person(2 + 0j), Person(2.4 + 0j)]
    push_people(people, Simulation.DT, ignore)
    assert all(person.stress > 0 for person in people)


@pytest.mark.parametrize("layout", PRESETS.values(), ids=PRESETS.keys())
def test_every_contact_of_a_jammed_crowd_is_applied(layout: Layout) -> None:
    simulation = Simulation.start(layout, 100, Random(0))
    for _ in range(300):  # 3 s: the crowd jams at the doors
        simulation.step(ignore)
    people = simulation.people
    expected = {person: 0j for person in people}
    for person, other in combinations(people, 2):
        if abs(person.position - other.position) < person.radius + other.radius:
            push = force_between(person, other)
            expected[person] -= push
            expected[other] += push
    push_people(people, Simulation.DT, ignore)
    assert any(expected.values())
    assert [person.force for person in people] == pytest.approx(list(expected.values()))


def test_bodies_wider_than_drawn_ones_push_each_other() -> None:
    people = [Person(0.54 + 1j, 0.3), Person(1.12 + 1j, 0.3)]
    push_people(people, Simulation.DT, ignore)
    assert people[0].force.real < 0 < people[1].force.real


SQUARE = 0.5  # m
BODY = Person(2.25 + 2.25j)  # at the centre of its square


@pytest.mark.parametrize("side", [1, 1 + 1j, 1j, -1 + 1j, -1, -1 - 1j, -1j, 1 - 1j])
def test_the_grid_lists_whoever_stands_in_a_square_next_to_the_body(side: complex) -> None:
    neighbour = Person(BODY.position + SQUARE * side)
    grid = PeopleGrid.of([neighbour], SQUARE)
    assert list(grid.near(BODY)) == [neighbour]


def test_the_grid_lists_nobody_two_squares_away() -> None:
    grid = PeopleGrid.of([Person(BODY.position + 2 * SQUARE)], SQUARE)
    assert list(grid.near(BODY)) == []


def test_someone_added_to_the_grid_is_listed() -> None:
    grid = PeopleGrid.of([], SQUARE)
    newcomer = Person(BODY.position + 0.1)
    grid.add(newcomer)
    assert list(grid.near(BODY)) == [newcomer]


def test_a_refilled_grid_lists_people_where_they_now_stand() -> None:
    walker = Person(BODY.position + 0.1)
    grid = PeopleGrid.of([walker], SQUARE)
    walker.position += 2 * SQUARE
    grid.refill([walker])
    assert list(grid.near(BODY)) == []
    assert list(grid.near(walker)) == [walker]


OVERLAP = 0.05  # m
SPRING = WALL_STIFFNESS * OVERLAP  # push of the squeeze
SPRING_KICK = SPRING * Simulation.DT / Person.MASS_MEAN  # speed it gives a mean person in one step


def test_pushed_along_the_normal_of_a_wall() -> None:
    person = Person(complex(person_radius() - OVERLAP, 3))
    push_off_walls(person, LAYOUT.room.walls, Simulation.DT, ignore)
    person.move(Simulation.DT)
    assert person.velocity == pytest.approx(complex(SPRING_KICK, 0))


def test_pushed_away_from_a_corner() -> None:
    corner = LAYOUT.obstacles[0].walls[0].start
    away = person_radius() - OVERLAP
    person = Person(corner - away * (0.6 + 0.8j))
    push_off_walls(person, LAYOUT.obstacles[0].walls, Simulation.DT, ignore)
    person.move(Simulation.DT)
    assert person.velocity == pytest.approx(-SPRING_KICK * (0.6 + 0.8j))


def test_pushed_once_near_an_obstacle_corner() -> None:
    corner = LAYOUT.obstacles[0].walls[0].start
    person = Person(corner + complex(0.01, -(person_radius() - OVERLAP)))
    push_off_walls(person, LAYOUT.obstacles[0].walls, Simulation.DT, ignore)
    person.move(Simulation.DT)
    assert person.velocity == pytest.approx(complex(0, -SPRING_KICK))


def test_damper_resists_the_approach() -> None:
    person = Person(complex(person_radius() - OVERLAP, 3), velocity=-0.1 + 0j)
    push_off_walls(person, LAYOUT.room.walls, Simulation.DT, ignore)
    person.move(Simulation.DT)
    damper_kick = WALL_DAMPING * 0.1 * Simulation.DT / Person.MASS_MEAN
    assert person.velocity == pytest.approx(complex(-0.1 + SPRING_KICK + damper_kick, 0))


def test_a_body_moving_away_is_not_pulled_back_to_the_wall() -> None:
    person = Person(complex(person_radius() - 0.01, 3), velocity=1 + 0j)
    push_off_walls(person, LAYOUT.room.walls, Simulation.DT, ignore)
    person.move(Simulation.DT)
    assert person.velocity == 1 + 0j


def test_records_the_force_on_the_body_where_it_stands_over_the_step() -> None:
    person = Person(complex(person_radius() - OVERLAP, 3))
    recorded: list[tuple[complex, complex, float]] = []
    push_off_walls(
        person,
        LAYOUT.room.walls,
        Simulation.DT,
        lambda point, force, step: recorded.append((point, force, step)),
    )
    ((point, force, step),) = recorded
    assert abs(force) == pytest.approx(SPRING)
    assert point == person.position
    assert step == Simulation.DT


def test_untouched_when_clear() -> None:
    person = Person(3 + 3j, velocity=3 + 4j)
    assert push_off_walls(person, LAYOUT.walls, Simulation.DT, ignore) is None
    person.move(Simulation.DT)
    assert person.velocity == 3 + 4j


def test_a_wall_contact_stresses() -> None:
    person = Person(complex(person_radius() - OVERLAP, 3))
    push_off_walls(person, LAYOUT.room.walls, Simulation.DT, ignore)
    assert person.stress > 0


def test_no_stress_when_clear() -> None:
    person = Person(3 + 3j)
    push_off_walls(person, LAYOUT.room.walls, Simulation.DT, ignore)
    assert person.stress == 0


def test_pushes_from_a_wall_and_a_person_add_up_in_any_order() -> None:
    assert velocity_between_wall_and_person(walls_first=True) == pytest.approx(
        velocity_between_wall_and_person(walls_first=False)
    )


def velocity_between_wall_and_person(walls_first: bool) -> complex:
    person = Person(complex(person_radius() - OVERLAP, 3), velocity=-0.1 + 0j)
    people = [person, Person(person.position + 0.4)]
    if walls_first:
        push_off_walls(person, LAYOUT.room.walls, Simulation.DT, ignore)
    push_people(people, Simulation.DT, ignore)
    if not walls_first:
        push_off_walls(person, LAYOUT.room.walls, Simulation.DT, ignore)
    person.move(Simulation.DT)
    return person.velocity


def test_returns_the_wall_it_pushes_off() -> None:
    person = Person(complex(person_radius() - OVERLAP, 3))
    wall = push_off_walls(person, LAYOUT.walls, Simulation.DT, ignore)
    assert wall is not None
    assert (wall.start, wall.direction, wall.length) == (0j, 1j, LAYOUT.height)


TRIANGLE = convex_polygon([(6, 2.3), (7.5, 4.7), (6.6, 4.7), (5.4, 4.7), (4.5, 4.7)])


def test_at_a_sharp_corner_the_body_leans_on_the_side_it_faces() -> None:
    wall = push_off_walls(Person(4.3 + 4.65j), TRIANGLE.walls, Simulation.DT, ignore)
    assert wall is not None
    assert wall.start == 4.5 + 4.7j


def test_a_body_a_metre_off_a_sharp_corner_is_clear_of_the_obstacle() -> None:
    assert not overlaps(Person(3.5 + 4.2j), TRIANGLE)


WALL = Edge.between(0j, 10 + 0j)


def test_along_wall_heads_for_the_end_nearer_the_target() -> None:
    assert along_wall(1j, WALL, 8 + 5j) == 1 + 0j
    assert along_wall(1j, WALL, 2 + 5j) == -1 + 0j


def test_along_wall_ignores_where_the_wish_leans() -> None:
    assert along_wall(0.6 + 0.8j, WALL, 2 + 5j) == pytest.approx(-1 + 0j)


def test_along_wall_keeps_the_strength_of_the_wish() -> None:
    assert along_wall(0.5j, WALL, 8 + 5j) == 0.5 + 0j


def person_radius() -> float:
    return Person(0j).radius

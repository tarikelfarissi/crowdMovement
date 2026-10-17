"""Contacts push people apart and off walls; a wish into a wall slides along it."""

import pytest

from crowdmovement import layout
from crowdmovement import parameters as params
from crowdmovement.contact import along_wall, force_between, push_off_polygon, push_people
from crowdmovement.geometry import TOLERANCE, Edge, Vec, add, norm, scale, sub
from crowdmovement.person import Person


def ignore(point: Vec, force: Vec) -> None:
    pass


def momentum(people: list[Person]) -> Vec:
    total: Vec = (0.0, 0.0)
    for person in people:
        total = add(total, scale(person.mass, person.velocity))
    return total


def move(people: list[Person]) -> None:
    for person in people:
        person.move()


def test_no_force_without_overlap() -> None:
    people = [Person((100, 0)), Person((100 + 2 * params.mean_radius + 1, 0))]
    recorded: list[tuple[Vec, Vec]] = []
    push_people(people, lambda point, force: recorded.append((point, force)))
    move(people)
    assert recorded == []
    assert all(person.velocity == (0, 0) for person in people)


def test_conserves_momentum_with_unequal_masses() -> None:
    people = [
        Person((100, 0), 20, velocity=(80, 0)),
        Person((145, 0), 30, velocity=(-30, 0)),
    ]
    before = momentum(people)
    push_people(people, ignore)
    move(people)
    assert all(abs(d) < TOLERANCE for d in sub(momentum(people), before))


def test_same_squeeze_same_push_whatever_the_masses() -> None:
    light = (Person((100, 0), 20), Person((135, 0), 20))
    heavy = (Person((100, 0), 30), Person((155, 0), 30))
    assert force_between(*light) == pytest.approx(force_between(*heavy))


def test_each_person_of_a_pair_is_pressed_where_they_stand_in_opposite_ways() -> None:
    recorded: list[tuple[Vec, Vec]] = []
    push_people(
        [Person((200, 0)), Person((240, 0))], lambda point, force: recorded.append((point, force))
    )
    (first_point, first_force), (second_point, second_force) = recorded
    assert (first_point, second_point) == ((200, 0), (240, 0))
    assert first_force == scale(-1, second_force)


def test_never_pulls_people_moving_apart() -> None:
    people = [
        Person((200, 0), velocity=(-100, 0)),
        Person((248, 0), velocity=(100, 0)),
    ]
    push_people(people, ignore)
    move(people)
    assert [person.velocity for person in people] == [(-100, 0), (100, 0)]
    assert [person.stress for person in people] == [0, 0]


def test_stress_grows_with_the_contact_force() -> None:
    people = [Person((200, 0)), Person((240, 0))]
    recorded: list[tuple[Vec, Vec]] = []
    push_people(people, lambda point, force: recorded.append((point, force)))
    (_, force), _ = recorded
    expected = params.stress_per_force * norm(force) * params.dt
    assert [person.stress for person in people] == pytest.approx([expected, expected])


OVERLAP = 5  # cm
SPRING = params.contact_stiffness * OVERLAP  # push of the squeeze
SPRING_KICK = SPRING * params.dt / params.mean_mass  # speed it gives a mean person in one step
NO_WISH = (0.0, 0.0)


def test_pushed_along_the_normal_of_a_wall() -> None:
    person = Person((person_radius() - OVERLAP, 300))
    push_off_polygon(person, layout.room, ignore, NO_WISH)
    person.move()
    assert person.velocity == pytest.approx((SPRING_KICK, 0))


def test_pushed_away_from_a_corner() -> None:
    corner_x, corner_y = layout.obstacles[0].walls[0].start
    away = person_radius() - OVERLAP
    person = Person((corner_x - 0.6 * away, corner_y - 0.8 * away))
    push_off_polygon(person, layout.obstacles[0], ignore, NO_WISH)
    person.move()
    assert person.velocity == pytest.approx((-0.6 * SPRING_KICK, -0.8 * SPRING_KICK))


def test_pushed_once_near_an_obstacle_corner() -> None:
    corner_x, corner_y = layout.obstacles[0].walls[0].start
    person = Person((corner_x + 1, corner_y - (person_radius() - OVERLAP)))
    push_off_polygon(person, layout.obstacles[0], ignore, NO_WISH)
    person.move()
    assert person.velocity == pytest.approx((0, -SPRING_KICK))


def test_damper_resists_the_approach() -> None:
    person = Person((person_radius() - OVERLAP, 300), velocity=(-10, 0))
    push_off_polygon(person, layout.room, ignore, NO_WISH)
    person.move()
    damper_kick = params.contact_damping * 10 * params.dt / params.mean_mass
    assert person.velocity == pytest.approx((-10 + SPRING_KICK + damper_kick, 0))


def test_never_pulls_a_body_moving_away() -> None:
    person = Person((person_radius() - 1, 300), velocity=(100, 0))
    push_off_polygon(person, layout.room, ignore, NO_WISH)
    person.move()
    assert person.velocity == (100, 0)
    assert person.stress == 0


def test_records_the_force_on_the_body_where_it_stands() -> None:
    person = Person((person_radius() - OVERLAP, 300))
    recorded: list[tuple[Vec, Vec]] = []
    push_off_polygon(
        person, layout.room, lambda point, force: recorded.append((point, force)), NO_WISH
    )
    ((point, force),) = recorded
    assert norm(force) == pytest.approx(SPRING)
    assert point == person.position


def test_untouched_when_clear() -> None:
    person = Person((300, 300), velocity=(3, 4))
    assert push_off_polygon(person, layout.room, ignore, (0.6, 0.8)) == (0.6, 0.8)
    assert push_off_polygon(person, layout.obstacles[0], ignore, (0.6, 0.8)) == (0.6, 0.8)
    person.move()
    assert person.velocity == (3, 4)


def test_stress_grows_with_the_wall_force() -> None:
    person = Person((person_radius() - OVERLAP, 300))
    push_off_polygon(person, layout.room, ignore, NO_WISH)
    assert person.stress == pytest.approx(params.stress_per_force * SPRING * params.dt)


def test_no_stress_when_clear() -> None:
    person = Person((300, 300))
    push_off_polygon(person, layout.room, ignore, NO_WISH)
    assert person.stress == 0


def test_pushes_from_a_wall_and_a_person_add_up_in_any_order() -> None:
    assert velocity_between_wall_and_person(walls_first=True) == pytest.approx(
        velocity_between_wall_and_person(walls_first=False)
    )


def velocity_between_wall_and_person(walls_first: bool) -> Vec:
    person = Person((person_radius() - OVERLAP, 300), velocity=(-10, 0))
    people = [person, Person((person.position[0] + 40, 300))]
    if walls_first:
        push_off_polygon(person, layout.room, ignore, NO_WISH)
    push_people(people, ignore)
    if not walls_first:
        push_off_polygon(person, layout.room, ignore, NO_WISH)
    person.move()
    return person.velocity


def test_a_wish_into_a_wall_turns_along_it() -> None:
    person = Person((person_radius() - OVERLAP, 300))
    assert push_off_polygon(person, layout.room, ignore, (-0.6, 0.8)) == pytest.approx((0, 1))


def test_a_wish_away_from_a_wall_is_kept() -> None:
    person = Person((person_radius() - OVERLAP, 300))
    assert push_off_polygon(person, layout.room, ignore, (0.6, 0.8)) == (0.6, 0.8)


def test_a_wish_straight_into_the_obstacle_turns_toward_its_nearer_corner() -> None:
    obstacle = layout.obstacles[0]
    assert push_off_polygon(Person((450, 130)), obstacle, ignore, (0, 1)) == pytest.approx((-1, 0))
    assert push_off_polygon(Person((550, 130)), obstacle, ignore, (0, 1)) == pytest.approx((1, 0))


WALL = Edge.between((0, 0), (10, 0))
FROM_WALL = (0, -1)  # push off WALL, for a body below it


def test_along_wall_takes_the_side_the_wish_leans_to() -> None:
    assert along_wall((5, -1), (0.6, 0.8), FROM_WALL, WALL) == (1, 0)
    assert along_wall((5, -1), (-0.6, 0.8), FROM_WALL, WALL) == (-1, 0)


def test_along_wall_heads_for_the_nearer_end_when_the_wish_is_straight_in() -> None:
    assert along_wall((2, -1), (0, 1), FROM_WALL, WALL) == (-1, 0)
    assert along_wall((8, -1), (0, 1), FROM_WALL, WALL) == (1, 0)


def test_along_wall_heads_for_the_wall_start_when_both_ends_are_as_far() -> None:
    assert along_wall((5, -1), (0, 1), FROM_WALL, WALL) == (-1, 0)


def person_radius() -> float:
    return Person((0, 0)).radius

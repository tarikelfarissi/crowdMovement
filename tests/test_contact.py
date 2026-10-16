"""Contact between two people: one shared spring-damper force along the line of centers."""

import pytest

from crowdmovement import parameters as params
from crowdmovement.contact import push_people
from crowdmovement.geometry import TOLERANCE, Vec, add, norm, scale, sub
from crowdmovement.person import Person


def momentum(people: list[Person]) -> Vec:
    total: Vec = (0.0, 0.0)
    for person in people:
        total = add(total, scale(person.mass, person.velocity))
    return total


def test_no_force_without_overlap() -> None:
    people = [Person((100, 0)), Person((100 + 2 * params.mean_radius + 1, 0))]
    assert push_people(people) == []
    assert all(person.velocity == (0, 0) for person in people)


def test_conserves_momentum_with_unequal_masses() -> None:
    people = [
        Person((100, 0), 20, velocity=(80, 0)),
        Person((145, 0), 30, velocity=(-30, 0)),
    ]
    before = momentum(people)
    push_people(people)
    assert all(abs(d) < TOLERANCE for d in sub(momentum(people), before))


def test_each_person_of_a_pair_is_pressed_where_they_stand_in_opposite_ways() -> None:
    first, second = push_people([Person((200, 0)), Person((240, 0))])
    assert (first.point, second.point) == ((200, 0), (240, 0))
    assert first.force == scale(-1, second.force)


def test_contact_point_stays_where_the_contact_happened() -> None:
    person, other = Person((200, 0)), Person((240, 0))
    contact, _ = push_people([person, other])
    person.position = (0, 0)
    assert contact.point == (200, 0)


def test_never_pulls_people_moving_apart() -> None:
    people = [
        Person((200, 0), velocity=(-100, 0)),
        Person((248, 0), velocity=(100, 0)),
    ]
    push_people(people)
    assert [person.velocity for person in people] == [(-100, 0), (100, 0)]
    assert [person.stress for person in people] == [0, 0]


def test_stress_grows_with_the_contact_force() -> None:
    people = [Person((200, 0)), Person((240, 0))]
    contact, _ = push_people(people)
    expected = params.stress_per_force * norm(contact.force) * params.dt
    assert [person.stress for person in people] == pytest.approx([expected, expected])

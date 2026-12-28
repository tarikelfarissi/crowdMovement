"""A person over one step: pushed by forces, heading for the exit, moving on."""

from random import Random

import pytest

from crowdmovement.person import Person
from crowdmovement.simulation import Simulation

DOWN = 1j


@pytest.mark.parametrize("radius", [0.1, 0.2])
def test_a_force_changes_velocity_inversely_to_mass(radius: float) -> None:
    person = Person(0j, radius, velocity=1 + 1j)
    person.get_pushed(3 - 4j, Simulation.DT)
    person.move(Simulation.DT)
    assert person.velocity == pytest.approx(1 + 1j + Simulation.DT / person.mass * (3 - 4j))


def test_forces_of_a_step_add_up() -> None:
    person = Person(0j)
    person.get_pushed(3 - 4j, Simulation.DT)
    person.get_pushed(1 + 2j, Simulation.DT)
    person.move(Simulation.DT)
    assert person.velocity == pytest.approx(Simulation.DT / person.mass * (4 - 2j))


def test_a_move_spends_the_force() -> None:
    person = Person(0j)
    person.get_pushed(3 - 4j, Simulation.DT)
    person.move(Simulation.DT)
    velocity = person.velocity
    person.move(Simulation.DT)
    assert person.velocity == velocity


def test_a_force_stresses_by_its_magnitude() -> None:
    person = Person(0j, stress=1)
    person.get_pushed(3 - 4j, Simulation.DT)
    assert person.stress == pytest.approx(1 + 5 * Simulation.DT / Person.STRESS_TIME)


def test_closes_the_gap_to_the_desired_velocity_over_the_relaxation_time() -> None:
    person = Person(5 + 1j, velocity=-1j, desired_speed=1.2)
    person.walk_to_exit(DOWN)
    person.move(Simulation.DT)
    gap = 1.2 + 1
    assert person.velocity == pytest.approx(
        complex(0, -1 + gap * Simulation.DT / Person.RELAXATION_TIME)
    )


def test_fast_person_slows_down_to_desired_speed() -> None:
    person = Person(5 + 1j, velocity=4j, desired_speed=1.2)
    for _ in range(500):
        person.walk_to_exit(DOWN)
        person.move(Simulation.DT)
    assert abs(abs(person.velocity) - 1.2) < 0.01 * 1.2


def test_moves_one_step_at_its_velocity() -> None:
    person = Person(0j, velocity=1 - 0.5j)
    person.move(Simulation.DT)
    assert person.position == pytest.approx(Simulation.DT * (1 - 0.5j))


def test_a_speed_limit_slows_only_whoever_is_faster_without_turning_them() -> None:
    fast, slow = Person(0j, velocity=3 + 4j), Person(0j, velocity=0.3 + 0.4j)
    fast.move(Simulation.DT, speed_limit=1)
    slow.move(Simulation.DT, speed_limit=1)
    assert fast.velocity == pytest.approx(0.6 + 0.8j)
    assert fast.position == pytest.approx(Simulation.DT * (0.6 + 0.8j))
    assert slow.velocity == 0.3 + 0.4j


def test_stress_fades_over_a_step() -> None:
    person = Person(0j, stress=0.5)
    person.move(Simulation.DT)
    assert person.stress == pytest.approx(0.5 * (1 - Simulation.DT / Person.STRESS_TIME))


def test_under_steady_pushes_stress_settles_at_their_sum() -> None:
    person = Person(0j)
    for _ in range(500):
        person.get_pushed(300 + 0j, Simulation.DT)
        person.get_pushed(-200j, Simulation.DT)
        person.move(Simulation.DT)
    assert person.stress == pytest.approx(500, rel=0.05)


def test_a_random_person_starts_at_rest() -> None:
    assert Person.random(1, 1, Random(0)).velocity == 0j


def test_random_people_want_different_speeds_within_the_spread() -> None:
    rng = Random(0)
    speeds = {Person.random(1, 1, rng).desired_speed for _ in range(100)}
    assert len(speeds) > 1
    assert all(abs(speed - Person.SPEED_MEAN) <= Person.SPEED_SPREAD for speed in speeds)

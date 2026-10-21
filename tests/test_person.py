"""A person over one step: pushed by forces, heading for the exit, moving on."""

from random import Random

import pytest

from crowdmovement.geometry import add, norm, scale
from crowdmovement.person import Person
from crowdmovement.simulation import Simulation

DOWN = (0, 1)


@pytest.mark.parametrize("radius", [0.1, 0.2])
def test_a_force_changes_velocity_inversely_to_mass(radius: float) -> None:
    person = Person((0, 0), radius, velocity=(1, 1))
    person.get_pushed((3, -4), Simulation.DT)
    person.move(Simulation.DT)
    assert person.velocity == pytest.approx(
        add((1, 1), scale(Simulation.DT / person.mass, (3, -4)))
    )


def test_forces_of_a_step_add_up() -> None:
    person = Person((0, 0))
    person.get_pushed((3, -4), Simulation.DT)
    person.get_pushed((1, 2), Simulation.DT)
    person.move(Simulation.DT)
    assert person.velocity == pytest.approx(scale(Simulation.DT / person.mass, (4, -2)))


def test_a_move_spends_the_force() -> None:
    person = Person((0, 0))
    person.get_pushed((3, -4), Simulation.DT)
    person.move(Simulation.DT)
    velocity = person.velocity
    person.move(Simulation.DT)
    assert person.velocity == velocity


def test_a_force_stresses_by_its_magnitude_whatever_its_direction() -> None:
    pushed, pulled = Person((0, 0), stress=1), Person((0, 0), stress=1)
    pushed.get_pushed((3, -4), Simulation.DT)
    pulled.get_pushed((-3, 4), Simulation.DT)
    expected = 1 + Person.STRESS_PER_FORCE * 5 * Simulation.DT
    assert pushed.stress == pytest.approx(expected)
    assert pulled.stress == pytest.approx(expected)


def test_closes_the_gap_to_the_desired_velocity_over_the_relaxation_time() -> None:
    person = Person((5, 1), velocity=(0, -1), desired_speed=1.2)
    person.walk_to_exit(DOWN)
    person.move(Simulation.DT)
    gap = 1.2 + 1
    assert person.velocity == pytest.approx((0, -1 + gap * Simulation.DT / Person.RELAXATION_TIME))


def test_fast_person_slows_down_to_desired_speed() -> None:
    person = Person((5, 1), velocity=(0, 4), desired_speed=1.2)
    for _ in range(500):
        person.walk_to_exit(DOWN)
        person.move(Simulation.DT)
    assert abs(norm(person.velocity) - 1.2) < 0.01 * 1.2


def test_moves_one_step_at_its_velocity() -> None:
    person = Person((0, 0), velocity=(1, -0.5))
    person.move(Simulation.DT)
    assert person.position == pytest.approx((1 * Simulation.DT, -0.5 * Simulation.DT))


def test_stress_fades_over_a_step() -> None:
    person = Person((0, 0), stress=0.5)
    person.move(Simulation.DT)
    assert person.stress == pytest.approx(0.5 - Person.STRESS_DECAY * Simulation.DT)


def test_stress_saturates_at_one() -> None:
    person = Person((0, 0), stress=5.0)
    person.move(Simulation.DT)
    assert person.stress == 1.0


def test_a_random_person_starts_at_rest() -> None:
    assert Person.random(1, 1, Random(0)).velocity == (0.0, 0.0)


def test_random_people_want_different_speeds_within_the_spread() -> None:
    rng = Random(0)
    speeds = {Person.random(1, 1, rng).desired_speed for _ in range(100)}
    assert len(speeds) > 1
    assert all(abs(speed - Person.SPEED_MEAN) <= Person.SPEED_SPREAD for speed in speeds)

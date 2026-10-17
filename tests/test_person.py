"""A person over one step: pushed by forces, heading for the exit, moving on."""

import pytest

from crowdmovement import parameters as params
from crowdmovement.geometry import TOLERANCE, add, norm, scale
from crowdmovement.person import Person

STEP = params.max_acceleration * params.dt  # speed gained in one step from rest
DOWN = (0, 1)


@pytest.mark.parametrize("radius", [10, 20])
def test_a_force_changes_velocity_inversely_to_mass(radius: float) -> None:
    person = Person((0, 0), radius, velocity=(1, 1))
    person.get_pushed((3, -4))
    person.move()
    assert person.velocity == pytest.approx(add((1, 1), scale(params.dt / person.mass, (3, -4))))


def test_forces_of_a_step_add_up() -> None:
    person = Person((0, 0))
    person.get_pushed((3, -4))
    person.get_pushed((1, 2))
    person.move()
    assert person.velocity == pytest.approx(scale(params.dt / person.mass, (4, -2)))


def test_a_move_spends_the_force() -> None:
    person = Person((0, 0))
    person.get_pushed((3, -4))
    person.move()
    velocity = person.velocity
    person.move()
    assert person.velocity == velocity


def test_a_force_stresses_by_its_magnitude_whatever_its_direction() -> None:
    pushed, pulled = Person((0, 0), stress=1), Person((0, 0), stress=1)
    pushed.get_pushed((3, -4))
    pulled.get_pushed((-3, 4))
    expected = 1 + params.stress_per_force * 5 * params.dt
    assert pushed.stress == pytest.approx(expected)
    assert pulled.stress == pytest.approx(expected)


def test_acceleration_to_the_exit_is_capped() -> None:
    person = Person((500, 100), velocity=(0, -100))
    person.walk_to_exit(DOWN)
    person.move()
    assert abs(person.velocity[1] - (-100.0 + STEP)) < TOLERANCE


def test_fast_person_slows_down_to_desired_speed() -> None:
    person = Person((500, 100), velocity=(0, 400))
    for _ in range(500):
        person.walk_to_exit(DOWN)
        person.move()
    assert abs(norm(person.velocity) - params.desired_speed) < 0.01 * params.desired_speed


def test_moves_one_step_at_its_velocity() -> None:
    person = Person((0, 0), velocity=(100, -50))
    person.move()
    assert person.position == pytest.approx((100 * params.dt, -50 * params.dt))


def test_stress_fades_over_a_step() -> None:
    person = Person((0, 0), stress=0.5)
    person.move()
    assert person.stress == pytest.approx(0.5 - params.stress_decay * params.dt)


def test_stress_saturates_at_one() -> None:
    person = Person((0, 0), stress=5.0)
    person.move()
    assert person.stress == 1.0


def test_a_random_person_starts_at_rest() -> None:
    assert Person.random(100, 100).velocity == (0.0, 0.0)

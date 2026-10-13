"""A force applied to a person over one step."""

import pytest

from crowdmovement import parameters as params
from crowdmovement.geometry import add, scale
from crowdmovement.person import Person


@pytest.mark.parametrize("radius", [10, 20])
def test_a_force_changes_velocity_inversely_to_mass(radius: float) -> None:
    person = Person((0, 0), radius, velocity=(1, 1))
    person.apply_force((3, -4))
    assert person.velocity == pytest.approx(add((1, 1), scale(params.dt / person.mass, (3, -4))))


def test_a_force_stresses_by_its_magnitude_whatever_its_direction() -> None:
    pushed, pulled = Person((0, 0), stress=1), Person((0, 0), stress=1)
    pushed.apply_force((3, -4))
    pulled.apply_force((-3, 4))
    expected = 1 + params.stress_per_force * 5 * params.dt
    assert pushed.stress == pytest.approx(expected)
    assert pulled.stress == pytest.approx(expected)


def test_moves_one_step_at_its_velocity() -> None:
    person = Person((0, 0), velocity=(100, -50))
    person.advance()
    assert person.position == pytest.approx((100 * params.dt, -50 * params.dt))


def test_stress_fades_over_a_step() -> None:
    person = Person((0, 0), stress=0.5)
    person.advance()
    assert person.stress == pytest.approx(0.5 - params.stress_decay * params.dt)


def test_stress_saturates_at_one() -> None:
    person = Person((0, 0), stress=5.0)
    person.advance()
    assert person.stress == 1.0


def test_a_random_person_starts_at_rest() -> None:
    assert Person.random(100, 100).velocity == (0.0, 0.0)

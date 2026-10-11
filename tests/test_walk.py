"""People walk toward the exit at a desired speed, with a bounded acceleration."""

from crowdmovement import parameters as params
from crowdmovement.geometry import TOLERANCE
from crowdmovement.person import Person
from crowdmovement.simulation import walk_to_exits


def test_acceleration_is_capped() -> None:
    person = Person((500, 100), velocity=(0, -100))
    walk_to_exits([person])
    assert abs(person.velocity[1] - (-100.0 + params.max_acceleration * params.dt)) < TOLERANCE


def test_fast_person_slows_down_to_desired_speed() -> None:
    person = Person((500, 100), velocity=(0, 400))
    for _ in range(500):
        walk_to_exits([person])
    assert abs(person.speed() - params.desired_speed) < 0.01 * params.desired_speed

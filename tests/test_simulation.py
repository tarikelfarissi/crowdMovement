"""Stress fades and saturates at 1."""

import pytest

from crowdmovement import parameters as params
from crowdmovement.person import Person
from crowdmovement.simulation import move_people


def test_stress_saturates_at_one() -> None:
    [person] = move_people([Person((500, 100), stress=5.0)])
    assert person.stress == 1.0


def test_stress_fades() -> None:
    [person] = move_people([Person((500, 100), stress=0.5)])
    assert person.stress == pytest.approx(0.5 - params.stress_decay * params.dt)

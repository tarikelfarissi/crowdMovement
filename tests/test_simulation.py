"""People leave once far enough past a door; stress fades and saturates at 1."""

import pytest

from crowdmovement import layout
from crowdmovement import parameters as params
from crowdmovement.person import Person
from crowdmovement.simulation import move_people


def test_people_crossing_the_exit_line_leave_in_the_same_step() -> None:
    just_inside = (layout.room_width / 2, layout.room_height + params.distance_outside - 1)
    person = Person(just_inside, velocity=(0.0, params.desired_speed))
    assert move_people([person]) == []


def test_stress_saturates_at_one() -> None:
    [person] = move_people([Person((500, 100), stress=5.0)])
    assert person.stress == 1.0


def test_stress_fades() -> None:
    [person] = move_people([Person((500, 100), stress=0.5)])
    assert person.stress == pytest.approx(0.5 - params.stress_decay * params.dt)

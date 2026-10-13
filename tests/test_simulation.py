"""People leave once far enough past a door; a step returns every contact, walls included."""

import pytest

from crowdmovement import layout
from crowdmovement import parameters as params
from crowdmovement.person import Person
from crowdmovement.simulation import Simulation


def test_people_crossing_the_exit_line_leave_in_the_same_step() -> None:
    just_inside = (layout.room_width / 2, layout.room_height + params.distance_outside - 1)
    simulation = Simulation([Person(just_inside, velocity=(0.0, 2 / params.dt))])
    simulation.step()
    assert simulation.is_over


def test_a_step_returns_the_wall_contacts() -> None:
    against_the_left_wall = (params.mean_radius - 5, 300)
    (contact,) = Simulation([Person(against_the_left_wall)]).step()
    assert contact.point == pytest.approx((0, 300))

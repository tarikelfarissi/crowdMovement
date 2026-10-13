"""People leave once far enough past a door."""

from crowdmovement import layout
from crowdmovement import parameters as params
from crowdmovement.person import Person
from crowdmovement.simulation import Simulation


def test_people_crossing_the_exit_line_leave_in_the_same_step() -> None:
    just_inside = (layout.room_width / 2, layout.room_height + params.distance_outside - 1)
    simulation = Simulation([Person(just_inside, velocity=(0.0, 2 / params.dt))])
    simulation.step()
    assert simulation.is_over

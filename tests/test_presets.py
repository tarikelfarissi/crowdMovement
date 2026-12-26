"""Every preset holds 100 people and empties in time; only the bottleneck may jam."""

from random import Random

import pytest

from crowdmovement.contact import ignore
from crowdmovement.presets import PRESETS
from crowdmovement.simulation import Simulation

CROWD_SIZE = 100
# s, about 1.5 times what the crowd takes
TIME_LIMITS = {
    "central-obstacle": 14,
    "empty-room": 20,
    "exit-pillar": 23,
    "two-doors": 12,
    "funnel": 19,
    "stairwell": 44,
    "triangle-stairwell": 46,
    "hall": 73,
}


def run(name: str) -> Simulation:
    simulation = Simulation.start(PRESETS[name], CROWD_SIZE, Random(0))
    assert len(simulation.people) == CROWD_SIZE
    simulation.run(ignore)
    return simulation


@pytest.mark.parametrize(("name", "time_limit"), TIME_LIMITS.items())
def test_the_whole_crowd_gets_out_in_time(name: str, time_limit: float) -> None:
    simulation = run(name)
    assert not simulation.people
    assert simulation.last_exit < time_limit


def test_people_get_out_of_the_bottleneck_even_if_it_jams() -> None:
    assert len(run("bottleneck").people) < CROWD_SIZE

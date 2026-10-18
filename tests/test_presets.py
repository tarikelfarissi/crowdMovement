"""Every preset holds a full crowd and lets people out; a crowd may jam at a door."""

import random

import pytest

from crowdmovement.presets import PRESETS
from crowdmovement.simulation import Simulation

CROWD_SIZE = 100
NAMES = [
    "central-obstacle",
    "empty-room",
    "bottleneck",
    "exit-pillar",
    "two-doors",
    "funnel",
    "stairwell",
    "triangle-stairwell",
]


@pytest.mark.parametrize("name", NAMES)
def test_the_whole_crowd_fits_and_people_get_out(name: str) -> None:
    random.seed(0)
    simulation = Simulation.start(PRESETS[name], CROWD_SIZE)
    assert len(simulation.people) == CROWD_SIZE
    while not simulation.is_over:
        simulation.step()
    assert len(simulation.people) < CROWD_SIZE

"""A seeded headless run is reproducible: nothing leaks from one run into the next."""

import hashlib
import json
import random

from crowdmovement import parameters as params
from crowdmovement.presets import PRESETS
from crowdmovement.simulation import Simulation

SEED = 42
CROWD_SIZE = 100


def run() -> dict[str, object]:
    random.seed(SEED)
    simulation = Simulation.start(PRESETS["central-obstacle"], CROWD_SIZE)
    people = len(simulation.people)
    while not simulation.is_over:
        simulation.step()
    grid = json.dumps(simulation.heatmap.cells).encode()
    return {
        "people": people,
        "steps": simulation.steps,
        "evacuation_time": simulation.steps * params.dt,
        "total_force_over_time": sum(map(sum, simulation.heatmap.cells)),
        "heatmap_sha256": hashlib.sha256(grid).hexdigest(),
    }


def test_runs_are_independent() -> None:
    assert run() == run()

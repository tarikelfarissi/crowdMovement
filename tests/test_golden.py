"""Golden master: a seeded headless run must reproduce the recorded baseline exactly.

Regenerate the baseline (only on purpose): UPDATE_GOLDEN=1 uv run pytest
"""

import hashlib
import json
import os
import random
from pathlib import Path

from crowdmovement import parameters as params
from crowdmovement.heatmap import new_heatmap, record_contacts
from crowdmovement.placement import place_people
from crowdmovement.simulation import Simulation

GOLDEN = Path(__file__).parent / "golden.json"
SEED = 42


def run() -> dict[str, object]:
    random.seed(SEED)
    simulation = Simulation(place_people())
    people = len(simulation.people)
    heatmap = new_heatmap()
    while not simulation.is_over:
        record_contacts(heatmap, simulation.step())
    grid = json.dumps(heatmap).encode()
    return {
        "seed": SEED,
        "people": people,
        "steps": simulation.steps,
        "evacuation_time": simulation.steps * params.dt,
        "total_force_over_time": sum(map(sum, heatmap)),
        "heatmap_sha256": hashlib.sha256(grid).hexdigest(),
    }


def test_runs_are_independent() -> None:
    assert run() == run()


def test_matches_golden() -> None:
    result = run()
    if os.environ.get("UPDATE_GOLDEN"):
        GOLDEN.write_text(json.dumps(result, indent=2) + "\n")
    assert result == json.loads(GOLDEN.read_text())

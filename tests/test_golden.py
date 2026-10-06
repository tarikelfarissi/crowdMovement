"""Golden master: a seeded headless run must reproduce the recorded baseline exactly.

Regenerate the baseline (only on purpose): UPDATE_GOLDEN=1 uv run pytest
"""

import hashlib
import json
import os
import random
from pathlib import Path
from types import ModuleType

import pygame
import pytest

GOLDEN = Path(__file__).parent / "golden.json"
SEED = 42


class _NoWaitClock:
    def tick(self, *_: object) -> int:
        return 0


@pytest.fixture
def simulation(monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setattr(pygame.time, "Clock", _NoWaitClock)
    import crowdmovement.simulation as sim

    return sim


def run(sim: ModuleType) -> dict[str, object]:
    random.seed(SEED)
    history, collision_grid = sim.game_loop()
    steps = len(history) - 1
    grid = json.dumps(collision_grid).encode()
    return {
        "seed": SEED,
        "people": len(history[0]),
        "steps": steps,
        "evacuation_time": steps * sim.dt,
        "collisions": sum(map(sum, collision_grid)),
        "collision_grid_sha256": hashlib.sha256(grid).hexdigest(),
    }


def test_runs_do_not_share_collision_grid(simulation: ModuleType) -> None:
    random.seed(SEED)
    _, first = simulation.game_loop()
    random.seed(SEED)
    _, second = simulation.game_loop()
    assert first == second


def test_matches_golden(simulation: ModuleType) -> None:
    result = run(simulation)
    if os.environ.get("UPDATE_GOLDEN"):
        GOLDEN.write_text(json.dumps(result, indent=2) + "\n")
    assert result == json.loads(GOLDEN.read_text())

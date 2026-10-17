"""People leave once far enough past a door; their contacts heat the heatmap."""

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


def test_a_run_without_a_door_still_ends_with_everyone_inside(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(layout, "doors", [])
    simulation = Simulation([Person((500, 300))])
    while not simulation.is_over:
        simulation.step()
    assert len(simulation.people) == 1


def test_more_people_get_more_steps_to_evacuate() -> None:
    alone = Simulation([Person((500, 300))])
    pair = Simulation([Person((500, 300)), Person((600, 300))])
    assert pair.max_steps > alone.max_steps


def test_a_body_against_a_wall_heats_the_heatmap() -> None:
    simulation = Simulation([Person((params.mean_radius - 5, 300))])
    simulation.step()
    assert sum(map(sum, simulation.heatmap.cells)) > 0

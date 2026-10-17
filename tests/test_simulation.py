"""People leave once far enough past a door; their contacts heat the heatmap."""

import pytest

from crowdmovement import parameters as params
from crowdmovement.geometry import convex_polygon
from crowdmovement.heatmap import Heatmap
from crowdmovement.layout import Layout
from crowdmovement.person import Person
from crowdmovement.presets import PRESETS
from crowdmovement.simulation import Simulation

LAYOUT = PRESETS["central-obstacle"]


def simulation_of(people: list[Person], layout: Layout = LAYOUT) -> Simulation:
    return Simulation(layout, people, Heatmap.empty(layout.width, layout.height))


def test_people_crossing_the_exit_line_leave_in_the_same_step() -> None:
    just_inside = (LAYOUT.width / 2, LAYOUT.height + params.distance_outside - 1)
    simulation = simulation_of([Person(just_inside, velocity=(0.0, 2 / params.dt))])
    simulation.step()
    assert simulation.is_over


def test_a_run_where_nobody_leaves_stops_after_the_walk_and_the_stall_time() -> None:
    closed = Layout.of(convex_polygon([(0, 0), (0, 600), (1000, 600), (1000, 0)]), [])
    simulation = simulation_of([Person((500, 300))], closed)
    while not simulation.is_over:
        simulation.step()
    walk = (1000 + 600) / params.desired_speed
    assert len(simulation.people) == 1
    assert simulation.steps * params.dt == pytest.approx(walk + params.stall_time)


def test_a_body_against_a_wall_heats_the_heatmap() -> None:
    simulation = simulation_of([Person((params.mean_radius - 5, 300))])
    simulation.step()
    assert sum(map(sum, simulation.heatmap.cells)) > 0

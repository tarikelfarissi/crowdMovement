"""People leave as they cross a door; their contacts heat the heatmap."""

from crowdmovement.geometry import convex_polygon
from crowdmovement.heatmap import Heatmap
from crowdmovement.layout import Layout
from crowdmovement.person import Person
from crowdmovement.presets import PRESETS
from crowdmovement.simulation import Simulation

LAYOUT = PRESETS["central-obstacle"]


def simulation_of(people: list[Person], layout: Layout = LAYOUT) -> Simulation:
    return Simulation(layout, people, Heatmap.empty(layout.width, layout.height))


def test_people_crossing_a_door_leave_in_the_same_step() -> None:
    just_inside = (LAYOUT.width / 2, LAYOUT.height - 1)
    simulation = simulation_of([Person(just_inside, velocity=(0.0, 2 / Simulation.DT))])
    simulation.step()
    assert simulation.is_over


CLOSED = Layout.of(convex_polygon([(0, 0), (0, 600), (1000, 600), (1000, 0)]), [])


def run_until_over(simulation: Simulation) -> Simulation:
    while not simulation.is_over:
        simulation.step()
    return simulation


def test_a_run_where_nobody_leaves_ends_with_them_inside() -> None:
    simulation = run_until_over(simulation_of([Person((500, 300))], CLOSED))
    assert len(simulation.people) == 1
    assert simulation.steps * Simulation.DT > simulation.stall_time


def test_a_body_against_a_wall_heats_the_heatmap() -> None:
    simulation = simulation_of([Person((Person.MEAN_RADIUS - 5, 300))])
    simulation.step()
    assert sum(map(sum, simulation.heatmap.cells)) > 0

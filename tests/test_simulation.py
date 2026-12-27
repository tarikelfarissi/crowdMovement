"""People leave as they cross a door; their contacts heat the heatmap."""

import pytest

from crowdmovement.contact import ignore
from crowdmovement.geometry import convex_polygon
from crowdmovement.heatmap import Heatmap
from crowdmovement.layout import Layout
from crowdmovement.person import Person
from crowdmovement.presets import PRESETS
from crowdmovement.simulation import Simulation

LAYOUT = PRESETS["central-obstacle"]


def simulation_of(people: list[Person], layout: Layout = LAYOUT) -> Simulation:
    return Simulation(layout, people)


def test_a_step_returns_the_people_who_crossed_a_door_and_keeps_the_others() -> None:
    just_inside = complex(LAYOUT.width / 2, LAYOUT.height - 0.01)
    crossing = Person(just_inside, velocity=complex(0, 0.02 / Simulation.DT))
    far_away = Person(1 + 1j)
    simulation = simulation_of([crossing, far_away])
    assert simulation.step(ignore) == [crossing]
    assert simulation.people == [far_away]


CLOSED = Layout.of(convex_polygon([(0, 0), (0, 6), (10, 6), (10, 0)]), [])


def run_until_over(simulation: Simulation) -> Simulation:
    while not simulation.is_over:
        simulation.step(ignore)
    return simulation


def test_a_run_where_nobody_leaves_ends_with_them_inside() -> None:
    simulation = run_until_over(simulation_of([Person(5 + 3j)], CLOSED))
    assert len(simulation.people) == 1
    assert simulation.steps * Simulation.DT > simulation.stall_time


def test_a_lone_walker_leaves_after_the_walk_and_the_time_to_get_going() -> None:
    room = PRESETS["empty-room"]
    start_y = 2
    simulation = simulation_of([Person(complex(room.width / 2, start_y))], room)
    simulation.run(ignore)
    walk = (room.height - start_y) / Person.SPEED_MEAN
    assert simulation.last_exit == pytest.approx(walk + Person.RELAXATION_TIME, abs=0.05)


def test_a_body_against_a_wall_heats_the_heatmap() -> None:
    simulation = simulation_of([Person(complex(Person.RADIUS_MEAN - 0.05, 3))])
    heatmap = Heatmap.empty(LAYOUT.width, LAYOUT.height)
    simulation.step(heatmap.record)
    assert sum(map(sum, heatmap.cells)) > 0

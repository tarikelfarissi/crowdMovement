"""Drawing works on any surface, without opening a window."""

import pygame

import crowdmovement.render as render
from crowdmovement.geometry import convex_polygon
from crowdmovement.heatmap import Heatmap
from crowdmovement.layout import Layout
from crowdmovement.person import Person
from crowdmovement.presets import PRESETS
from crowdmovement.render import Color
from crowdmovement.simulation import Simulation
from crowdmovement.view import View

LAYOUT = PRESETS["central-obstacle"]


def empty_heatmap() -> Heatmap:
    return Heatmap.empty(LAYOUT.width, LAYOUT.height)


def simulation_of(people: list[Person]) -> Simulation:
    return Simulation(LAYOUT, people)


def pixel(surface: pygame.Surface, point: complex, layout: Layout = LAYOUT) -> Color:
    x, y = View.fit(surface.get_size(), (layout.width, layout.height)).to_pixels(point)
    found = surface.get_at((int(x), int(y)))
    return Color(found.r, found.g, found.b)


def frame(simulation: Simulation, heatmap: Heatmap, crowd_size: int = 100) -> pygame.Surface:
    surface = pygame.Surface((1920, 1080))
    render.draw_frame(surface, simulation, heatmap, crowd_size)
    return surface


def test_the_walls_are_closed_except_at_the_exit() -> None:
    surface = frame(simulation_of([]), empty_heatmap())
    width, height = LAYOUT.width, LAYOUT.height
    door_x = LAYOUT.doors[0].start.real

    assert pixel(surface, complex(width / 2, 0)) == render.BLACK
    assert pixel(surface, complex(0, height / 2)) == render.BLACK
    assert pixel(surface, complex(width, height / 2)) == render.BLACK
    assert pixel(surface, complex(door_x / 2, height)) == render.BLACK
    assert pixel(surface, complex(width / 2, height)) == render.WHITE


def test_draws_the_walls_of_the_simulation_room() -> None:
    hall = Layout.of(convex_polygon([(0, 0), (0, 3), (4, 3), (4, 0)]), [])
    surface = frame(Simulation(hall, []), Heatmap.empty(hall.width, hall.height))
    assert pixel(surface, 2 + 0j, hall) == render.BLACK
    assert pixel(surface, 4 + 1.5j, hall) == render.BLACK


def test_draws_a_person_at_their_position_and_size() -> None:
    person = Person(5 + 3j)
    surface = frame(simulation_of([person]), empty_heatmap())

    position = person.position
    assert pixel(surface, position) != render.WHITE
    assert pixel(surface, position + 0.9 * person.radius) != render.WHITE
    assert pixel(surface, position + 1.5 * person.radius) == render.WHITE


def test_people_redden_with_stress_up_to_full_red() -> None:
    calm, pressed, crushed = 2 + 3j, 4 + 3j, 6 + 3j
    people = [
        Person(calm),
        Person(pressed, stress=render.FULL_STRESS / 2),
        Person(crushed, stress=render.FULL_STRESS * 2),
    ]
    surface = frame(simulation_of(people), empty_heatmap())
    assert pixel(surface, calm) == render.GREY
    assert render.GREY.red < pixel(surface, pressed).red < render.DARK_RED.red
    assert pixel(surface, crushed) == render.DARK_RED


def test_full_red_takes_twice_the_stress_in_a_crowd_four_times_bigger() -> None:
    person = Person(4 + 3j, stress=render.FULL_STRESS)
    surface = frame(simulation_of([person]), empty_heatmap(), crowd_size=400)
    halfway = Color(150, 50, 50)
    assert pixel(surface, person.position) == halfway


def test_a_small_crowd_reddens_like_100_people() -> None:
    person = Person(4 + 3j, stress=render.FULL_STRESS / 2)
    simulation = simulation_of([person])
    small = frame(simulation, empty_heatmap(), crowd_size=10)
    hundred = frame(simulation, empty_heatmap(), crowd_size=100)
    assert pixel(small, person.position) == pixel(hundred, person.position)


HOTTEST, WEAKER, EMPTY = 1.62 + 1.12j, 3.12 + 1.12j, 2.37 + 1.12j


def two_hot_cells() -> Heatmap:
    heatmap = empty_heatmap()
    heatmap.record(HOTTEST, 100 + 0j, Simulation.DT)
    heatmap.record(WEAKER, 25 + 0j, Simulation.DT)
    return heatmap


def test_the_hottest_cell_is_fully_red() -> None:
    surface = frame(simulation_of([]), two_hot_cells())
    assert pixel(surface, HOTTEST) == Color(255, 0, 0)


def test_a_weaker_cell_is_lighter() -> None:
    surface = frame(simulation_of([]), two_hot_cells())
    assert pixel(surface, HOTTEST).green < pixel(surface, WEAKER).green < 255


def test_an_empty_cell_leaves_the_room_white() -> None:
    surface = frame(simulation_of([]), two_hot_cells())
    assert pixel(surface, EMPTY) == render.WHITE


def test_the_heatmap_stays_inside_the_room() -> None:
    # The last row overhangs the bottom wall: the hall height isn't a whole number of cells
    hall = Layout.of(convex_polygon([(0, 0), (0, 3.1), (4, 3.1), (4, 0)]), [])
    heatmap = Heatmap.empty(hall.width, hall.height)
    heatmap.record(complex(3, hall.height - 0.02), 100 + 0j, Simulation.DT)
    surface = frame(Simulation(hall, []), heatmap)
    assert pixel(surface, complex(3.05, hall.height - 0.05), hall) == Color(255, 0, 0)
    below_the_wall = complex(3.05, hall.height + 2 * render.WALL_THICKNESS)
    assert pixel(surface, below_the_wall, hall) == render.WHITE


def test_the_heatmap_is_hidden_while_anyone_is_inside() -> None:
    surface = frame(simulation_of([Person(7 + 4j)]), two_hot_cells())
    assert pixel(surface, HOTTEST) == render.WHITE


def test_the_walls_stay_over_the_heatmap() -> None:
    hot_everywhere = Heatmap([[1.0] * len(column) for column in empty_heatmap().cells])
    surface = frame(simulation_of([]), hot_everywhere)
    assert pixel(surface, complex(LAYOUT.width / 2, 0)) == render.BLACK

"""Drawing works on any surface, without opening a window."""

import random

import pygame

import crowdmovement.render as render
import crowdmovement.simulation as sim
from crowdmovement import parameters as params
from crowdmovement.geometry import Vec
from crowdmovement.view import View


def pixel(surface: pygame.Surface, point: Vec) -> tuple[int, int, int]:
    x, y = View.fit(surface.get_size()).to_screen(point)
    r, g, b, _ = surface.get_at((int(x), int(y)))
    return (r, g, b)


def test_the_walls_are_closed_except_at_the_exit() -> None:
    surface = pygame.Surface((1920, 1080))
    width, height = params.room_width, params.room_height
    render.draw_room(surface)

    assert pixel(surface, (width / 2, 0)) == render.black
    assert pixel(surface, (0, height / 2)) == render.black
    assert pixel(surface, (width, height / 2)) == render.black
    assert pixel(surface, ((width - params.exit_width) / 4, height)) == render.black
    assert pixel(surface, (width / 2, height)) == render.white


def test_draws_room_and_people_on_an_offscreen_surface() -> None:
    surface = pygame.Surface((1920, 1080))
    random.seed(0)
    person = sim.place_people()[0]

    render.draw_room(surface)
    render.draw_people(surface, [person])

    assert surface.get_at((0, 0))[:3] == render.white
    assert pixel(surface, person.position) == render.stress_color(person.stress)

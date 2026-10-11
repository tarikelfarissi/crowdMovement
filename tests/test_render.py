"""Drawing works on any surface, without opening a window."""

import random

import pygame

import crowdmovement.render as render
import crowdmovement.simulation as sim
from crowdmovement import parameters as params


def test_to_screen_centers_the_room_on_the_screen() -> None:
    left, top = render.to_screen((0, 0))
    right, bottom = render.to_screen((params.room_width, params.room_height))
    assert abs(left - (render.screen_width - right)) <= 1
    assert abs(top - (render.screen_height - bottom)) <= 1


def test_to_screen_keeps_the_room_proportions() -> None:
    x0, y0 = render.to_screen((0, 0))
    x1, y1 = render.to_screen((params.room_width, params.room_width))
    assert x1 - x0 == y1 - y0


def test_draws_room_and_people_on_an_offscreen_surface() -> None:
    surface = pygame.Surface((render.screen_width, render.screen_height))
    random.seed(0)
    person = sim.place_people()[0]

    render.draw_room(surface)
    render.draw_people(surface, [person])

    assert surface.get_at((0, 0))[:3] == render.white
    assert surface.get_at(render.to_screen(person.position))[:3] == render.stress_color(
        person.stress
    )

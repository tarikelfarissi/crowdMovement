"""Drawing works on any surface, without opening a window."""

import random

import pygame

import crowdmovement.render as render
import crowdmovement.simulation as sim
from crowdmovement import parameters as params


def test_to_screen_maps_the_room_onto_the_middle_of_the_screen() -> None:
    width, height = render.screen_width, render.screen_height
    assert render.to_screen((0, 0)) == (width // 8, height // 8)
    assert render.to_screen((params.room_width, params.room_height)) == (
        width - width // 8,
        height - height // 8,
    )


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

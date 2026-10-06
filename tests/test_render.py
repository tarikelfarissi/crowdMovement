"""Drawing works on any surface, without opening a window."""

import random

import pygame

import crowdmovement.simulation as sim


def test_draws_room_and_people_on_an_offscreen_surface() -> None:
    surface = pygame.Surface((sim.screen_width, sim.screen_height))
    random.seed(0)
    person = sim.place_people()[0]

    sim.draw_room(surface)
    sim.draw_people(surface, [person])

    x, y = person.position
    center = (
        int(x * sim.screen_width * 6 / 8 / sim.room_width + sim.screen_width / 8),
        int(y * (sim.screen_height * 6 / 8) / sim.room_height + sim.screen_height / 8),
    )
    assert surface.get_at((0, 0))[:3] == sim.white
    assert surface.get_at(center)[:3] == sim.stress_color(person.stress)

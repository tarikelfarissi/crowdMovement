import pygame

from crowdmovement import parameters as params
from crowdmovement.heatmap import new_heatmap, record_contacts
from crowdmovement.placement import place_people
from crowdmovement.render import draw_people, draw_room
from crowdmovement.simulation import Simulation

window_size = (1920, 1080)
fps = int(1 / params.dt)


def game_loop() -> tuple[Simulation, list[list[float]]]:
    pygame.init()
    window = pygame.display.set_mode(window_size, pygame.RESIZABLE)
    pygame.display.set_caption("Simulation")
    clock = pygame.time.Clock()
    simulation = Simulation(place_people())
    if len(simulation.people) < params.people_count:
        print(f"Placed only {len(simulation.people)} of {params.people_count} people")
    heatmap = new_heatmap()
    while not simulation.is_over:
        if any(event.type == pygame.QUIT for event in pygame.event.get()):
            break
        draw_room(window)
        draw_people(window, simulation.people)
        record_contacts(heatmap, simulation.step())
        pygame.display.update()
        clock.tick(fps)
    pygame.quit()
    return simulation, heatmap


def main() -> None:
    game_loop()


if __name__ == "__main__":
    main()

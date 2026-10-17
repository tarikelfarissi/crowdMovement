import pygame

from crowdmovement import parameters as params
from crowdmovement.presets import PRESETS
from crowdmovement.render import draw_frame
from crowdmovement.simulation import Simulation

fps = int(1 / params.dt)
crowd_size = 100


def main() -> None:
    pygame.init()
    window = pygame.display.set_mode((0, 0), pygame.RESIZABLE)
    pygame.display.set_caption("crowdMovement")
    clock = pygame.time.Clock()
    simulation = Simulation.start(PRESETS["central-obstacle"], crowd_size)
    if len(simulation.people) < crowd_size:
        print(f"Placed only {len(simulation.people)} of {crowd_size} people")
    while not any(event.type == pygame.QUIT for event in pygame.event.get()):
        draw_frame(window, simulation)
        if not simulation.is_over:
            simulation.step()
        pygame.display.update()
        clock.tick(fps)
    elapsed = simulation.steps * params.dt
    if simulation.people:
        print(f"{len(simulation.people)} people still inside after {elapsed:g} s")
    else:
        print(f"Evacuation time: {elapsed:g} s")
    pygame.quit()


if __name__ == "__main__":
    main()

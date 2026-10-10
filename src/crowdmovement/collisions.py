from crowdmovement.geometry import norm
from crowdmovement.parameters import exit_width, room_height, room_width
from crowdmovement.simulation import Contact

cell_size = 5  # collision grid cell side (cm)


def new_collision_grid() -> list[list[float]]:
    return [
        [0.0 for _ in range((room_height + 2 * exit_width) // cell_size)]
        for _ in range(room_width // cell_size)
    ]


def record_collisions(collision_grid: list[list[float]], contacts: list[Contact]) -> None:
    for contact in contacts:
        x, y = contact.point
        collision_grid[int(x / cell_size)][int(y / cell_size)] += norm(contact.force)

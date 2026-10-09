from crowdmovement.simulation import Contact, exit_width, room_height, room_width

cell_size = 5  # collision grid cell side (cm)


def new_collision_grid() -> list[list[int]]:
    return [
        [0 for _ in range((room_height + 2 * exit_width) // cell_size)]
        for _ in range(room_width // cell_size)
    ]


def record_collisions(collision_grid: list[list[int]], contacts: list[Contact]) -> None:
    for contact in contacts:
        x, y = contact.point
        collision_grid[int(x / cell_size)][int(y / cell_size)] += 1

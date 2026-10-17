"""Ready-made layouts, by name."""

from crowdmovement.geometry import convex_polygon
from crowdmovement.layout import Layout


def _central_obstacle() -> Layout:
    width = 1000
    height = int(width / 1920 * 1080)
    exit_width = height // 2
    room = convex_polygon(
        [
            (0, 0),
            (0, height),
            (width / 2 - exit_width / 2, height),
            (width / 2 + exit_width / 2, height),
            (width, height),
            (width, 0),
        ]
    )
    obstacle_width = 200
    obstacle_height = 140
    obstacle_x = width / 2 - obstacle_width / 2
    obstacle_y = 140
    obstacle = convex_polygon(
        [
            (obstacle_x, obstacle_y),
            (obstacle_x + obstacle_width, obstacle_y),
            (obstacle_x + obstacle_width, obstacle_y + obstacle_height),
            (obstacle_x, obstacle_y + obstacle_height),
        ]
    )
    return Layout.of(room, [obstacle])


def _empty_room() -> Layout:
    side = 800
    door_width = 200
    room = convex_polygon(
        [
            (0, 0),
            (0, side),
            (side / 2 - door_width / 2, side),
            (side / 2 + door_width / 2, side),
            (side, side),
            (side, 0),
        ]
    )
    return Layout.of(room, [])


def _bottleneck() -> Layout:
    width = 1200
    height = 500
    door_width = 90
    room = convex_polygon(
        [
            (0, 0),
            (0, height),
            (width / 2 - door_width / 2, height),
            (width / 2 + door_width / 2, height),
            (width, height),
            (width, 0),
        ]
    )
    return Layout.of(room, [])


PRESETS: dict[str, Layout] = {
    "central-obstacle": _central_obstacle(),
    "empty-room": _empty_room(),
    "bottleneck": _bottleneck(),
}

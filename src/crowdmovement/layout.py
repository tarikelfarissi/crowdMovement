"""Scenario geometry: the room, its doors and the obstacles."""

from dataclasses import dataclass
from typing import Self

from crowdmovement.geometry import (
    Edge,
    Polygon,
    bounding_box,
    convex_polygon,
    scale,
    sub,
    translate,
)


@dataclass(frozen=True)
class Layout:
    """A room and its obstacles, with their bounding box starting at the origin."""

    room: Polygon
    obstacles: list[Polygon]
    doors: list[Edge]
    width: float
    height: float

    @classmethod
    def of(cls, room: Polygon, obstacles: list[Polygon]) -> Self:
        """Move the room and its obstacles, drawn anywhere, to the origin."""
        min_corner, max_corner = bounding_box([room, *obstacles])
        shift = scale(-1, min_corner)
        shifted_room = translate(room, shift)
        shifted_obstacles = [translate(obstacle, shift) for obstacle in obstacles]
        doors = [door for polygon in (shifted_room, *shifted_obstacles) for door in polygon.doors]
        width, height = sub(max_corner, min_corner)
        return cls(shifted_room, shifted_obstacles, doors, width, height)


_drawn_width = 1000
_drawn_height = int(_drawn_width / 1920 * 1080)

exit_width = _drawn_height // 2
central_obstacle = Layout.of(
    convex_polygon(
        [
            (0, 0),
            (0, _drawn_height),
            (_drawn_width / 2 - exit_width / 2, _drawn_height),
            (_drawn_width / 2 + exit_width / 2, _drawn_height),
            (_drawn_width, _drawn_height),
            (_drawn_width, 0),
        ]
    ),
    [convex_polygon([(400, 140), (600, 140), (600, 280), (400, 280)])],
)

room = central_obstacle.room
obstacles = central_obstacle.obstacles
doors = central_obstacle.doors
room_width = central_obstacle.width
room_height = central_obstacle.height

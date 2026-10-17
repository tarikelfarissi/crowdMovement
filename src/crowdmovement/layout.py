"""Scenario geometry: the room, its doors and the obstacles."""

from crowdmovement.geometry import (
    Edge,
    Polygon,
    bounding_box,
    convex_polygon,
    scale,
    sub,
    translate,
)

_drawn_width = 1000
_drawn_height = int(_drawn_width / 1920 * 1080)

exit_width = _drawn_height // 2
_drawn_room: Polygon = convex_polygon(
    [
        (0, 0),
        (0, _drawn_height),
        (_drawn_width / 2 - exit_width / 2, _drawn_height),
        (_drawn_width / 2 + exit_width / 2, _drawn_height),
        (_drawn_width, _drawn_height),
        (_drawn_width, 0),
    ]
)
_drawn_obstacles: list[Polygon] = [convex_polygon([(400, 140), (600, 140), (600, 280), (400, 280)])]

_min_corner, _max_corner = bounding_box([_drawn_room, *_drawn_obstacles])
_shift = scale(-1, _min_corner)
room: Polygon = translate(_drawn_room, _shift)
obstacles: list[Polygon] = [translate(obstacle, _shift) for obstacle in _drawn_obstacles]
room_width, room_height = sub(_max_corner, _min_corner)
doors: list[Edge] = [door for polygon in (room, *obstacles) for door in polygon.doors]

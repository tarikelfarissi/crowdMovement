"""Scenario geometry: the room, its doors and the obstacles."""

from dataclasses import dataclass
from typing import Self

from crowdmovement.geometry import (
    Edge,
    Polygon,
    bounding_box,
    scale,
    signed_area,
    sub,
    translate,
)


@dataclass(frozen=True)
class Layout:
    """A room and its obstacles, with their bounding box starting at the origin."""

    room: Polygon
    obstacles: list[Polygon]
    polygons: list[Polygon]
    doors: list[Edge]
    width: float
    height: float

    @classmethod
    def of(cls, room: Polygon, obstacles: list[Polygon]) -> Self:
        """Move the room and its obstacles, drawn anywhere, to the origin.

        Raises ValueError unless the room is listed clockwise and the obstacles counter-clockwise.
        """
        if signed_area(room) > 0:
            raise ValueError("Room must be listed clockwise")
        if any(signed_area(obstacle) < 0 for obstacle in obstacles):
            raise ValueError("Obstacles must be listed counter-clockwise")
        min_corner, max_corner = bounding_box([room, *obstacles])
        shift = scale(-1, min_corner)
        shifted_room = translate(room, shift)
        shifted_obstacles = [translate(obstacle, shift) for obstacle in obstacles]
        polygons = [shifted_room, *shifted_obstacles]
        doors = [door for polygon in polygons for door in polygon.doors]
        width, height = sub(max_corner, min_corner)
        return cls(shifted_room, shifted_obstacles, polygons, doors, width, height)


def closed(layout: Layout) -> Layout:
    """The layout with its doors walled up."""
    return Layout.of(_wall_up(layout.room), [_wall_up(obstacle) for obstacle in layout.obstacles])


def _wall_up(polygon: Polygon) -> Polygon:
    return Polygon(walls=[*polygon.walls, *polygon.doors], doors=[])

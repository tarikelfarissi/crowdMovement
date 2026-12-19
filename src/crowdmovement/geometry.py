from dataclasses import dataclass, replace
from typing import Self

TOLERANCE = 1e-9  # m


@dataclass(frozen=True)
class Edge:
    """Oriented segment with its unit normal on the right: outward for a counter-clockwise ring.

    A vector from start, divided by direction, has its distance along the edge as real part
    and its distance to the left of the edge as imaginary part.
    """

    start: complex
    direction: complex  # unit
    length: float
    normal: complex
    is_door: bool

    @classmethod
    def between(cls, start: complex, end: complex, is_door: bool = False) -> Self:
        span = end - start
        length = abs(span)
        direction = span / length
        return cls(start, direction, length, -1j * direction, is_door)


@dataclass(frozen=True)
class Polygon:
    """Convex ring; an edge between two aligned vertices is a door, left open."""

    edges: list[Edge]  # in order around the ring
    walls: list[Edge]
    doors: list[Edge]

    @classmethod
    def of(cls, edges: list[Edge]) -> Self:
        """The ring of these edges, listed in order, with its walls and its doors picked out."""
        walls = [edge for edge in edges if not edge.is_door]
        doors = [edge for edge in edges if edge.is_door]
        return cls(edges, walls, doors)


def cross(a: complex, b: complex) -> float:
    return a.real * b.imag - a.imag * b.real


def signed_distance(pt: complex, edge: Edge) -> float:
    """Distance to the edge's line, positive on the normal's side."""
    return -((pt - edge.start) / edge.direction).imag


def closest_point(pt: complex, edge: Edge, inset: float = 0.0) -> complex:
    """Closest point of the edge, kept at least inset away from its vertices.

    The edge must be longer than twice the inset.
    """
    along = ((pt - edge.start) / edge.direction).real
    along = min(edge.length - inset, max(inset, along))
    return edge.start + along * edge.direction


def distance(pt: complex, edge: Edge) -> float:
    """Distance to the closest point of the edge."""
    local = (pt - edge.start) / edge.direction
    return abs(local - min(edge.length, max(0.0, local.real)))


def nearest_edge(pt: complex, edges: list[Edge]) -> Edge:
    """The edge with the closest point to pt."""
    return min(edges, key=lambda edge: distance(pt, edge))


def convex_polygon(vertices: list[tuple[float, float]]) -> Polygon:
    """Build a polygon from its vertices, listed as (x, y) with the people on the right of each edge.

    A room is listed clockwise and an obstacle counter-clockwise, so every normal points
    toward the people. Right and clockwise are meant with y pointing up; the window draws
    y pointing down. Two consecutive aligned vertices mark a door: the edge between them
    is left open. Raises ValueError for a concave or flat ring, a zero-length edge, or an
    aligned vertex that does not belong to a door.
    """
    n = len(vertices)
    points = [complex(x, y) for x, y in vertices]
    edges = list(zip(points, points[1:] + points[:1], strict=True))
    lengths = [abs(b - a) for a, b in edges]
    if min(lengths) <= TOLERANCE:
        raise ValueError("Polygon has a zero-length edge")
    # turns[v] is at vertex v, between edges[v - 1] and edges[v]
    turns = [
        cross(b - a, c - b) for (a, b), (_, c) in zip(edges[-1:] + edges[:-1], edges, strict=True)
    ]
    straight = [abs(turn) <= TOLERANCE for turn in turns]
    corners = [turn for turn, flat in zip(turns, straight, strict=True) if not flat]
    if not corners:
        raise ValueError("Polygon must have corners")
    if any(turn < 0 for turn in corners) and any(turn > 0 for turn in corners):
        raise ValueError("Polygon must be convex")
    # Aligned vertices pair up along the ring from a corner; each pair spans a door
    is_door = [False] * n
    first_corner = straight.index(False)
    for k in range(n):
        e = (first_corner + k) % n
        is_door[e] = straight[e] and straight[(e + 1) % n] and not is_door[e - 1]
    if any(flat and not (is_door[v - 1] or is_door[v]) for v, flat in enumerate(straight)):
        raise ValueError("Aligned vertices must pair into doors")
    return Polygon.of(
        [Edge.between(a, b, door) for (a, b), door in zip(edges, is_door, strict=True)]
    )


def bounding_box(polygons: list[Polygon]) -> tuple[complex, complex]:
    """Smallest axis-aligned box holding the polygons, as its min and max corners."""
    corners = [edge.start for polygon in polygons for edge in polygon.edges]
    xs = [corner.real for corner in corners]
    ys = [corner.imag for corner in corners]
    return complex(min(xs), min(ys)), complex(max(xs), max(ys))


def translate(polygon: Polygon, offset: complex) -> Polygon:
    """The same polygon moved by the offset."""
    return Polygon.of([replace(edge, start=edge.start + offset) for edge in polygon.edges])


def signed_area(polygon: Polygon) -> float:
    """Area of the ring, positive when it is listed counter-clockwise."""
    return sum(edge.length * cross(edge.start, edge.direction) for edge in polygon.edges) / 2


def area(polygon: Polygon) -> float:
    """Area of the ring, whatever its orientation."""
    return abs(signed_area(polygon))


def is_point_in_polygon(pt: complex, polygon: Polygon) -> bool:
    """Left of or on every wall of a counter-clockwise ring."""
    return all(signed_distance(pt, wall) <= 0 for wall in polygon.walls)

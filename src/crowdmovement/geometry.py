from cmath import phase
from dataclasses import dataclass
from math import cos, sin, sqrt
from typing import Self

# TODO replace Vec and helpers with complex lib
type Vec = tuple[float, float]
type Segment = tuple[Vec, Vec]

TOLERANCE = 1e-9  # cm


@dataclass(frozen=True)
class Edge:
    """Oriented segment with its unit normal on the right: outward for a counter-clockwise ring."""

    start: Vec
    end: Vec
    normal: Vec
    offset: float

    @classmethod
    def between(cls, start: Vec, end: Vec) -> Self:
        d_x, d_y = sub(end, start)
        normal = scale(1 / distance(start, end), (d_y, -d_x))
        return cls(start, end, normal, dot(normal, start))


@dataclass(frozen=True)
class Polygon:
    """Convex ring; an edge between two aligned vertices is a door, left open."""

    walls: list[Edge]
    doors: list[Edge]


def norm(a: Vec) -> float:
    x, y = a
    return sqrt(x**2 + y**2)


def distance(a: Vec, b: Vec) -> float:
    return norm(sub(a, b))


def dot(a: Vec, b: Vec) -> float:
    a_x, a_y = a
    b_x, b_y = b
    return b_x * a_x + a_y * b_y


# Cross product: 3D inputs, returns the x and y components
def cross_xy(a_3d: tuple[float, float, float], b_3d: tuple[float, float, float]) -> Vec:
    a_x, a_y, a_z = a_3d
    b_x, b_y, b_z = b_3d
    return (a_y * b_z - b_y * a_z, a_z * b_x - b_z * a_x)


def add(a: Vec, b: Vec) -> Vec:
    a_x, a_y = a
    b_x, b_y = b
    return (a_x + b_x, a_y + b_y)


# Angle between the horizontal axis and the segment
def angle(seg: Segment) -> float:
    (a_x, a_y), (b_x, b_y) = seg
    return phase(complex(b_x - a_x, b_y - a_y))


def sub(a: Vec, b: Vec) -> Vec:
    return add(a, scale(-1, b))


def scale(k: float, a: Vec) -> Vec:
    x, y = a
    return (k * x, k * y)


def segment_length(seg: Segment) -> float:
    (a_x, a_y), (b_x, b_y) = seg
    return distance((a_x, a_y), (b_x, b_y))


# Signed distance from seg[0] to the projection of pt onto the segment's line
def project_scalar(pt: Vec, seg: Segment) -> float:
    theta = angle(seg)
    direction = (cos(theta), sin(theta))
    offset = sub(pt, seg[0])
    return dot(direction, offset)


def project_point(pt: Vec, seg: Segment) -> Vec:
    theta = angle(seg)
    direction = (cos(theta), sin(theta))
    offset = sub(pt, seg[0])
    return add(seg[0], scale(dot(direction, offset), direction))


def distance_to_line(pt: Vec, seg: Segment) -> float:
    return norm(sub(pt, project_point(pt, seg)))


def reflect(pt: Vec, seg: Segment) -> Vec:
    projection = project_point(pt, seg)
    residual = sub(pt, projection)
    return add(scale(-1, residual), projection)


def normal_vector(seg: Segment) -> Vec:
    theta = angle(seg)
    return cross_xy((0, 0, 1), (cos(theta), sin(theta), 0))  # normal direction


def cross(a: Vec, b: Vec) -> float:
    a_x, a_y = a
    b_x, b_y = b
    return a_x * b_y - a_y * b_x


def signed_distance(pt: Vec, edge: Edge) -> float:
    """Distance to the edge's line, positive on the normal's side."""
    return dot(pt, edge.normal) - edge.offset


def closest_point(pt: Vec, edge: Edge) -> Vec:
    """Closest point of the edge: one of its vertices when the projection falls outside it."""
    span = sub(edge.end, edge.start)
    along = dot(sub(pt, edge.start), span) / dot(span, span)
    if along <= 0:
        return edge.start
    if along >= 1:
        return edge.end
    return add(edge.start, scale(along, span))


def closest_point_inset(pt: Vec, edge: Edge, inset: float) -> Vec:
    """Closest point of the edge kept at least inset away from its vertices.

    The edge must be longer than twice the inset.
    """
    span = sub(edge.end, edge.start)
    length = norm(span)
    along = dot(sub(pt, edge.start), span) / (length * length)
    along = min(1 - inset / length, max(inset / length, along))
    return add(edge.start, scale(along, span))


def convex_polygon(vertices: list[Vec]) -> Polygon:
    """Build a polygon from its vertices, listed with the people on the right of each edge.

    A room is listed clockwise and an obstacle counter-clockwise, so every normal points
    toward the people. Two consecutive aligned vertices mark a door: the edge between them
    is left open. Raises ValueError for a concave or flat ring, a zero-length edge, or an
    aligned vertex that does not belong to a door.
    """
    n = len(vertices)
    edges = list(zip(vertices, vertices[1:] + vertices[:1], strict=True))
    lengths = [distance(a, b) for a, b in edges]
    if min(lengths) <= TOLERANCE:
        raise ValueError("Polygon has a zero-length edge")
    # turns[v] is at vertex v, between edges[v - 1] and edges[v]
    turns = [
        cross(sub(b, a), sub(c, b))
        for (a, b), (_, c) in zip(edges[-1:] + edges[:-1], edges, strict=True)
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
    return Polygon(
        walls=[Edge.between(a, b) for (a, b), door in zip(edges, is_door, strict=True) if not door],
        doors=[Edge.between(a, b) for (a, b), door in zip(edges, is_door, strict=True) if door],
    )


def is_point_in_polygon(pt: Vec, polygon: Polygon) -> bool:
    """Left of or on every wall of a counter-clockwise ring."""
    return all(signed_distance(pt, wall) <= 0 for wall in polygon.walls)

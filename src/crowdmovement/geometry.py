from cmath import phase
from math import cos, sin, sqrt

# TODO replace Vec and helpers with complex lib
type Vec = tuple[float, float]
type Segment = tuple[Vec, Vec]
type Polygon = list[Segment]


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


def convex_polygon(vertices: list[Vec]) -> Polygon:
    """Edges of a convex, counter-clockwise ring."""
    edges = list(zip(vertices, vertices[1:] + vertices[:1], strict=True))
    turns = [
        cross(sub(b, a), sub(c, b))
        for (a, b), (_, c) in zip(edges, edges[1:] + edges[:1], strict=True)
    ]
    if all(turn < 0 for turn in turns):
        raise ValueError("Polygon must be counter-clockwise")
    if any(turn <= 0 for turn in turns):
        raise ValueError("Polygon must be convex")
    return edges


def is_point_in_polygon(pt: Vec, polygon: Polygon) -> bool:
    """Left of or on every edge of a counter-clockwise ring."""
    return all(cross(sub(b, a), sub(pt, a)) >= 0 for a, b in polygon)

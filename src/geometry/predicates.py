from geometry.point import Point
from geometry.segment import Segment

def sign_of_vector_product(a: Point, b: Point, c: Point) -> int:
    prod = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)
    if prod > 0:
        return 1
    elif prod < 0:
        return -1
    return 0

def signed_area(vertices: tuple[Point, ...]) -> float:
    area = 0.0
    for i in range(len(vertices)):
        area+=vertices[i-1].x * vertices[i].y - vertices[i].x * vertices[i-1].y
    return area/2

def compare_in_status(s1: Segment, s2: Segment, at_x: float) -> int:
    y1 = _status_y(s1, at_x)
    y2 = _status_y(s2, at_x)
    if y1 != y2:
        return -1 if y1 < y2 else 1
    return _compare_at_touch(s1, s2, at_x, y1)

def _status_y(s: Segment, at_x: float) -> float:
    if s.start.x == s.end.x:
        return min(s.start.y, s.end.y)
    return s.y_at(at_x)

def compare_direction(origin: Point, a: Point, b: Point) -> int:
    orient = sign_of_vector_product(origin, a, b)
    if orient > 0:
        return -1
    if orient < 0:
        return 1
    return 0

def _compare_at_touch(s1: Segment, s2: Segment, at_x: float, at_y: float) -> int:
    return compare_direction(Point(at_x, at_y), _right_end(s1), _right_end(s2))

def _right_end(s: Segment) -> Point:
    return s.end if s.start < s.end else s.start

def segments_intersect(s1: Segment, s2: Segment) -> Point | None:
    eps=1e-9
    r = (s1.end.x - s1.start.x, s1.end.y - s1.start.y)
    s = (s2.end.x - s2.start.x, s2.end.y - s2.start.y)
    
    denom = r[0] * s[1] - r[1] * s[0]

    qp = (s2.start.x - s1.start.x, s2.start.y - s1.start.y)
    num_t = qp[0] * s[1] - qp[1] * s[0]
    num_u = qp[0] * r[1] - qp[1] * r[0]

    if abs(denom) <= eps:
        return None

    t = num_t / denom
    u = num_u / denom

    if -eps <= t <= 1 + eps and -eps <= u <= 1 + eps:
        return Point(s1.start.x + t * r[0], s1.start.y + t * r[1])
    return None 
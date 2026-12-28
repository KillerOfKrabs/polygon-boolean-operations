from point import Point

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
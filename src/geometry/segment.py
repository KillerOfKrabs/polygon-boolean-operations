from geometry.point import Point

class Segment:
    def __init__(self, point1 : Point, point2 : Point) -> None:
        self.segment = (point1, point2)
                
    @property
    def start(self) -> Point:
        return self.segment[0]

    @property
    def end(self) -> Point:
        return self.segment[1]
    
    def y_at(self, x: float) -> float:
        if self.start.x == self.end.x:
            raise ValueError("y_at(x) nie jest określone dla pionowego odcinka.")
        if not min(self.start.x, self.end.x) <= x <= max(self.start.x, self.end.x):
            raise ValueError("x musi należeć do zakresu współrzędnych odcinka.")

        return self.start.y + (x - self.start.x) * (
            (self.end.y - self.start.y) / (self.end.x - self.start.x)
        )
    
    def __repr__(self):
        return f"({self.segment[0]} -> {self.segment[1]})"
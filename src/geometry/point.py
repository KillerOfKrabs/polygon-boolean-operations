class Point:
    def __init__(self, x_coord: float, y_coord: float) -> None:
        self.x: float = x_coord
        self.y: float = y_coord
    
    def __eq__(self, other):
        if not isinstance(other, Point):
            return NotImplemented
        return self.x == other.x and self.y == other.y
    
    def __lt__(self, other):
        if not isinstance(other, Point):
            return NotImplemented
        return (self.x, self.y) < (other.x, other.y)

    def __repr__(self):
        return f"({self.x}; {self.y})"
    
    def __hash__(self):
        return hash((self.x, self.y))
from point import Point

class Segment:
    def __init__(self, point1 : Point, point2 : Point) -> None:
        self.segment = (point1, point2)
        
                
    @property
    def start(self) -> Point:
        return self.segment[0]

    @property
    def end(self) -> Point:
        return self.segment[1]
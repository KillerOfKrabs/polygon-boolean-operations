from geometry.point import Point
from geometry.segment import Segment
import geometry.predicates as predicates

class Polygon:
    def __init__(self, vertices: list[Point]) -> None:
        vertices = self.check_geometry(vertices)
        vertices = vertices[::-1] if predicates.signed_area(tuple(vertices)) <0 else vertices
        self.vertices = tuple(vertices)
        self.edges = tuple(self.create_edges(vertices))
        
    def check_geometry(self, vertices: list[Point]):
        self.check(vertices)
        correct_vertices: list[Point] = [vertices[0]]
        for i in range(1, len(vertices)):
            if not vertices[i] == vertices[i-1]:
               correct_vertices.append(vertices[i]) 
        if correct_vertices[0]==correct_vertices[-1]:
            correct_vertices.pop(-1)
        self.check(correct_vertices)        
        return correct_vertices
    
    def check(self, vertices):
        if len(vertices) < 3:
            raise ValueError("Wielokąt musi mieć co najmniej 3 wierzchołki.")
                        
        if not all(isinstance(vertex, Point) for vertex in vertices):
            raise TypeError("Każdy wierzchołek musi być obiektem Point.")
                
    
    def create_edges(self, vertices):
        edges : list[Segment] = []
        for i in range(len(vertices)):
            new_segment = Segment(vertices[i], vertices[i-1])
            edges.append(new_segment)
        return edges
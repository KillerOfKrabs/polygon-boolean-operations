from geometry.point import Point
from geometry.segment import Segment

EPS = 1e-9


def orientacja(a: Point, b: Point, c: Point) -> int:
    """+1 gdy skręt w lewo, -1 w prawo, 0 gdy punkty współliniowe."""
    iloczyn = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)
    if iloczyn > 0:
        return 1
    if iloczyn < 0:
        return -1
    return 0


def pole_ze_znakiem(wierzcholki) -> float:
    """Dodatnie dla CCW, ujemne dla CW."""
    pole = 0.0
    for i in range(len(wierzcholki)):
        pole += wierzcholki[i-1].x * wierzcholki[i].y - wierzcholki[i].x * wierzcholki[i-1].y
    return pole / 2


def prawy_koniec(s: Segment) -> Point:
    return s.end if s.start < s.end else s.start


def y_na_miotle(s: Segment, x: float) -> float:
    """Pionowa pozycja odcinka na miotle; odcinek pionowy liczy się dolnym końcem."""
    if s.start.x == s.end.x:
        return min(s.start.y, s.end.y)
    return s.y_at(x)


def porownaj_kierunki(srodek: Point, a: Point, b: Point) -> int:
    """-1 gdy promień do a jest niżej niż do b, 1 gdy wyżej, 0 gdy współliniowe."""
    znak = orientacja(srodek, a, b)
    if znak > 0:
        return -1
    if znak < 0:
        return 1
    return 0


def porownaj_w_statusie(s1: Segment, s2: Segment, x: float) -> int:
    """Kolejność dwóch odcinków w statusie przy położeniu miotły x."""
    y1 = y_na_miotle(s1, x)
    y2 = y_na_miotle(s2, x)
    if y1 != y2:
        return -1 if y1 < y2 else 1
    return porownaj_kierunki(Point(x, y1), prawy_koniec(s1), prawy_koniec(s2))


def punkt_przeciecia(s1: Segment, s2: Segment):
    """Punkt przecięcia odcinków albo None."""
    r = (s1.end.x - s1.start.x, s1.end.y - s1.start.y)
    s = (s2.end.x - s2.start.x, s2.end.y - s2.start.y)
    mianownik = r[0] * s[1] - r[1] * s[0]
    if abs(mianownik) <= EPS:
        return None
    qp = (s2.start.x - s1.start.x, s2.start.y - s1.start.y)
    t = (qp[0] * s[1] - qp[1] * s[0]) / mianownik
    u = (qp[0] * r[1] - qp[1] * r[0]) / mianownik
    if -EPS <= t <= 1 + EPS and -EPS <= u <= 1 + EPS:
        return Point(s1.start.x + t * r[0], s1.start.y + t * r[1])
    return None


def nakladaja_sie(s1: Segment, s2: Segment) -> bool:
    """Czy odcinki leżą na jednej prostej i pokrywają się na dodatnim odcinku."""
    if orientacja(s1.start, s1.end, s2.start) != 0:
        return False
    if orientacja(s1.start, s1.end, s2.end) != 0:
        return False
    if abs(s1.end.x - s1.start.x) >= abs(s1.end.y - s1.start.y):
        a0, a1 = sorted((s1.start.x, s1.end.x))
        b0, b1 = sorted((s2.start.x, s2.end.x))
    else:
        a0, a1 = sorted((s1.start.y, s1.end.y))
        b0, b1 = sorted((s2.start.y, s2.end.y))
    return min(a1, b1) - max(a0, b0) > 0


def punkt_wewnatrz(p: Point, pierscien) -> bool:
    """Czy punkt leży wewnątrz pierścienia — ray casting w prawo."""
    wewnatrz = False
    for i in range(len(pierscien)):
        a, b = pierscien[i-1], pierscien[i]
        if (a.y > p.y) != (b.y > p.y):
            x_przec = a.x + (p.y - a.y) * (b.x - a.x) / (b.y - a.y)
            if p.x < x_przec:
                wewnatrz = not wewnatrz
    return wewnatrz
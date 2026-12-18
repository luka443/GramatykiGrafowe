from __future__ import annotations

from .graph import CPGraph


def single_triangle(R: int = 0, refinement_bond: int = 1) -> CPGraph:
    g = CPGraph()
    g.add_element(
        (0.5, 1.0), (0.0, 0.0), (1.0, 0.0), R=R, refinement_bond=refinement_bond
    )
    return g


def two_triangles() -> CPGraph:
    g = CPGraph()
    g.add_element((0.0, 1.0), (0.0, 0.0), (1.0, 1.0), refinement_bond=1)
    g.add_element((1.0, 0.0), (1.0, 1.0), (0.0, 0.0), refinement_bond=1)
    g.connect_by_geometry()
    return g


def square_grid(n: int = 2, size: float = 1.0) -> CPGraph:
    g = CPGraph()
    h = size / n
    for row in range(n):
        for col in range(n):
            x0, y0 = col * h, row * h
            c = (x0 + h / 2, y0 + h / 2)
            corners = [(x0, y0), (x0 + h, y0), (x0 + h, y0 + h), (x0, y0 + h)]
            for k in range(4):
                g.add_element(c, corners[k], corners[(k + 1) % 4], refinement_bond=1)
    g.connect_by_geometry()
    return g


GRUPA2_POINTS = {
    "C": (3.85, -1.95),
    "TL": (2.50, -0.48),
    "TOP": (4.90, -0.55),
    "R1": (5.78, -1.15),
    "R2": (6.62, -1.73),
    "BR": (5.35, -3.20),
    "BOT": (3.02, -3.65),
    "L": (1.90, -2.15),
}


def grupa2() -> CPGraph:
    """Siatka startowa Grupy 2 (slajd 10 z NewestVertex_part2.pdf), trójkąty T1-T7.
    Każdy trójkąt podany jako (peak, ., .): bond 1 to krawędź podziału."""
    p = GRUPA2_POINTS
    g = CPGraph()
    for peak, a, b in [
        ("TOP", "TL", "C"),
        ("L", "TL", "C"),
        ("L", "BOT", "C"),
        ("BR", "BOT", "C"),
        ("C", "R2", "BR"),
        ("R1", "R2", "C"),
        ("R1", "TOP", "C"),
    ]:
        g.add_element(p[peak], p[a], p[b], refinement_bond=1)
    g.connect_by_geometry()
    return g

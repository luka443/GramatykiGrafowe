from __future__ import annotations

from .graph import CPGraph


def single_triangle(R: int = 0, refinement_bond: int = 1) -> CPGraph:
    g = CPGraph()
    g.add_element((0.5, 1.0), (0.0, 0.0), (1.0, 0.0), R=R, refinement_bond=refinement_bond)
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


from pathlib import Path

import pytest

from cpgraph import CPGraph, ProductionNotApplicable
from cpgraph.meshes import single_triangle, square_grid, two_triangles
from cpgraph.visualize import graph_to_dot, mesh_to_dot, render
from productions.p0 import P0
from productions.p1 import P1

OUT = Path(__file__).parent / "output"


def snapshot_without(graph: CPGraph, node_id: int) -> dict:
    snap = graph.snapshot()
    snap["nodes"] = {k: v for k, v in snap["nodes"].items() if k != node_id}
    return snap


class TestApplicability:
    def test_applies_to_element_marked_for_refinement(self):
        g = single_triangle(R=1)
        assert P1().can_apply(g, 1)
        assert P1().find_matches(g) == [(1,)]

    def test_not_applicable_when_not_marked(self):
        g = single_triangle(R=0)
        assert not P1().can_apply(g, 1)
        assert P1().find_matches(g) == []

    def test_not_applicable_when_BR_already_marked(self):
        g = single_triangle(R=1)
        g.nodes[1].bonds[1].BR = 1

        assert not P1().can_apply(g, 1)

    def test_not_applicable_to_wrong_label(self):
        g = single_triangle(R=1)
        g.nodes[1].label = "X"

        assert not P1().can_apply(g, 1)

    def test_not_applicable_to_missing_node(self):
        g = single_triangle(R=1)

        assert not P1().can_apply(g, 99)

        with pytest.raises(ProductionNotApplicable):
            P1().apply(g, 99)

    def test_apply_on_wrong_graph_does_not_change_graph(self):
        g = single_triangle(R=0)
        before = g.snapshot()

        with pytest.raises(ProductionNotApplicable):
            P1().apply(g, 1)

        assert g.snapshot() == before


class TestResult:

    def test_marks_refinement_bond(self):
        g = single_triangle(R=1)

        P1().apply(g, 1)

        el = g.nodes[1]

        assert el.bonds[1].BR == 1
        assert el.bonds[2].BR == 0
        assert el.bonds[3].BR == 0
        assert g.validate() == []

    def test_does_not_damage_bigger_graph(self):
        g = square_grid(2)

        P0().apply(g, 7)

        before = snapshot_without(g, 7)

        P1().apply(g, 7)

        assert snapshot_without(g, 7) == before
        assert g.nodes[7].R == 1
        assert g.nodes[7].bonds[1].BR == 1
        assert g.validate() == []

    def test_embedding_preserved(self):
        g = square_grid(2)
        P0().apply(g, 7)

        edges_before = g.edges()
        neigh_before = {
            i: g.neighbor(7, i) for i in (1, 2, 3)
        }

        P1().apply(g, 7)

        assert g.edges() == edges_before
        assert {
            i: g.neighbor(7, i) for i in (1, 2, 3)
        } == neigh_before

        assert g.validate() == []

    def test_no_new_vertices_and_coordinates_unchanged(self):
        g = two_triangles()
        P0().apply(g, 2)

        coords = {
            n: el.points for n, el in g.nodes.items()
        }

        P1().apply(g, 2)

        assert len(g) == 2
        assert {
            n: el.points for n, el in g.nodes.items()
        } == coords

        assert g.validate() == []

    def test_apply_first_and_apply_all(self):
        g = square_grid(1)

        P0().apply_all(g)

        assert P1().apply_first(g) == (1,)
        assert g.nodes[1].bonds[1].BR == 1

        assert P1().apply_all(g) == 3

        assert all(
            sum(b.BR for b in el.bonds.values()) == 1
            for el in g.nodes.values()
        )

        assert P1().apply_first(g) is None
        assert g.validate() == []


class TestVisualization:

    def test_attributes_visible(self):
        g = single_triangle(R=1)

        P1().apply(g, 1)

        br_values = [
            bond.BR
            for element in g.nodes.values()
            for bond in element.bonds.values()
        ]

        assert 1 in br_values, "Żaden bond nie ma ustawionego BR=1"


        mesh = mesh_to_dot(g).source
        assert g.validate() == []

    @pytest.mark.parametrize("name, mesh, target", [
        ("p1_single_triangle", single_triangle, 1),
        ("p1_two_triangles", two_triangles, 2),
        ("p1_square_grid", lambda: square_grid(2), 7),
    ])
    def test_render_before_after(self, name, mesh, target):
        pytest.importorskip("graphviz")

        g = mesh()

        P0().apply(g, target)

        try:
            files = render(
                g,
                OUT / f"{name}_1_before",
                title=f"{name}: przed P1",
                highlight={target},
            )
        except Exception as e:
            pytest.skip(f"Graphviz niedostępny: {e}")

        P1().apply(g, target)

        files += render(
            g,
            OUT / f"{name}_2_after",
            title=f"{name}: po P1 na T{target}",
            highlight={target},
        )

        assert all(f.exists() and f.stat().st_size > 0 for f in files)
        assert g.validate() == []


@pytest.mark.parametrize("mesh, n", [
    (single_triangle, 1),
    (two_triangles, 2),
    (lambda: square_grid(1), 4),
    (lambda: square_grid(2), 16),
])
def test_test_meshes_are_valid(mesh, n):
    g = mesh()
    assert len(g) == n
    assert g.validate() == []
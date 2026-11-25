from pathlib import Path

import pytest

from cpgraph import CPGraph, ProductionNotApplicable
from cpgraph.meshes import single_triangle, square_grid, two_triangles
from cpgraph.visualize import graph_to_dot, mesh_to_dot, render
from productions.p0 import P0, area_greater_than, by_ids, contains_point

OUT = Path(__file__).parent / "output"


def snapshot_without(graph: CPGraph, node_id: int) -> dict:
    snap = graph.snapshot()
    snap["nodes"] = {k: v for k, v in snap["nodes"].items() if k != node_id}
    return snap


class TestApplicability:
    def test_applies_to_graph_isomorphic_with_left_side(self):
        g = single_triangle(R=0)
        assert P0().can_apply(g, 1)
        assert P0().find_matches(g) == [(1,)]

    def test_not_applicable_when_already_marked(self):
        g = single_triangle(R=1)
        assert not P0().can_apply(g, 1)
        assert P0().find_matches(g) == []

    def test_not_applicable_when_criterion_false(self):
        g = single_triangle()
        assert not P0(area_greater_than(10.0)).can_apply(g, 1)
        assert not P0(by_ids(42)).can_apply(g, 1)

    def test_not_applicable_to_wrong_label(self):
        g = single_triangle()
        g.nodes[1].label = "X"
        assert not P0().can_apply(g, 1)

    def test_not_applicable_to_missing_node(self):
        g = single_triangle()
        assert not P0().can_apply(g, 99)
        with pytest.raises(ProductionNotApplicable):
            P0().apply(g, 99)

    def test_apply_on_wrong_graph_raises_and_does_not_change_graph(self):
        g = single_triangle(R=1)
        before = g.snapshot()
        with pytest.raises(ProductionNotApplicable):
            P0().apply(g, 1)
        assert g.snapshot() == before

    def test_matches_found_inside_bigger_graph(self):
        g = square_grid(2)
        assert len(P0().find_matches(g)) == 16
        assert P0(by_ids(5)).find_matches(g) == [(5,)]
        g.nodes[5].R = 1
        assert (5,) not in P0().find_matches(g)

    def test_criteria(self):
        g = square_grid(2)
        assert len(P0(area_greater_than(0.05)).find_matches(g)) == 16
        assert P0(area_greater_than(0.1)).find_matches(g) == []
        hits = P0(contains_point((0.1, 0.25))).find_matches(g)
        assert len(hits) == 1
        assert g.nodes[hits[0][0]].contains((0.1, 0.25))


class TestResult:
    def test_marks_element(self):
        g = single_triangle()
        el = g.nodes[1]
        before = (el.label, el.points, {i: vars(b).copy() for i, b in el.bonds.items()})
        P0().apply(g, 1)
        assert el.R == 1
        assert (el.label, el.points, {i: vars(b).copy() for i, b in el.bonds.items()}) == before
        assert g.validate() == []

    def test_does_not_damage_bigger_graph(self):
        g = square_grid(2)
        before = snapshot_without(g, 7)
        P0().apply(g, 7)
        assert snapshot_without(g, 7) == before
        assert g.nodes[7].R == 1
        assert g.validate() == []

    def test_embedding_preserved(self):
        g = square_grid(2)
        edges_before = g.edges()
        neigh_before = {i: g.neighbor(7, i) for i in (1, 2, 3)}
        P0().apply(g, 7)
        assert g.edges() == edges_before
        assert {i: g.neighbor(7, i) for i in (1, 2, 3)} == neigh_before

    def test_no_new_vertices_and_coordinates_unchanged(self):
        g = two_triangles()
        coords = {n: el.points for n, el in g.nodes.items()}
        P0().apply(g, 2)
        assert len(g) == 2
        assert {n: el.points for n, el in g.nodes.items()} == coords

    def test_apply_first_and_apply_all(self):
        g = square_grid(1)
        assert P0().apply_first(g) == (1,)
        assert g.nodes[1].R == 1
        assert P0().apply_all(g) == 3
        assert all(el.R == 1 for el in g.nodes.values())
        assert P0().apply_first(g) is None


class TestVisualization:
    def test_dot_contains_all_vertices_bonds_and_edges(self):
        g = square_grid(2)
        P0().apply(g, 3)
        src = graph_to_dot(g).source
        for nid in g.nodes:
            assert f"<B>T{nid}</B>" in src
            for i in (1, 2, 3):
                assert f'PORT="b{i}"' in src
        for (a, ba), (b, bb) in g.edges():
            assert f"{a}:b{ba} -- {b}:b{bb}" in src

    def test_attributes_visible(self):
        g = single_triangle()
        P0().apply(g, 1)
        assert "R=1" in graph_to_dot(g).source
        mesh = mesh_to_dot(g).source
        assert "#f8c9c9" in mesh
        assert "#d62728" in mesh

    @pytest.mark.parametrize("name, mesh, target", [
        ("p0_single_triangle", single_triangle, 1),
        ("p0_two_triangles", two_triangles, 2),
        ("p0_square_grid", lambda: square_grid(2), 6),
    ])
    def test_render_before_after(self, name, mesh, target):
        pytest.importorskip("graphviz")
        g = mesh()
        try:
            files = render(g, OUT / f"{name}_1_before", title=f"{name}: przed P0", highlight={target})
        except Exception as e:
            pytest.skip(f"Graphviz niedostępny: {e}")
        P0().apply(g, target)
        files += render(g, OUT / f"{name}_2_after", title=f"{name}: po P0 na T{target}", highlight={target})
        assert all(f.exists() and f.stat().st_size > 0 for f in files)


@pytest.mark.parametrize("mesh, n", [
    (single_triangle, 1), (two_triangles, 2), (lambda: square_grid(1), 4), (lambda: square_grid(2), 16),
])
def test_test_meshes_are_valid(mesh, n):
    g = mesh()
    assert len(g) == n
    assert g.validate() == []

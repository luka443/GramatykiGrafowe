from pathlib import Path

import pytest

from cpgraph import CPGraph, ProductionNotApplicable
from cpgraph.graph import BOND_IDS
from cpgraph.meshes import square_grid, two_triangles
from cpgraph.visualize import BR_FILL, RED, graph_to_dot, mesh_to_dot, render
from productions.p2 import P2

OUT = Path(__file__).parent / "output"


def snapshot_without(graph: CPGraph, *node_ids: int) -> dict:
    excluded = set(node_ids)
    snap = graph.snapshot()
    snap["nodes"] = {k: v for k, v in snap["nodes"].items() if k not in excluded}
    return snap


def make_p2_pair() -> tuple[CPGraph, int, int, int, int]:
    g = two_triangles()
    g.nodes[1].bonds[1].BR = 1
    g.nodes[2].bonds[1].RE = 0
    g.nodes[2].bonds[2].RE = 1
    return g, 1, 2, 1, 2


def make_propagation_chain() -> CPGraph:
    g = CPGraph()
    t1 = g.add_element((0.0, 1.0), (0.0, 0.0), (1.0, 1.0), refinement_bond=1)
    t2 = g.add_element((1.0, 0.0), (1.0, 1.0), (0.0, 0.0), refinement_bond=3)
    t3 = g.add_element((1.0, 1.0), (2.0, 0.0), (1.0, 0.0), refinement_bond=1)
    g.connect_by_geometry()
    g.nodes[t1].bonds[1].BR = 1
    return g


def setup_p2_in_square_grid() -> tuple[CPGraph, int, int, int]:
    g = square_grid(2)
    for nid in sorted(g.nodes):
        for bond_a in BOND_IDS:
            other = g.neighbor(nid, bond_a)
            if other is not None:
                nb_id, bond_b = other
                for i in BOND_IDS:
                    g.nodes[nid].bonds[i].RE = int(i == bond_a)
                target_bond = next(i for i in BOND_IDS if i != bond_b)
                for i in BOND_IDS:
                    g.nodes[nb_id].bonds[i].RE = int(i == target_bond)
                g.nodes[nid].bonds[bond_a].BR = 1
                return g, nid, nb_id, target_bond
    raise RuntimeError("Nie znaleziono sąsiednich elementów w square_grid(2)")


class TestApplicability:
    def test_applies_to_graph_isomorphic_with_left_side(self):
        g, a, b, _, _ = make_p2_pair()
        assert P2().can_apply(g, a, b)
        assert not P2().can_apply(g, b, a)
        assert P2().find_matches(g) == [(a, b)]

    def test_not_applicable_when_shared_bond_not_marked_for_refinement(self):
        g, a, b, shared_a, _ = make_p2_pair()
        g.nodes[a].bonds[shared_a].BR = 0
        assert not P2().can_apply(g, a, b)
        assert P2().find_matches(g) == []

    def test_not_applicable_when_shared_bond_is_not_refinement_edge_of_source(self):
        g, a, b, shared_a, _ = make_p2_pair()
        other_bond = next(i for i in BOND_IDS if i != shared_a)
        g.nodes[a].bonds[shared_a].RE = 0
        g.nodes[a].bonds[other_bond].RE = 1
        assert not P2().can_apply(g, a, b)
        assert P2().find_matches(g) == []

    @pytest.mark.parametrize("marked_bond", BOND_IDS)
    def test_not_applicable_when_neighbor_already_has_marked_bond(self, marked_bond):
        g, a, b, _, _ = make_p2_pair()
        g.nodes[b].bonds[marked_bond].BR = 1
        assert not P2().can_apply(g, a, b)
        assert P2().find_matches(g) == []

    def test_not_applicable_when_shared_bond_is_also_refinement_edge_of_neighbor(self):
        g = two_triangles()
        g.nodes[1].bonds[1].BR = 1
        assert not P2().can_apply(g, 1, 2)
        assert P2().find_matches(g) == []

    def test_not_applicable_when_neighbor_has_no_refinement_edge(self):
        g, a, b, _, _ = make_p2_pair()
        for i in BOND_IDS:
            g.nodes[b].bonds[i].RE = 0
        assert not P2().can_apply(g, a, b)
        assert P2().find_matches(g) == []

    def test_not_applicable_when_nodes_are_not_connected(self):
        g, a, b, shared_a, _ = make_p2_pair()
        g.disconnect(a, shared_a)
        assert not P2().can_apply(g, a, b)
        assert P2().find_matches(g) == []
        with pytest.raises(ProductionNotApplicable):
            P2().apply(g, a, b)

    def test_not_applicable_to_wrong_label(self):
        g, a, b, _, _ = make_p2_pair()
        g.nodes[b].label = "X"
        assert not P2().can_apply(g, a, b)

    def test_not_applicable_to_missing_or_identical_nodes(self):
        g, a, b, _, _ = make_p2_pair()
        assert not P2().can_apply(g, a, 99)
        assert not P2().can_apply(g, 99, b)
        assert not P2().can_apply(g, a, a)
        with pytest.raises(ProductionNotApplicable):
            P2().apply(g, a, 99)
        with pytest.raises(ValueError):
            P2().apply(g, a)

    def test_apply_on_wrong_graph_raises_and_does_not_change_graph(self):
        g, a, b, shared_a, _ = make_p2_pair()
        g.nodes[a].bonds[shared_a].BR = 0
        before = g.snapshot()
        with pytest.raises(ProductionNotApplicable):
            P2().apply(g, a, b)
        assert g.snapshot() == before

    def test_matches_found_inside_bigger_graph(self):
        g, a, b, _ = setup_p2_in_square_grid()
        assert P2().find_matches(g) == [(a, b)]


class TestResult:
    def test_marks_neighbor_refinement_edge_and_preserves_other_attributes(self):
        g, a, b, _, target_bond = make_p2_pair()
        el_a = g.nodes[a]
        el_b = g.nodes[b]
        before_a = (
            el_a.label,
            el_a.R,
            el_a.points,
            {i: vars(bd).copy() for i, bd in el_a.bonds.items()},
        )
        before_b_meta = (el_b.label, el_b.R, el_b.points)
        before_b_bonds = {i: vars(bd).copy() for i, bd in el_b.bonds.items()}

        P2().apply(g, a, b)

        assert (
            el_a.label,
            el_a.R,
            el_a.points,
            {i: vars(bd).copy() for i, bd in el_a.bonds.items()},
        ) == before_a
        assert (el_b.label, el_b.R, el_b.points) == before_b_meta
        for i in BOND_IDS:
            expected_br = 1 if i == target_bond else 0
            assert el_b.bonds[i].BR == expected_br
            assert el_b.bonds[i].RE == before_b_bonds[i]["RE"]
            assert el_b.bonds[i].B == before_b_bonds[i]["B"]
        assert g.validate() == []

    def test_does_not_damage_bigger_graph(self):
        g, a, b, target_bond = setup_p2_in_square_grid()
        before_rest = snapshot_without(g, a, b)
        before_a = g.snapshot()["nodes"][a]

        P2().apply(g, a, b)

        assert snapshot_without(g, a, b) == before_rest
        assert g.snapshot()["nodes"][a] == before_a
        assert g.nodes[b].bonds[target_bond].BR == 1
        assert g.validate() == []

    def test_embedding_preserved(self):
        g, a, b, _ = setup_p2_in_square_grid()
        edges_before = g.edges()
        neigh_a_before = {i: g.neighbor(a, i) for i in BOND_IDS}
        neigh_b_before = {i: g.neighbor(b, i) for i in BOND_IDS}

        P2().apply(g, a, b)

        assert g.edges() == edges_before
        assert {i: g.neighbor(a, i) for i in BOND_IDS} == neigh_a_before
        assert {i: g.neighbor(b, i) for i in BOND_IDS} == neigh_b_before

    def test_no_new_vertices_and_coordinates_unchanged(self):
        g, a, b, _ = setup_p2_in_square_grid()
        n_before = len(g)
        coords_before = {n: el.points for n, el in g.nodes.items()}

        P2().apply(g, a, b)

        assert len(g) == n_before
        assert {n: el.points for n, el in g.nodes.items()} == coords_before

    def test_apply_first_and_apply_all_propagation(self):
        g = make_propagation_chain()
        assert P2().apply_first(g) == (1, 2)
        assert g.nodes[2].bonds[3].BR == 1
        assert P2().apply_all(g) == 1
        assert g.nodes[3].bonds[1].BR == 1
        assert P2().apply_first(g) is None
        assert g.validate() == []


class TestVisualization:
    def test_dot_contains_all_vertices_bonds_and_edges(self):
        g, a, b, _ = setup_p2_in_square_grid()
        P2().apply(g, a, b)
        src = graph_to_dot(g).source
        for nid in g.nodes:
            assert f"<B>T{nid}</B>" in src
            for i in BOND_IDS:
                assert f'PORT="b{i}"' in src
        for (na, ba), (nb, bb) in g.edges():
            assert f"{na}:b{ba} -- {nb}:b{bb}" in src

    def test_attributes_visible(self):
        g, a, b, _, _ = make_p2_pair()
        before_dot = graph_to_dot(g).source
        assert before_dot.count(f'BGCOLOR="{BR_FILL}"') == 4

        P2().apply(g, a, b)
        after_dot = graph_to_dot(g).source
        assert after_dot.count(f'BGCOLOR="{BR_FILL}"') == 8
        assert f'<TD BGCOLOR="{BR_FILL}">1</TD>' in after_dot

        mesh = mesh_to_dot(g).source
        assert RED in mesh
        assert "dashed" in mesh

    @pytest.mark.parametrize(
        "name, factory",
        [
            ("p2_two_triangles", lambda: make_p2_pair()[:3]),
            ("p2_square_grid", lambda: setup_p2_in_square_grid()[:3]),
        ],
    )
    def test_render_before_after(self, name, factory):
        pytest.importorskip("graphviz")
        g, a, b = factory()
        try:
            files = render(
                g, OUT / f"{name}_1_before", title=f"{name}: przed P2", highlight={a, b}
            )
        except Exception as e:
            pytest.skip(f"Graphviz niedostępny: {e}")
        P2().apply(g, a, b)
        files += render(
            g,
            OUT / f"{name}_2_after",
            title=f"{name}: po P2 na (T{a}, T{b})",
            highlight={a, b},
        )
        assert all(f.exists() and f.stat().st_size > 0 for f in files)

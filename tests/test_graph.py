import pytest

from cpgraph import CPGraph, Production, ProductionNotApplicable
from cpgraph.meshes import single_triangle, square_grid, two_triangles


def test_bond_i_is_edge_opposite_Pi():
    g = single_triangle()
    el = g.nodes[1]
    assert set(el.bond_segment(1)) == {el.P2, el.P3}
    assert set(el.bond_segment(2)) == {el.P1, el.P3}
    assert set(el.bond_segment(3)) == {el.P1, el.P2}
    assert el.peak() == el.P1


def test_single_triangle_all_bonds_boundary():
    g = single_triangle()
    assert all(b.B == 1 for b in g.nodes[1].bonds.values())
    assert g.edges() == []


def test_two_triangles_share_refinement_edge():
    g = two_triangles()
    assert g.edges() == [((1, 1), (2, 1))]
    assert g.nodes[1].bonds[1].B == 0 and g.nodes[2].bonds[1].B == 0
    assert g.nodes[1].bonds[1].RE == 1 and g.nodes[2].bonds[1].RE == 1


def test_square_grid_structure():
    g = square_grid(2)
    assert len(g) == 16
    assert len(g.edges()) == 4 * 4 + 4
    boundary = sum(b.B for el in g.nodes.values() for b in el.bonds.values())
    assert boundary == 8


def test_validate_detects_errors():
    g = two_triangles()
    g.nodes[1].bonds[1].B = 1
    g.nodes[2].bonds[2].RE = 1
    errors = g.validate()
    assert any("B = 1" in e for e in errors)
    assert any("więcej niż jedna" in e for e in errors)


def test_remove_element_makes_neighbour_bond_boundary():
    g = two_triangles()
    g.remove_element(2)
    assert g.nodes[1].bonds[1].B == 1
    assert g.validate() == []


def test_base_class_contract():
    class Dummy(Production):
        name, arity = "D", 2

        def can_apply(self, graph, a, b):
            return graph.nodes[a].R == 0

        def _apply(self, graph, a, b):
            graph.nodes[a].R = 1

    g = two_triangles()
    assert Dummy().find_matches(g) == [(1, 2), (2, 1)]
    with pytest.raises(ValueError):
        Dummy().apply(g, 1)
    Dummy().apply(g, 1, 2)
    with pytest.raises(ProductionNotApplicable):
        Dummy().apply(g, 1, 2)
    with pytest.raises(TypeError):
        Production()

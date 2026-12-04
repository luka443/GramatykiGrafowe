import pytest

from cpgraph import CPGraph, ProductionNotApplicable
from cpgraph.meshes import square_grid, two_triangles
from productions.p4 import P4


def boundary_triangle() -> CPGraph:
    g = CPGraph()
    g.add_element((0.0, 1.0), (0.0, 0.0), (2.0, 0.0), refinement_bond=1)
    g.nodes[1].bonds[1].BR = 1
    return g


def embedded() -> CPGraph:
    g = boundary_triangle()
    g.add_element((0.0, 1.0), (-1.0, 1.0), (0.0, 0.0))
    g.add_element((0.0, 1.0), (2.0, 0.0), (1.0, 2.0))
    g.connect_by_geometry()
    return g


def test_applicable():
    """Pojedynczy trojkat z bondem 1: BR = B = RE = 1 - produkcja pasuje."""
    assert P4().find_matches(boundary_triangle()) == [(1,)]


@pytest.mark.parametrize("attr", ["BR", "RE", "B"])
def test_not_applicable_when_predicate_false(attr):
    """Brak jednego z atrybutow BR, RE, B na bondzie podzialu - produkcja nie pasuje."""
    g = boundary_triangle()
    setattr(g.nodes[1].bonds[1], attr, 0)
    assert not P4().can_apply(g, 1)
    with pytest.raises(ProductionNotApplicable):
        P4().apply(g, 1)


def test_result():
    """Wynik na pojedynczym trojkacie: wspolrzedne dwoch nowych trojkatow, RE, B, BR i wspolna krawedz."""
    g = boundary_triangle()
    P4().apply(g, 1)
    assert g.validate() == []
    assert len(g) == 2
    l, r = g.nodes[2], g.nodes[3]
    assert l.points == ((0.0, 1.0), (1.0, 0.0), (2.0, 0.0))
    assert r.points == ((0.0, 1.0), (0.0, 0.0), (1.0, 0.0))
    assert l.bonds[2].RE == 1 and r.bonds[3].RE == 1
    assert l.bonds[1].B == r.bonds[1].B == 1
    assert l.bonds[1].BR == r.bonds[1].BR == 0
    assert g.neighbor(2, 3) == (3, 2)


def test_embedding_preserved():
    """Trojkat z sasiadami na bondach 2 i 3: po podziale sasiedzi sa podpieci do wlasciwych polowek."""
    g = embedded()
    assert g.validate() == []
    n_before = len(g)
    P4().apply(g, 1)
    assert g.validate() == []
    assert len(g) == n_before + 1
    left, right = 4, 5
    assert g.neighbor(left, 2)[0] == 3
    assert g.neighbor(right, 3)[0] == 2
    assert g.neighbor(left, 3) == (right, 2)


@pytest.mark.parametrize("i", [1, 2, 3])
def test_any_bond_can_be_split_bond(i):
    """Ten sam trojkat obrocony tak, ze bond podzialu ma numer 1, 2 lub 3 - taki sam wynik."""
    pts = [(0.0, 1.0), (0.0, 0.0), (2.0, 0.0)]
    rot = pts[-(i - 1):] + pts[:-(i - 1)] if i > 1 else pts
    g = CPGraph()
    g.add_element(*rot, refinement_bond=i)
    g.nodes[1].bonds[i].BR = 1
    assert P4().find_matches(g) == [(1,)]
    P4().apply(g, 1)
    assert g.validate() == []
    got = sorted(tuple(sorted(e.points)) for e in g.nodes.values())
    want = sorted([
        tuple(sorted(((0.0, 1.0), (1.0, 0.0), (2.0, 0.0)))),
        tuple(sorted(((0.0, 1.0), (0.0, 0.0), (1.0, 0.0)))),
    ])
    assert got == want


def test_not_applicable_to_wrong_label():
    """Wierzcholek z etykieta inna niz T - produkcja nie pasuje."""
    g = boundary_triangle()
    g.nodes[1].label = "X"
    assert not P4().can_apply(g, 1)


def test_not_applicable_to_missing_node():
    """Nieistniejacy wierzcholek - can_apply zwraca False, apply rzuca ProductionNotApplicable."""
    g = boundary_triangle()
    assert not P4().can_apply(g, 99)
    with pytest.raises(ProductionNotApplicable):
        P4().apply(g, 99)


def test_not_applicable_when_conditions_are_on_different_bonds():
    """RE na bondzie 1, a BR na bondzie 2 - zaden bond nie spelnia calego predykatu."""
    g = boundary_triangle()
    g.nodes[1].bonds[1].BR = 0
    g.nodes[1].bonds[2].BR = 1
    assert not P4().can_apply(g, 1)


def test_area_is_preserved_and_halved():
    """Pole kazdego z dwoch nowych trojkatow to polowa pola oryginalu."""
    g = boundary_triangle()
    area = g.nodes[1].area()
    P4().apply(g, 1)
    assert all(abs(e.area() - area / 2) < 1e-12 for e in g.nodes.values())

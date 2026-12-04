from cpgraph import CPGraph
from cpgraph.meshes import single_triangle
from productions.p1 import P1


def test_p1_applicability():
    g = single_triangle(R=1)
    assert P1().can_apply(g, 1)


def test_p1_marks_refinement_bond():
    g = single_triangle(R=1)

    P1().apply(g, 1)

    el = g.nodes[1]

    assert el.bonds[1].BR == 1
    assert el.bonds[2].BR == 0
    assert el.bonds[3].BR == 0
    assert g.validate() == []
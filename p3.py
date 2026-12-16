from __future__ import annotations

from cpgraph import CPGraph, Production
from cpgraph.graph import _close, _same_segment


class P3(Production):
    name = "P3"
    arity = 2

    def can_apply(self, graph: CPGraph, a: int, b: int) -> bool:
        if a == b:
            return False
        A, B = graph.nodes.get(a), graph.nodes.get(b)
        if A is None or B is None or A.label != "T" or B.label != "T":
            return False
        i = A.refinement_bond()
        if i is None:
            return False
        link = graph.neighbor(a, i)
        if link is None or link[0] != b:
            return False
        j = link[1]
        if B.bonds[j].RE != 1 or B.bonds[j].BR != 1:
            return False
        if any(bd.BR != 0 for bd in A.bonds.values()):
            return False
        return _same_segment(A.bond_segment(i), B.bond_segment(j))

    @staticmethod
    def _plan(graph: CPGraph, n: int, i: int) -> list[dict]:
        el = graph.nodes[n]
        c = el.point(i)
        j, k = [x for x in (1, 2, 3) if x != i]
        a1, a2 = el.point(j), el.point(k)
        plans = []
        for outer, ext in ((a1, k), (a2, j)):
            plans.append({
                "outer": outer,
                "peak": c,
                "BR": el.bonds[ext].BR,
                "link": graph.neighbor(n, ext),
            })
        return plans

    @staticmethod
    def _create(graph: CPGraph, M, spec: dict) -> int:
        nid = graph.add_element(M, spec["peak"], spec["outer"], refinement_bond=1)
        graph.nodes[nid].bonds[1].BR = spec["BR"]
        if spec["link"] is not None:
            graph.connect(nid, 1, *spec["link"])
        return nid

    def _apply(self, graph: CPGraph, a: int, b: int) -> None:
        i = graph.nodes[a].refinement_bond()
        j = graph.neighbor(a, i)[1]
        p, q = graph.nodes[a].bond_segment(i)
        M = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)

        plan_a = self._plan(graph, a, i)
        plan_b = self._plan(graph, b, j)

        graph.remove_element(a)
        graph.remove_element(b)

        new_a = [self._create(graph, M, s) for s in plan_a]
        new_b = [self._create(graph, M, s) for s in plan_b]

        graph.connect(new_a[0], 3, new_a[1], 3)
        graph.connect(new_b[0], 3, new_b[1], 3)
        for sa, x in zip(plan_a, new_a):
            for sb, y in zip(plan_b, new_b):
                if _close(sa["outer"], sb["outer"]):
                    graph.connect(x, 2, y, 2)
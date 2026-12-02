from __future__ import annotations

from cpgraph import BOND_IDS, CPGraph, Element, Production


class P4(Production):
    """P4 – podział trójkąta po krawędzi podziału leżącej na brzegu.

    Lewa strona: T, w którym bond 1 ma BR == 1, B == 1 i RE == 1
    (krawędź naprzeciw P1 jest brzegowa, oznaczona do podziału i jest krawędzią RE).

    Prawa strona: dwa trójkąty T połączone nowym bondem (bond 3 lewego z bondem 2
    prawego). M = środek krawędzi P2–P3.
      lewy : (P1, M, P3)   bond 2 dziedziczy bond 2 oryginału, RE2 = 1
      prawy: (P1, P2, M)   bond 3 dziedziczy bond 3 oryginału, RE3 = 1
    Bondy 1 obu trójkątów (połówki dawnej krawędzi brzegowej): B = B1, RE = BR = 0.
    Nowy wspólny bond: RE = B = BR = 0.
    """

    name = "P4"
    arity = 1

    def can_apply(self, graph: CPGraph, node_id: int) -> bool:
        el = graph.nodes.get(node_id)
        if el is None or el.label != "T":
            return False
        return self._split_bond(el) is not None

    @staticmethod
    def _split_bond(el: Element) -> int | None:
        """Bond spełniający BR == 1, B == 1, RE == 1 (może być dowolny z 1..3)."""
        for i in BOND_IDS:
            b = el.bonds[i]
            if b.BR == 1 and b.B == 1 and b.RE == 1:
                return i
        return None

    def _apply(self, graph: CPGraph, node_id: int) -> None:
        el = graph.nodes[node_id]
        # Obrót cykliczny numeracji: bond i gra rolę bondu 1 z rysunku,
        # j i k – role bondów 2 i 3 (P_i = peak, P_j, P_k = końce krawędzi podziału).
        i = self._split_bond(el)
        j = i % 3 + 1
        k = j % 3 + 1
        Pi, Pj, Pk = el.point(i), el.point(j), el.point(k)
        M = ((Pj[0] + Pk[0]) / 2, (Pj[1] + Pk[1]) / 2)
        bi, bj, bk = el.bonds[i], el.bonds[j], el.bonds[k]
        nj = graph.neighbor(node_id, j)
        nk = graph.neighbor(node_id, k)
        bi_B = bi.B
        bj_B, bj_BR = bj.B, bj.BR
        bk_B, bk_BR = bk.B, bk.BR

        graph.remove_element(node_id)

        left = graph.add_element(Pi, M, Pk)
        right = graph.add_element(Pi, Pj, M)
        L, Rt = graph.nodes[left], graph.nodes[right]

        # bond 1 – połówki dawnej krawędzi brzegowej
        for e in (L, Rt):
            e.bonds[1].RE, e.bonds[1].BR, e.bonds[1].B = 0, 0, bi_B

        # lewy: bond 2 = dawny bond j, RE2 = 1
        L.bonds[2].RE, L.bonds[2].B, L.bonds[2].BR = 1, bj_B, bj_BR
        # prawy: bond 3 = dawny bond k, RE3 = 1
        Rt.bonds[3].RE, Rt.bonds[3].B, Rt.bonds[3].BR = 1, bk_B, bk_BR

        # nowa wspólna krawędź (bond 3 lewego – bond 2 prawego)
        graph.connect(left, 3, right, 2)
        for e, b in ((L, 3), (Rt, 2)):
            e.bonds[b].RE = e.bonds[b].BR = 0

        # osadzenie: sąsiedzi dawnych bondów j i k
        if nj is not None:
            graph.connect(left, 2, *nj)
        if nk is not None:
            graph.connect(right, 3, *nk)

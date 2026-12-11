from __future__ import annotations

from cpgraph import BOND_IDS, CPGraph, Element, Production


class P4(Production):
    """P4"""

    name = "P4"
    arity = 1

    def can_apply(self, graph: CPGraph, node_id: int) -> bool:
        # Predykat stosowalnosci: wierzcholek istnieje, ma etykiete T
        # i ktorys z bondow spelnia BR == B == RE == 1.
        el = graph.nodes.get(node_id)
        if el is None or el.label != "T":
            return False
        return self._split_bond(el) is not None

    @staticmethod
    def _split_bond(el: Element) -> int | None:
        """Numer bondu spelniajacego BR == 1, B == 1, RE == 1 (None, jesli brak)."""
        for i in BOND_IDS:
            b = el.bonds[i]
            if b.BR == 1 and b.B == 1 and b.RE == 1:
                return i
        return None

    def _apply(self, graph: CPGraph, node_id: int) -> None:
        el = graph.nodes[node_id]

        # Obrot cykliczny numeracji: bond i gra role bondu 1 z rysunku,
        # j i k - role bondow 2 i 3. P_i to peak, P_j i P_k to konce krawedzi
        # podzialu, M - jej srodek (nowy wierzcholek siatki).
        i = self._split_bond(el)
        j = i % 3 + 1
        k = j % 3 + 1
        Pi, Pj, Pk = el.point(i), el.point(j), el.point(k)
        M = ((Pj[0] + Pk[0]) / 2, (Pj[1] + Pk[1]) / 2)

        # Zapamietujemy dane oryginalu, bo remove_element usunie wezel i jego polaczenia.
        bi, bj, bk = el.bonds[i], el.bonds[j], el.bonds[k]
        nj = graph.neighbor(node_id, j)
        nk = graph.neighbor(node_id, k)
        bi_B = bi.B
        bj_B, bj_BR = bj.B, bj.BR
        bk_B, bk_BR = bk.B, bk.BR

        graph.remove_element(node_id)

        # Prawa strona: dwa nowe trojkaty, oba z peakiem w Pi.
        left = graph.add_element(Pi, M, Pk)
        right = graph.add_element(Pi, Pj, M)
        L, Rt = graph.nodes[left], graph.nodes[right]

        # Bond 1 obu trojkatow to polowki dawnej krawedzi brzegowej:
        # nadal brzegowe (B po oryginale), ale juz bez RE i BR.
        for e in (L, Rt):
            e.bonds[1].RE, e.bonds[1].BR, e.bonds[1].B = 0, 0, bi_B

        # Zewnetrzne boki dziedzicza atrybuty po oryginale; ich RE = 1,
        # czyli nowy peak (M) lezy naprzeciw tych bondow.
        L.bonds[2].RE, L.bonds[2].B, L.bonds[2].BR = 1, bj_B, bj_BR
        Rt.bonds[3].RE, Rt.bonds[3].B, Rt.bonds[3].BR = 1, bk_B, bk_BR

        # Nowa wewnetrzna krawedz P_i-M laczy oba trojkaty (bond 3 lewego z bondem 2 prawego).
        # connect ustawia B = 0, a RE i BR zerujemy.
        graph.connect(left, 3, right, 2)
        for e, b in ((L, 3), (Rt, 2)):
            e.bonds[b].RE = e.bonds[b].BR = 0

        # Osadzenie w wiekszym grafie: dawni sasiedzi bondow j i k
        # podpinaja sie pod odpowiednie polowki.
        if nj is not None:
            graph.connect(left, 2, *nj)
        if nk is not None:
            graph.connect(right, 3, *nk)

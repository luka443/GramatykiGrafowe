from __future__ import annotations

from cpgraph import CPGraph, Production
from cpgraph.graph import BOND_IDS


class P2(Production):
    name = "P2"
    arity = 2

    def _find_shared_bonds(
        self, graph: CPGraph, node_a: int, node_b: int
    ) -> tuple[int, int] | None:
        for bond_a in BOND_IDS:
            other = graph.neighbor(node_a, bond_a)
            if other is not None and other[0] == node_b:
                return (bond_a, other[1])
        return None

    def can_apply(self, graph: CPGraph, node_a: int, node_b: int) -> bool:
        if node_a == node_b:
            return False

        el_a = graph.nodes.get(node_a)
        el_b = graph.nodes.get(node_b)
        if el_a is None or el_b is None:
            return False
        if el_a.label != "T" or el_b.label != "T":
            return False

        shared = self._find_shared_bonds(graph, node_a, node_b)
        if shared is None:
            return False
        bond_a, bond_b = shared

        # lewa strona: krawędź współdzielona z sąsiadem musi być krawędzią podziału (RE=1)
        # i być oznaczona do podziału (BR=1)
        if el_a.bonds[bond_a].RE != 1 or el_a.bonds[bond_a].BR != 1:
            return False

        # prawa strona: żadna krawędź nie jest jeszcze oznaczona do podziału (BR1==BR2==BR3==0)
        if any(el_b.bonds[i].BR != 0 for i in BOND_IDS):
            return False

        # współdzielona krawędź nie może być krawędzią podziału sąsiada
        if el_b.bonds[bond_b].RE != 0:
            return False

        # sąsiad musi mieć dokładnie jedną krawędź podziału (RE=1) na jednym z pozostałych bondów
        re_bonds_b = [i for i in BOND_IDS if el_b.bonds[i].RE == 1]
        return len(re_bonds_b) == 1

    def _apply(self, graph: CPGraph, node_a: int, node_b: int) -> None:
        el_b = graph.nodes[node_b]
        target_bond = next(i for i in BOND_IDS if el_b.bonds[i].RE == 1)
        el_b.bonds[target_bond].BR = 1

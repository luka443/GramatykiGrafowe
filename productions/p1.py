
from __future__ import annotations

from cpgraph import CPGraph, Production
from cpgraph.graph import BOND_IDS


class P1(Production):
    name = "P1"
    arity = 1

    def can_apply(self, graph: CPGraph, node_id: int) -> bool:
        el = graph.nodes.get(node_id)

        if el is None:
            return False

        if el.label != "T":
            return False

        if el.R != 1:
            return False

        if any(el.bonds[i].BR != 0 for i in BOND_IDS):
            return False

        re_bonds = [
            i for i in BOND_IDS
            if el.bonds[i].RE == 1
        ]

        return len(re_bonds) == 1

    def _apply(self, graph: CPGraph, node_id: int) -> None:
        el = graph.nodes[node_id]

        for i in BOND_IDS:
            if el.bonds[i].RE == 1:
                el.bonds[i].BR = 1
                break
"""Sterownik (procedura pilotująca) łamania trójkąta po compatibility chain.

P0 i P1 wybierane są "ręcznie" (podajemy trójkąt do złamania), pozostałe
produkcje wykonują się automatycznie na trójkątach ze stosu (compatibility chain).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from cpgraph import CPGraph
from productions import P0, P1, P2, P3, P4


@dataclass
class Step:
    production: str
    nodes: tuple[int, ...]
    graph: CPGraph          # kopia grafu PO zastosowaniu produkcji
    created: set[int]       # id wierzchołków powstałych w tym kroku


class Driver:
    def __init__(self, graph: CPGraph, on_step: Callable[[Step], None] | None = None) -> None:
        self.graph = graph
        self.steps: list[Step] = []
        self.on_step = on_step
        self.p0, self.p1, self.p2, self.p3, self.p4 = P0(), P1(), P2(), P3(), P4()

    def _do(self, prod, *nodes: int) -> None:
        before = set(self.graph.nodes)
        prod.apply(self.graph, *nodes)
        step = Step(prod.name, nodes, self.graph.copy(), set(self.graph.nodes) - before)
        self.steps.append(step)
        if self.on_step:
            self.on_step(step)

    def refine(self, node_id: int) -> None:
        """Łamie trójkąt node_id tak, żeby siatka pozostała zgodna (bez hanging nodów)."""
        g = self.graph
        self._do(self.p0, node_id)          # zaznaczenie elementu do złamania
        self._do(self.p1, node_id)          # zaznaczenie jego refinement edge
        stack = [node_id]                   # compatibility chain
        while stack:
            t = stack[-1]
            el = g.nodes[t]
            i = next(i for i in (1, 2, 3) if el.bonds[i].RE == 1 and el.bonds[i].BR == 1)
            nb = g.neighbor(t, i)
            if nb is None:                  # krawędź brzegowa
                self._do(self.p4, t)
                stack.pop()
            elif g.nodes[nb[0]].bonds[nb[1]].RE == 1:   # sąsiad dzieli tę samą refinement edge
                self._do(self.p3, nb[0], t)
                stack.pop()
            else:                           # propagacja w głąb łańcucha
                self._do(self.p2, t, nb[0])
                stack.append(nb[0])

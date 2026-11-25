from __future__ import annotations

import itertools
from abc import ABC, abstractmethod

from .graph import CPGraph


class ProductionNotApplicable(Exception):
    pass


class Production(ABC):
    name: str = "P?"
    arity: int = 1

    @abstractmethod
    def can_apply(self, graph: CPGraph, *node_ids: int) -> bool:
        pass

    @abstractmethod
    def _apply(self, graph: CPGraph, *node_ids: int) -> None:
        pass

    def apply(self, graph: CPGraph, *node_ids: int) -> CPGraph:
        if len(node_ids) != self.arity:
            raise ValueError(f"{self.name}: oczekiwano {self.arity} wierzchołków, podano {len(node_ids)}")
        if not all(n in graph.nodes for n in node_ids):
            raise ProductionNotApplicable(f"{self.name}: wierzchołek {node_ids} nie istnieje")
        if not self.can_apply(graph, *node_ids):
            raise ProductionNotApplicable(f"{self.name} nie da się zastosować do {node_ids}")
        self._apply(graph, *node_ids)
        return graph

    def candidates(self, graph: CPGraph):
        if self.arity == 1:
            for n in sorted(graph.nodes):
                yield (n,)
        elif self.arity == 2:
            for a, b in itertools.permutations(sorted(graph.nodes), 2):
                if b in graph.neighbors(a):
                    yield (a, b)
        else:
            for combo in itertools.permutations(sorted(graph.nodes), self.arity):
                yield combo

    def find_matches(self, graph: CPGraph) -> list[tuple[int, ...]]:
        return [c for c in self.candidates(graph) if self.can_apply(graph, *c)]

    def apply_first(self, graph: CPGraph) -> tuple[int, ...] | None:
        matches = self.find_matches(graph)
        if not matches:
            return None
        self.apply(graph, *matches[0])
        return matches[0]

    def apply_all(self, graph: CPGraph) -> int:
        count = 0
        while self.apply_first(graph) is not None:
            count += 1
        return count

    def __repr__(self) -> str:
        return f"<{self.name}>"

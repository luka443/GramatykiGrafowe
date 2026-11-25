from __future__ import annotations

from typing import Callable

from cpgraph import CPGraph, Element, Production

Criterion = Callable[[Element], bool]


def always(_: Element) -> bool:
    return True


def by_ids(*ids: int) -> Criterion:
    wanted = set(ids)
    return lambda el: el.id in wanted


def area_greater_than(threshold: float) -> Criterion:
    return lambda el: el.area() > threshold


def contains_point(p) -> Criterion:
    return lambda el: el.contains(p)


class P0(Production):
    name = "P0"
    arity = 1

    def __init__(self, criterion: Criterion = always) -> None:
        self.criterion = criterion

    def can_apply(self, graph: CPGraph, node_id: int) -> bool:
        el = graph.nodes.get(node_id)
        return (
            el is not None
            and el.label == "T"
            and el.R == 0
            and bool(self.criterion(el))
        )

    def _apply(self, graph: CPGraph, node_id: int) -> None:
        graph.nodes[node_id].R = 1

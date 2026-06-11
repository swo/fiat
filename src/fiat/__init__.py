import abc
from collections.abc import Hashable
from os import PathLike
from pathlib import Path
from typing import Callable, Iterable, Sequence

type RuleIO = PathLike | Sequence[PathLike] | dict[str, PathLike]
type Action = str | Callable
type RuleAction = Action | Sequence[Action]


class Rule[T, U](abc.ABC):
    def __init__(self, input: T | None, action: RuleAction, output: T):
        self.raw_input = input
        self.raw_output = output

        if self.raw_input is None:
            self.input = []
        else:
            self.input = self._canonize(self.raw_input)

        self.output = self._canonize(self.raw_output)
        self.action = action

    @classmethod
    @abc.abstractmethod
    def _canonize(cls, entity: T) -> list[U]:
        pass

    def depends_on(self, other: Rule) -> bool:
        return (
            self.input is not None
            and len(set(self.input).intersection(other.output)) > 0
        )

    @abc.abstractmethod
    def requires_update(self) -> bool:
        pass


class FileRule(Rule):
    @classmethod
    def _canonize(cls, x: RuleIO | None) -> list[Path]:
        if x is None:
            return []
        elif isinstance(x, PathLike):
            return [Path(x).absolute()]
        else:
            assert len(x) > 0
            return [Path(elt).absolute() for elt in x]

    def requires_update(self) -> bool:
        return not (
            all(x.exists() for x in self.input + self.output)
            and (
                min(o.stat().st_mtime for o in self.output)
                > max(i.stat().st_mtime for i in self.output)
            )
        )


class DAG[T: Hashable]:
    def __init__(self, arcs: Sequence[tuple[T, T]]):
        self.arcs = arcs
        self.nodes = set(node for arc in self.arcs for node in arc)
        self.predecessors = {node: self.get_predecessors(node) for node in self.nodes}

    def get_immediate_predecessors(self, node: T) -> Iterable[T]:
        assert node in self.nodes
        return set(m for m, n in self.arcs if n == node)

    def get_predecessors(self, node: T) -> Iterable[T]:
        assert node in self.nodes
        for m in self.get_immediate_predecessors(node):
            yield m
            for n in self.get_predecessors(m):
                yield n


class Workflow:
    def __init__(self, rules: Sequence[Rule]):
        # put the rules in a tentative order
        self.raw_rules = rules

        # validation: check every output is associated with only one action

        # put the rules in a canonical order
        arcs = [
            (i1, i2)
            for i1, rule1 in enumerate(self.raw_rules)
            for i2, rule2 in enumerate(self.raw_rules)
            if rule2.depends_on(rule1)
        ]
        order = topological_sort(arcs)
        assert set(order) == set(range(len(self.raw_rules)))
        self.rules = [self.raw_rules[i] for i in order]

        # redo the arcs with the new order, and make the graph
        arcs = [
            (i1, i2)
            for i1, rule1 in enumerate(self.rules)
            for i2, rule2 in enumerate(self.rules)
            if rule2.depends_on(rule1)
        ]
        self.graph = DAG(arcs)

    def plan(self):
        assert all(isinstance(r, Rule) for r in self.rules)
        return [rule for rule in self.rules if rule.requires_update()]


def topological_sort(edges):
    """See <https://en.wikipedia.org/wiki/Topological_sorting#Kahn's_algorithm>"""
    # make a local copy
    graph = set(edges)

    assert all(len(edge) == 2 for edge in graph)
    nodes = set(node for edge in graph for node in edge)

    # L: Empty list that will contain the sorted elements
    L = []
    # S: Set of all nodes with no incoming edge
    # (if an edge goes into a node, it is not in S)
    S = nodes - set(node for _, node in graph)

    # while S is not empty do
    while S:
        # remove a node n from S
        n = S.pop()
        # add n to L
        L.append(n)

        # for each node m with an edge e from n to m do
        edges_from_n = set(edge for edge in graph if edge[0] == n)
        for e in edges_from_n:
            _, m = e
            # remove edge e from the graph
            graph.remove(e)
            # if m has no other incoming edges then
            if not set(edge for edge in graph if edge[1] == m):
                # insert m into S
                S.add(m)

    # if graph has edges then
    if graph:
        # return error (graph has at least one cycle)
        raise RuntimeError("graph has at least one cycle")
    # else
    else:
        # return L (a topologically sorted order)
        return L

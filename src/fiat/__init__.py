from os import PathLike
from pathlib import Path
from typing import Callable, Sequence

type RuleIO = PathLike | Sequence[PathLike] | dict[str, PathLike]
type Action = (
    str
    | Callable[[], None]
    | Callable[[RuleIO], None]
    | Callable[[RuleIO, RuleIO], None]
)
type RuleAction = Action | Sequence[Action]


class Rule:
    def __init__(self, input: RuleIO, action: RuleAction | None, output: RuleIO | None):
        self.raw_input = input
        self.raw_output = output

        self.input = self._canonize_io(self.raw_input)
        self.action = action
        self.output = self._canonize_io(self.raw_output)

    @classmethod
    def _canonize_io(cls, x: RuleIO | None) -> list[Path]:
        if x is None:
            return []
        elif isinstance(x, PathLike):
            return [Path(x).absolute()]
        else:
            assert len(x) > 0
            return [Path(elt).absolute() for elt in x]


class Graph:
    def __init__(self, rules: Sequence[Rule]):
        self.rules = rules
        self.nodes = set(x for rule in self.rules for x in rule.input + rule.output)
        self.edges = set(
            (i, o) for rule in self.rules for i in rule.input for o in rule.output
        )

    def depends_on(self, x, y) -> bool:
        return y in self.dependencies(x)

    def dependencies(self, x) -> Sequence[Path]:
        deps = [i for i, o in self.edges if o == x]
        while new_deps := [i for i, o in self.edges if o in deps and i not in deps]:
            deps += new_deps

        return deps

    def plan(self):
        # determine which outputs do not need updates
        # prune those nodes
        # create a list of ordered actions
        pass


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

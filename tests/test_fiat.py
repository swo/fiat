import tempfile
from pathlib import Path

import pytest

from fiat import FileRule, Workflow, topological_sort


class TestTopologicalSort:
    def test_trivial(self):
        assert topological_sort([(0, 1), (1, 2), (2, 3)]) == [0, 1, 2, 3]

    def test_simple(self):
        assert topological_sort([(1, 2), (0, 1), (2, 3)]) == [0, 1, 2, 3]

    def test_vee(self):
        order = topological_sort([(0, 2), (1, 2)])
        assert set(order) == {0, 1, 2}
        assert order.index(0) < order.index(2)
        assert order.index(1) < order.index(2)

    def test_cycle(self):
        with pytest.raises(RuntimeError, match="cycle"):
            topological_sort([("a", "b"), ("b", "c"), ("c", "a")])


class MockRule:
    pass


class TestWorkflow:
    def test_simple(self):
        def nothing():
            pass

        f1 = tempfile.NamedTemporaryFile()
        f2 = tempfile.NamedTemporaryFile()
        f3 = tempfile.NamedTemporaryFile()
        p1 = Path(f1.name)
        p2 = Path(f2.name)
        p3 = Path(f3.name)
        p1.touch()
        p2.touch()
        p3.touch()
        w = Workflow(
            [
                FileRule(input=p1, action=nothing, output=p2),
                FileRule(input=p2, action=nothing, output=p3),
            ]
        )
        assert w.plan() == []

import pytest

from fiat import Rule, Workflow, topological_sort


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


class MockRule(Rule):
    def __init__(self, i, o, stale: bool = False):
        self.input = self._canonize(i)
        self.output = self._canonize(o)
        self.action = None
        self._stale = stale

    def is_stale(self) -> bool:
        return self._stale

    @classmethod
    def _canonize(cls, put):
        if isinstance(put, int):
            return [put]
        elif isinstance(put, list):
            return put
        else:
            raise RuntimeError

    def __repr__(self):
        return f"MockRule(i={self.input}, o={self.output}, stale={self._stale})"


class TestIsDirectSuccessorTo:
    def test_simple(self):
        r0 = MockRule(i=[], o=0)
        r1 = MockRule(i=0, o=1)
        r2 = MockRule(i=1, o=2)

        for a, b in [(r0, r1), (r1, r2)]:
            assert b.is_direct_successor_of(a)

        for a, b in [
            (r0, r0),
            (r0, r2),
            (r1, r0),
            (r1, r1),
            (r2, r0),
            (r2, r1),
            (r2, r2),
        ]:
            assert not b.is_direct_successor_of(a), f"{b} should not succeed {a}"


class TestWorkflow:
    def test_simple(self):
        r0 = MockRule(i=[], o=0, stale=True)
        r1 = MockRule(i=0, o=1, stale=False)
        r2 = MockRule(i=1, o=2, stale=False)

        rules = [r0, r1, r2]
        assert Workflow._rules_to_arcs(rules) == [(0, 1), (1, 2)]

        w = Workflow(rules)
        assert w.plan() == rules

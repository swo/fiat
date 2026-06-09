import pytest

from fiat import topological_sort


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

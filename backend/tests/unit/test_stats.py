import pytest

from echotrace.stats import Z95, wilson


def test_known_value() -> None:
    # 5 of 35 (the 2012 cell of one forum); bounds worked out by hand from the closed form
    lo, hi = wilson(5, 35)
    assert lo == pytest.approx(0.0626, abs=1e-4)
    assert hi == pytest.approx(0.2938, abs=1e-4)


@pytest.mark.parametrize(("k", "n"), [(5, 35), (1, 14), (30, 36), (300, 1000)])
def test_bounds_solve_the_score_equation(k: int, n: int) -> None:
    # Definition of the Wilson interval: each bound p satisfies (k/n - p)^2 = z^2 p (1 - p) / n
    for p in wilson(k, n):
        assert (k / n - p) ** 2 == pytest.approx(Z95**2 * p * (1 - p) / n, rel=1e-9)


def test_zero_and_all_keep_a_width() -> None:
    lo, hi = wilson(0, 10)
    assert lo == 0.0
    assert hi == pytest.approx(0.2775, abs=1e-4)
    lo, hi = wilson(10, 10)
    assert lo == pytest.approx(0.7225, abs=1e-4)
    assert hi == pytest.approx(1.0)


def test_interval_contains_the_proportion_and_narrows_with_n() -> None:
    small = wilson(3, 10)
    large = wilson(300, 1000)
    assert small[0] < 0.3 < small[1]
    assert large[0] < 0.3 < large[1]
    assert large[1] - large[0] < small[1] - small[0]


@pytest.mark.parametrize(("k", "n", "msg"), [(0, 0, "n must"), (-1, 5, "k must"), (6, 5, "k must")])
def test_rejects_bad_counts(k: int, n: int, msg: str) -> None:
    with pytest.raises(ValueError, match=msg):
        wilson(k, n)

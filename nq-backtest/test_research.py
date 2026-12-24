import numpy as np
import pandas as pd
import pytest

from stops import noise_area_stop
from research import N, STRATEGIES, Data, bracket, frame


def fake(days=40, seed=0):
    rng = np.random.default_rng(seed)
    c = 10000 * np.exp(np.cumsum(rng.normal(0, 5e-4, days * N))).reshape(days, N)
    o = np.concatenate([[10000], c.ravel()[:-1]]).reshape(days, N)
    return Data(pd.bdate_range("2020-01-01", periods=days), o, np.maximum(o, c) + 1,
                np.minimum(o, c) - 1, c, rng.integers(50, 500, (days, N)).astype(float))


ALL = STRATEGIES | {"noise_area_stop": lambda D: noise_area_stop(D, 0.15)}


@pytest.mark.parametrize("name", ALL)
def test_no_lookahead(name):
    """Ändert man alles ab Minute `cut` des letzten Tages, bleiben frühere Einstiege gleich."""
    f = ALL[name]
    for seed in range(8):
        A, cut = fake(seed=seed), 200
        o, h, l, c, v = (x.copy() for x in (A.o, A.h, A.l, A.c, A.v))
        for x in (o, h, l, c):
            x[-1, cut:] *= 1.05
        v[-1, cut:] *= 9
        B = Data(A.dates, o, h, l, c, v)
        key = lambda D: [(t[0], t[1], t[3], t[4]) for t in f(D) if t[0] < 39 or t[1] < cut]
        assert key(A) == key(B)


def test_bracket_stop_first_and_costs():
    D = fake()
    D.o[0, :], D.h[0, :], D.l[0, :], D.c[0, :] = 100, 101, 99, 100
    D.h[0, 5], D.l[0, 5] = 200, 50
    t = bracket(D, 0, 0, 1, 90, 120)
    assert t == (0, 0, 5, 1, 100, 90)
    assert frame(D, [t]).net[0] == pytest.approx(-11.225)

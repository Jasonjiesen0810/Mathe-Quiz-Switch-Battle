import numpy as np
import pytest

from strategy import Day, Params, find_long_setup, run, simulate_long

P0 = Params(slippage=0, commission=0)


def make_day(path5, after):
    """Vor 9:30 seitwärts 100-110, danach 5-min-Kerzen (o,h,l,c), danach flache Minuten `after`."""
    m, rows = [], []
    for t in range(180, 570):
        m.append(t); rows.append((105, 110, 100, 105))
    t = 570
    for o, h, l, c in path5:
        for k in range(5):
            m.append(t); t += 1
            rows.append((o, h, l, c) if k == 0 else (c, c, c, c))
    for o, h, l, c in after:
        m.append(t); t += 1
        rows.append((o, h, l, c))
    while t < 960:
        m.append(t); t += 1
        c = rows[-1][3]; rows.append((c, c, c, c))
    return Day("d", np.array(m), *np.array(rows, float).T)


# Sweep bis 95, Reclaim, FVG zwischen 103 (Hoch Kerze 1) und 106 (Tief Kerze 3)
SETUP = [(102, 103, 95, 101), (101, 108, 101, 108), (108, 109, 106, 108)]


def test_setup_levels():
    s = find_long_setup(make_day(SETUP, []), P0)
    assert s == dict(ready=585, limit=106, stop=94.75)


def test_target_is_2r():
    d = make_day(SETUP, [(108, 108, 105, 107), (107, 140, 107, 140)])
    t = simulate_long(d, find_long_setup(d, P0), P0)
    assert t["reason"] == "target" and t["r"] == pytest.approx(2)


def test_stop_wins_when_bar_hits_both():
    d = make_day(SETUP, [(108, 108, 105, 107), (107, 140, 90, 100)])
    t = simulate_long(d, find_long_setup(d, P0), P0)
    assert t["reason"] == "stop" and t["r"] == pytest.approx(-1)


def test_costs_are_charged():
    d = make_day(SETUP, [(108, 108, 105, 107), (107, 107, 90, 100)])
    p = Params(slippage=0.5, commission=0.225)
    t = simulate_long(d, find_long_setup(d, p), p)
    assert t["points"] == pytest.approx(-11.25 - 0.725)


def test_touch_without_trade_through_is_no_fill():
    d = make_day(SETUP, [(108, 108, 106, 107)])
    assert simulate_long(d, find_long_setup(d, P0), P0) is None


def test_no_reclaim_no_trade():
    assert find_long_setup(make_day([(102, 103, 95, 96)] * 5, []), P0) is None


def test_short_mirrors_long():
    d = make_day(SETUP, [(108, 108, 105, 107), (107, 140, 107, 140)])
    f = d.flipped()
    f = Day("d", f.minute, f.o + 300, f.h + 300, f.l + 300, f.c + 300)
    a, b = run([d], P0), run([f], P0)
    assert list(a.side) == [1] and list(b.side) == [-1]
    assert a.r[0] == pytest.approx(b.r[0])


def test_no_lookahead():
    """Kerzen nach dem Signal dürfen das Setup nicht verändern."""
    rng = np.random.default_rng(0)
    d = make_day(SETUP, [])
    s = find_long_setup(d, P0)
    late = d.minute >= s["ready"]
    for x in (d.o, d.h, d.l, d.c):
        x[late] = rng.uniform(50, 200, late.sum())
    assert find_long_setup(d, P0) == s

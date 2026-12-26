"""python3 test/test_detect.py   (needs no data; a few seconds)
Added at the second check, 25 December 2026. The detection of code/detect.py against a slow and plain version of the same rules, on made-up
offers with ties, absent sellers and repeated offers. It stops at the first difference."""
import os
import sys

import numpy as np
from scipy.stats import spearmanr

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "code"))
import detect  # noqa: E402

AMAZON = 0


def plain(offers):
    """offers: rows (moment, seller, price). seller -> (changes, [(rho, p) against the lowest, Amazon, second lowest])"""
    book = {}
    for t, s, p in offers:
        now = book.setdefault(t, {})
        now[s] = min(p, now.get(s, p))
    out = {}
    for s in {o[1] for o in offers}:
        own = [(t, book[t][s]) for t in sorted(book) if s in book[t]]
        pairs = [[], [], []]
        for t, p in own:
            others = sorted(v for k, v in book[t].items() if k != s)
            if others:
                pairs[0].append((p, others[0]))
            if s != AMAZON and AMAZON in book[t]:
                pairs[1].append((p, book[t][AMAZON]))
            if len(others) > 1:
                pairs[2].append((p, others[1]))
        res = []
        for x in pairs:
            a, b = zip(*x) if x else ((), ())
            res.append(tuple(spearmanr(a, b)) if len(x) > 2 and len(set(a)) > 1 and len(set(b)) > 1 else (np.nan, np.nan))
        out[s] = (sum(x[1] != y[1] for x, y in zip(own, own[1:])), res)
    return out


g, compared = np.random.default_rng(3089), 0
for trial in range(40):
    base, offers = 1000, []
    for t in range(60):
        base += int(g.integers(-3, 4))
        for s in range(6):
            if g.random() < 0.75:
                for _ in range(1 + (g.random() < 0.2)):
                    offers.append((t, s, base + int(g.integers(0, 4))))
    offers = [offers[i] for i in g.permutation(len(offers))]
    e, s, p = (np.array(x) for x in zip(*offers))
    truth = plain(offers)
    ours = {k: (c, r) for k, c, r in detect.product(e, s, p, AMAZON, low=10)[0]}
    assert set(ours) == {k for k, v in truth.items() if v[0] >= 10}, "other sellers in trial %d" % trial
    for k, (c, r) in ours.items():
        assert c == truth[k][0], "other number of changes in trial %d" % trial
        assert np.allclose(r, truth[k][1], atol=1e-9, equal_nan=True), "other correlation in trial %d" % trial
        compared += 1
print("passed: %d made-up series, the same changes, correlations and p values" % compared)

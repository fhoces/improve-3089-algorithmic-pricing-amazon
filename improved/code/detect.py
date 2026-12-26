"""Step 2. The detection of Section 5.1: each seller's prices of a product against the lowest price, the second lowest price and Amazon's price."""
import numpy as np
from scipy.stats import rankdata, t as student

TARGETS = ("lowest", "amazon", "second")


def spearman(a, b):
    """Rank correlation and its two-sided p value; nan when one of the two never changes."""
    n = len(a)
    if n < 3:
        return np.nan, np.nan
    x, y = rankdata(a), rankdata(b)
    x, y = x - x.mean(), y - y.mean()
    d = np.sqrt((x @ x) * (y @ y))
    if d == 0:
        return np.nan, np.nan
    r = max(-1.0, min(1.0, float(x @ y / d)))
    if abs(r) == 1:
        return r, 0.0
    return r, float(2 * student.sf(abs(r) * np.sqrt((n - 2) / (1 - r * r)), n - 2))


def changes(p, steady=False):
    """Number of samples whose price differs from the one before. steady: the new price must stay for at least two samples."""
    if len(p) < 2:
        return 0
    if not steady:
        return int((p[1:] != p[:-1]).sum())
    start = np.r_[0, np.flatnonzero(p[1:] != p[:-1]) + 1]
    length = np.diff(np.r_[start, len(p)])
    q = p[start][length >= 2]
    return int((q[1:] != q[:-1]).sum())


def product(epoch, sid, price, amazon, low=10, steady=False, with_self=False, other=None, repeated="lowest"):
    """All sellers of one product with at least `low` changes. Yields (sid, changes, [(rho, p) for each target]).
    other: the target prices of another product, (lowest, second, Amazon), for a test that must fail."""
    # one price for each seller and sample: the lowest total price. repeated: another offer, only for test/diagnostics.py (second check, 25 December 2026)
    line = np.arange(len(price))
    o = np.lexsort(({"lowest": price, "highest": -price, "first": line, "last": -line}[repeated], sid, epoch))
    e, s, p = epoch[o], sid[o], price[o]
    first = np.r_[True, (e[1:] != e[:-1]) | (s[1:] != s[:-1])]
    e, s, p = e[first], s[first], p[first].astype(np.float64)
    moment = np.cumsum(np.r_[True, e[1:] != e[:-1]]) - 1
    m = moment[-1] + 1
    # the three lowest prices of each sample, with the sellers of the first two
    o = np.lexsort((s, p, moment))
    start = np.searchsorted(moment, np.arange(m))
    size = np.diff(np.r_[start, len(p)])
    best = [np.where(size > k, p[o[np.minimum(start + k, len(p) - 1)]], np.nan) for k in range(3)]
    who = [np.where(size > k, s[o[np.minimum(start + k, len(p) - 1)]], -1) for k in range(2)]
    amz = np.full(m, np.nan)
    a = s == amazon
    amz[moment[a]] = p[a]
    by = np.lexsort((moment, s))
    cuts = np.r_[0, np.flatnonzero(s[by][1:] != s[by][:-1]) + 1, len(by)]
    ids = s[by][cuts[:-1]]
    out = []
    for i, k in enumerate(ids):
        rows = by[cuts[i]:cuts[i + 1]]
        if len(rows) <= low:
            continue
        own, at = p[rows], moment[rows]
        c = changes(own, steady)
        if c < low:
            continue
        if other is not None:
            n = min(len(own), len(other[0]))
            own, series = own[:n], (other[0][:n], other[2][:n], other[1][:n])
        elif with_self:
            series = (best[0][at], amz[at] if k != amazon else np.full(len(at), np.nan), best[1][at])
        else:
            is1, is2 = who[0][at] == k, who[1][at] == k
            lowest = np.where(is1, best[1][at], best[0][at])
            second = np.where(is1 | is2, best[2][at], best[1][at])
            series = (lowest, amz[at] if k != amazon else np.full(len(at), np.nan), second)
        res = []
        for q in series:
            ok = ~np.isnan(q)
            res.append(spearman(own[ok], q[ok]))
        out.append((int(k), c, res))
    targets = (best[0], best[1], amz)
    return out, targets

"""python3 code/run_all.py <amazon_data.tar.gz> [<out folder> [<work folder>]]
From the authors' posted crawl of prices on Amazon to the sellers that look like algorithms (Table 2). Rules: log/frozen.txt.
Needs 6 GB of memory, 4 GB of free disk in the work folder and about 15 minutes."""
import calendar
import json
import os
import shutil
import sys
import tarfile
from collections import defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import detect  # noqa: E402
import parse_crawls  # noqa: E402

ARCHIVE = sys.argv[1] if len(sys.argv) > 1 else sys.exit(__doc__)
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(HERE), "out")
WORK = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(HERE), "work")
if not os.path.exists(ARCHIVE):
    raise SystemExit("STOP: the archive amazon_data.tar.gz is missing. Its address is in inputs/SOURCES.tsv.")
os.makedirs(OUT, exist_ok=True)
START = calendar.timegm((2014, 9, 15, 0, 0, 0))
PRINTED = {("lowest", 10): (726, 544), ("lowest", 20): (426, 408), ("amazon", 10): (297, 277), ("amazon", 20): (176, 183),
           ("second", 10): (721, 494), ("second", 20): (425, 370), ("total", 10): (918, 678), ("total", 20): (543, 513)}


class Crawl:
    """The rows of one crawl, sorted by product."""

    def __init__(self, name):
        d = os.path.join(WORK, name)
        if not os.path.exists(os.path.join(d, "rows.json")):
            parse_crawls.main(ARCHIVE, WORK)
        read = lambda f, t: np.fromfile(os.path.join(d, f + ".bin"), t)
        self.rows = json.load(open(os.path.join(d, "rows.json")))
        self.sellers = open(os.path.join(d, "sids.txt")).read().split("\n")[:-1]
        self.products = open(os.path.join(d, "pids.txt")).read().split("\n")[:-1]
        pid = read("pid", np.uint16)
        order = np.argsort(pid, kind="stable").astype(np.int32)
        self.cut = np.searchsorted(pid[order], np.arange(len(self.products) + 1))
        del pid
        self.epoch, self.sid = read("epoch", np.int32)[order], read("sid", np.int32)[order]
        self.price, self.ship = read("price", np.int32)[order], read("ship", np.int32)[order]
        self.amazon = self.sellers.index("amazon")

    def scan(self, since=0, item_only=False, seen=None, shuffled=False, **kw):
        """rows (seller, product, changes, rho and p for the three targets)"""
        out, keep = [], []
        for j in range(len(self.products)):
            a, b = self.cut[j], self.cut[j + 1]
            e, s, p, h = self.epoch[a:b], self.sid[a:b], self.price[a:b], self.ship[a:b]
            ok = (e >= since) & (p > 0) & (h >= 0)
            if not ok.any():
                continue
            e, s = e[ok], s[ok]
            q = p[ok].astype(np.int64) + (0 if item_only else h[ok])
            if seen is not None:
                seen.update(self.sellers[x] for x in np.unique(s))
            if shuffled:
                keep.append((j, e, s, q, detect.product(e, s, q, self.amazon, low=10 ** 9)[1]))
                continue
            for k, c, r in detect.product(e, s, q, self.amazon, **kw)[0]:
                out.append((self.sellers[k], self.products[j], c, *[v for x in r for v in x]))
        if shuffled:                     # every product gets the target prices of another one
            g = np.random.default_rng(3089)
            shift = g.permutation(len(keep))
            for i, (j, e, s, q, _) in enumerate(keep):
                other = keep[shift[i] if shift[i] != i else (i + 1) % len(keep)][4]
                for k, c, r in detect.product(e, s, q, self.amazon, other=other, **kw)[0]:
                    out.append((self.sellers[k], self.products[j], c, *[v for x in r for v in x]))
        return out


def found(rows, threshold, rho=0.7):
    """target -> (sellers, products)"""
    S, P = defaultdict(set), defaultdict(set)
    for r in rows:
        if r[2] < threshold:
            continue
        for i, name in enumerate(detect.TARGETS):
            if r[3 + 2 * i] >= rho and r[4 + 2 * i] <= 0.05:
                S[name].add(r[0]); P[name].add(r[1])
                S["total"].add(r[0]); P["total"].add(r[1])
    return S, P


def rule(sellers, posted):
    share = len(sellers & posted) / len(posted)
    a, b = abs(len(sellers) / 543 - 1) <= 0.04, share >= 0.9
    return a, b, "%d sellers, %.1f percent of the posted list" % (len(sellers), 100 * share)


def main():
    with tarfile.open(ARCHIVE, "r:gz") as tar:
        posted = set(tar.extractfile("susp_sids_all_with_amazon.txt").read().decode().split())
    lines = []

    def say(x=""):
        lines.append(x)
        print(x, flush=True)

    crawls, seen = [Crawl("crawl1"), Crawl("crawl2")], set()
    both = lambda **kw: crawls[0].scan(since=START, **kw) + crawls[1].scan(**kw)
    base = both(seen=seen)
    S, P = found(base, 20)
    a, b, text = rule(S["total"], posted)
    say("MAIN NUMBER, threshold 20, all targets, both crawls: ours %d, paper 543" % len(S["total"]))
    say("%s (a) within 4 percent of 543" % ("passed" if a else "FAILED"))
    say("%s (b) at least 90 percent of the authors' posted list of 543 sellers are among ours: %d (%s)" % ("passed" if b else "FAILED", len(S["total"] & posted), text))
    say("       ours that are not in the posted list: %d" % len(S["total"] - posted))
    say()
    say("TABLE 2: sellers and products, ours and printed")
    with open(os.path.join(OUT, "table2.tsv"), "w") as f:
        f.write("target\tthreshold\tsellers\tsellers_printed\tproducts\tproducts_printed\n")
        for (name, th), (x, y) in PRINTED.items():
            s, p = found(base, th)
            row = (name, th, len(s[name]), x, len(p[name]), y)
            f.write("\t".join(map(str, row)) + "\n")
            say("       %-7s threshold %d: sellers %d (%d), products %d (%d)" % row)
    active = {r[0] for r in base if r[2] >= 20}
    say("       detected, percent of all %d sellers: %.1f (paper 2.4); of the %d sellers with 20 or more changes: %.0f (paper 38)" % (
        len(seen), 100 * len(S["total"]) / len(seen), len(active), 100 * len(S["total"]) / len(active)))
    miss = posted - S["total"]
    say("       the %d posted sellers that ours lacks: %d with 20 or more changes and a correlation below 0.7, %d with 10 to 19 changes, %d with fewer or with no offer in the periods used" % (
        len(miss), len(miss & active), len((miss & {r[0] for r in base}) - active), len(miss - {r[0] for r in base})))
    say()
    say("TESTS THAT MUST MISS THE RULE")
    wrong = {"T1 threshold 10": found(base, 10)[0]["total"], "T2 only Amazon's price as target": S["amazon"], "T3 correlation of 0.5": found(base, 20, 0.5)[0]["total"],
             "T4 target prices of another product": found(both(shuffled=True, low=20), 20)[0]["total"]}
    for k, s in wrong.items():
        x, y, text = rule(s, posted)
        say("%s %-40s %s" % ("passed" if not (x and y) else "FAILED", k, text))
    say()
    say("VARIANTS, never swapped in")
    for k, r in (("V1 the whole file of Crawl1, from 3 August", crawls[0].scan(low=20) + crawls[1].scan(low=20)), ("V2 item price without shipping", both(item_only=True, low=20)),
                 ("V3 changes that stay for two samples", both(steady=True, low=20)), ("V4 lowest price with the seller himself", both(with_self=True, low=20))):
        say("       %-45s %s" % (k, rule(found(r, 20)[0]["total"], posted)[2]))
    shutil.copy(os.path.join(HERE, "choices.tsv"), os.path.join(OUT, "choices.tsv")) if os.path.exists(os.path.join(HERE, "choices.tsv")) else None
    open(os.path.join(OUT, "checks.txt"), "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()

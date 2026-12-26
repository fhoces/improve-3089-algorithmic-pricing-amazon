"""python3 test/diagnostics.py <amazon_data.tar.gz> <out folder> <work folder>
Written after the main number was seen. It looks at the miss; nothing here replaces the main result."""
import os
import sys
import tarfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "code"))
import run_all as R  # noqa: E402

with tarfile.open(R.ARCHIVE, "r:gz") as tar:
    posted = set(tar.extractfile("susp_sids_all_with_amazon.txt").read().decode().split())
lines, all_seen, crawls = [], set(), {}
detected = {}
for name, since in (("crawl1", R.START), ("crawl2", 0)):
    c, seen = R.Crawl(name), set()
    crawls[name] = c
    rows = c.scan(since=since, seen=seen)
    s, p = R.found(rows, 20)
    active = {r[0] for r in rows if r[2] >= 20}
    detected[name] = s["total"]
    all_seen |= seen
    lines.append("%s: %d products, %d sellers, %d of them with 20 or more changes; detected %d sellers (%.1f percent of all, %.0f percent of the active) on %d products; %d of them are in the posted list"
                 % (name, len(c.products), len(seen), len(active), len(s["total"]), 100 * len(s["total"]) / len(seen), 100 * len(s["total"]) / len(active), len(p["total"]), len(s["total"] & posted)))
    lines.append("        posted sellers that appear in this crawl: %d" % len(posted & seen))
gone = posted - all_seen
# corrected at the second check, 25 December 2026: these sellers were called "in neither crawl"; they are in the file of the first crawl, before the start
lines.append("posted sellers with no offer in the periods used: %d; of them in the file of the first crawl, before 15 September 2014: %d" % (len(gone), len(gone & set(crawls["crawl1"].sellers))))
lines.append("detected in both crawls: %d" % len(detected["crawl1"] & detected["crawl2"]))
lines.append("the printed 543 sellers and 2.4 percent mean about %d sellers in all; the posted files hold %d" % (round(543 / .024, -2), len(all_seen)))
# added at the second check, 25 December 2026: a seller with several offers for a product at one moment
for pick in ("first", "last", "highest"):
    s = R.found(crawls["crawl1"].scan(since=R.START, low=20, repeated=pick) + crawls["crawl2"].scan(low=20, repeated=pick), 20)[0]["total"]
    lines.append("repeated offers of a seller, the %s one instead of the lowest: %d sellers, %.1f percent of the posted list" % (pick, len(s), 100 * len(s & posted) / len(posted)))
open(os.path.join(R.OUT, "diagnostics.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))

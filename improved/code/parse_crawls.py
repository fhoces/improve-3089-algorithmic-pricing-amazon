"""Step 1. Read the two crawl files out of the authors' archive, without unpacking it, into compact arrays.

usage: python3 -I code/parse_crawls.py <amazon_data.tar.gz> <work folder>

Kept columns (README of the archive): 1 pid, 2 epoch, 3 sid, 4 price, 8 shipping.
Money is kept in whole cents, so that sums and ties are exact. No row is dropped here.
"""
import json, sys, tarfile, time
from pathlib import Path
import numpy as np
import pandas as pd

COLS = {0: "pid", 1: "epoch", 2: "sid", 3: "price", 7: "ship"}


def parse(stream, out):
    out.mkdir(parents=True, exist_ok=True)
    pids, sids, n, n_odd, t = {}, {}, 0, 0, time.time()
    files = {k: open(out / f"{k}.bin", "wb") for k in ("pid", "epoch", "sid", "price", "ship")}
    reader = pd.read_csv(stream, sep="\t", header=None, usecols=list(COLS), quoting=3, chunksize=4_000_000,
                         dtype={0: str, 1: np.int64, 2: str, 3: np.float64, 7: np.float64}, na_filter=False)
    for c in reader:
        c.columns = [COLS[i] for i in c.columns]
        for name, table, kind in (("pid", pids, np.uint16), ("sid", sids, np.int32)):
            codes, values = pd.factorize(c[name].to_numpy())
            look = np.array([table.setdefault(v, len(table)) for v in values])
            files[name].write(look[codes].astype(kind).tobytes())
        files["epoch"].write(c.epoch.to_numpy().astype(np.int32).tobytes())
        for name in ("price", "ship"):
            cents = c[name].to_numpy() * 100
            whole = np.rint(cents)
            odd = (np.abs(cents - whole) > 0.01) | (whole > 2**31 - 1)
            for i in np.flatnonzero(odd)[:20]:
                print(out.name, name, "odd value", c.pid.iloc[i], c.epoch.iloc[i], c.sid.iloc[i], c[name].iloc[i], flush=True)
            n_odd += int(odd.sum())
            whole[whole > 2**31 - 1] = 0
            files[name].write(whole.astype(np.int32).tobytes())
        n += len(c)
    for f in files.values():
        f.close()
    (out / "pids.txt").write_text("\n".join(pids) + "\n")
    (out / "sids.txt").write_text("\n".join(sids) + "\n")
    (out / "rows.json").write_text(json.dumps({"rows": n, "products": len(pids), "sellers": len(sids), "values not in whole cents": n_odd}))
    print(out.name, n, "rows", len(pids), "products", len(sids), "sellers", round(time.time() - t), "s", flush=True)


def main(archive, work):
    with tarfile.open(archive, "r:gz") as tar:
        for m in tar:
            if m.name in ("crawl1.txt", "crawl2.txt"):
                parse(tar.extractfile(m), Path(work) / m.name[:-4])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

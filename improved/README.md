# Algorithmic pricing on Amazon (Chen, Mislove and Wilson, 2016): the detection, written from the paper

What was found and how it was checked: [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

- `code/run_all.py`: from the authors' archive to Table 2, the checks, the wrong versions and the variants.
- `code/parse_crawls.py`: reads the two crawl files without unpacking the archive.
- `code/detect.py`: the detection of Section 5.1.
- `test/test_detect.py`: the detection against a plain version of the same rules, on made-up offers. It needs no data.
- `test/diagnostics.py`: a look at the difference from the paper, written after the result.
- `log/frozen.txt`: the target, the match rule and the choices, fixed before any result.
- `out/`: our numbers. `inputs/SOURCES.tsv`: the one input, its address and its hash.

Run, with `amazon_data.tar.gz` in `inputs/` (Python 3.11, numpy, pandas, scipy; 6 GB of memory, 4 GB of free disk):

    python3 code/run_all.py inputs/amazon_data.tar.gz
    python3 test/diagnostics.py inputs/amazon_data.tar.gz out work
    python3 test/test_detect.py

The folder `work` holds the parsed offers. It can be deleted afterwards. `run_all.py` ends normally when the main number misses: read `out/checks.txt`.

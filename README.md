# Improvement of "An Empirical Analysis of Algorithmic Pricing on Amazon Marketplace" (Chen, Mislove and Wilson)

Proceedings of the 25th International Conference on World Wide Web, 2016, pp. 1339-1349.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper by the census project, that finds the sellers whose
prices follow a rival's price. It runs on the prices that the authors posted. The main number does not come out: 784 sellers against the 543 of the paper. Everything is in `improved/`. It holds none of the authors' materials, no data, and no seller or product is named.

## Where to get the original materials

- **The paper**: https://doi.org/10.1145/2872427.2883089
- **The authors' data** (public, no account, 0.9 GB, no licence stated): https://personalization.ccs.neu.edu/static/archive/amazon_data.tar.gz , linked on their project page,
  https://personalization.ccs.neu.edu/Projects/Amazon/ . No code was found there.

## Running

Python 3.11 with numpy, pandas and scipy, 6 GB of memory and 4 GB of free disk. From `improved/`, with the archive in `inputs/`:

    python3 code/run_all.py inputs/amazon_data.tar.gz                       # Table 2 and the checks, about 15 minutes
    python3 test/diagnostics.py inputs/amazon_data.tar.gz out work          # a look at the difference, about three minutes
    python3 test/test_detect.py                                             # made-up offers, no data, a few seconds

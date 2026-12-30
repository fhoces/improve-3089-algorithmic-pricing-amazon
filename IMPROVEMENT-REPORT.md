# Improvement report: sellers that look like algorithms on Amazon

| | |
|---|---|
| Study | An Empirical Analysis of Algorithmic Pricing on Amazon Marketplace |
| Authors | Le Chen, Alan Mislove and Christo Wilson, 2016 |
| Version used | Proceedings of the 25th International Conference on World Wide Web, pp. 1339-1349, https://doi.org/10.1145/2872427.2883089 |
| Census score before | 3 of 6: code not published. The authors posted the crawled prices and the list of detected sellers |
| Census score after | 4 of 6: code written by the census project runs from the posted prices, and the main number does not come out; mark "our code" |
| Date | 25 December 2026 |
| Done by | Claude Opus 5.6 (search, code, checks, report, and a second check by a separate agent), under the census project's improvement protocol |
| Cost | 3.41 dollars at API list prices: 1.14 for the searches, the code and its checks and 2.27 for the second check and this repository |

## 1. Summary
The authors followed prices on Amazon and found 543 sellers whose prices move as if set by an algorithm. They posted the prices and no code. This work adds the code for the detection, written from the paper. On the posted files it finds 784 sellers. The two shares that
the paper prints are near: 2.6 percent of all sellers (paper 2.4) and 37 percent of the sellers with many price changes (paper 38). The posted file of the first crawl holds more products than the paper names, and the paper does not list its products.

## 2. What the authors published
- Their project page, https://personalization.ccs.neu.edu/Projects/Amazon/ , links one archive: the offers seen in the two crawls (189 and 21 million rows), a list of 543 detected sellers, a list of sellers with the Prime mark and a readme. It holds no code. The page
  and the paper say that the code is available.
- Searched on 18 and 25 December 2026: the project page, the publisher's page (no supplement), GitHub and DataCite. No code was found.

## 3. What was improved
- **Reading the crawls** (`code/parse_crawls.py`): 210 million offers, turned into compact tables.
- **The detection** (`code/detect.py`), as Section 5.1 describes it. For each seller and product it compares the seller's price over time with the lowest price of the others, the second lowest, and Amazon's price. A seller counts when the rank correlation is 0.7 or more, with a p value
  of at most 0.05, and the price changed at least 20 times.
- **Table 2 and the checks** (`code/run_all.py`).

## 4. How it was checked
The target, the match rule and the choices were written down before any correlation was computed (`log/frozen.txt`). The rule had two parts: a count within 4 percent of 543, and at least 90 percent of the authors' posted sellers among ours.

| Check | Ours | Paper | Result |
|---|---|---|---|
| Detected sellers, 20 or more changes (main) | 784 | 543 | misses, too many |
| Sellers of the authors' posted list among ours | 401 (74 percent) | 543 | falls short |
| Detected sellers, 10 or more changes | 1,269 | 918 | misses, too many |
| Share of all sellers | 2.6 percent | 2.4 percent | near |
| Share of the sellers with 20 or more changes | 37 percent | 38 percent | near |
| Order of the targets: lowest and second lowest price near each other, Amazon's price well below | 569, 596, 287 | 426, 425, 176 | same picture |

All 16 cells of Table 2 are in `out/table2.tsv`.

**Second check, 25 December 2026.** A separate agent wrote the detection again from the paper and the frozen rules, in another language, before it saw this code. It read the authors' archive directly. It finds the same 784 sellers, the same 16 cells of Table 2, the same two shares
and the same 401 posted sellers. The check corrected one statement: five posted sellers had been described as absent from both files, and they are in the file of the first crawl before 15 September. It also added the test on made-up offers and the counts for repeated offers. A
planted error in the second lowest price stops that test. On the posted data the same error gives 816 sellers and still a miss, so the comparison with the paper alone would not have shown it. No choice and no main number changed.

**What we know about the miss.** The paper names 837 products and dates from 15 September 2014 for its first crawl. The posted file holds 1,180 products and begins on 3 August. The printed 543 sellers and 2.4 percent mean about 22,600 sellers in all; the posted files hold 29,720 in
the periods of the paper. So the posted data are larger than the sample of the paper, and no column tells which products belong to it. This can explain a part of the surplus. It does not explain the 142 posted sellers that our code does not detect: 72 of them have
enough price changes and a lower correlation, 34 have 10 to 19 changes, and 36 have fewer or have no offer in the periods used. Five of these 36 appear only before 15 September, in the file of the first crawl. So the posted list seems to rest also on offers from before the first day
that the paper states. With the whole file, 83 percent of the posted list are found and 896 sellers are detected. The start of the period therefore explains a part of the missing sellers and not the surplus. Some choice in the detection must differ too.

Four wrong versions were run, and all miss the rule: a threshold of 10 changes, only Amazon's price as a target, a correlation of 0.5, and the target prices of another product drawn at random. Because the main version misses too, these four show only that the numbers move (1,269, 287, 1,160 and 216 sellers). The last one still detects 216 sellers, so a rank correlation of 0.7 over
a long series also happens by chance when prices drift.

## 5. What it does not do
- It does not give the printed number, and it does not settle which choice of the authors differs from ours.
- It does not show an error of the authors.
- It does not collect prices again. It does not cover the rest of the paper: the Buy Box, the competition among sellers, and how the detected sellers do.

## 6. Choices the paper does not state
The full list is in `out/choices.tsv`. Those that matter:

- **Which products.** All products of the posted files.
- **Two offers of one seller at the same moment.** The lowest one counts. With the first one listed, 773 sellers are detected; with the last, 737; with the highest, 727.
- **What counts as a price change.** Any difference from the seller's price at the sample before. The paper describes short flickers of prices and does not say whether they are removed. When only changes count that stay for two samples, 672 sellers are detected.
- **The start of the first crawl.** The first day that the paper states. With the whole posted file, 896 sellers are detected, and 83 percent of the authors' posted list are among them.

## 7. How to get the data
One public file, no account: `amazon_data.tar.gz` (0.9 GB), https://personalization.ccs.neu.edu/static/archive/amazon_data.tar.gz . Its date and hash are in `inputs/SOURCES.tsv`. No licence is stated, so nothing of it is copied here, and no seller is named.

## 8. How to run it
Python 3.11 with numpy 1.26.4, pandas 2.2.3 and scipy 1.13.1. From the folder `improved/`:

    python3 code/run_all.py inputs/amazon_data.tar.gz
    python3 test/diagnostics.py inputs/amazon_data.tar.gz out work
    python3 test/test_detect.py

The first command takes about 15 minutes, 6 GB of memory and 4 GB of free disk (in the folder `work`). The second takes about three minutes. The third needs no data.

## 9. Files
There is no folder with files of the authors.

- `code/`: `run_all.py` (everything), `parse_crawls.py` (reads the archive), `detect.py` (the detection), `choices.tsv`.
- `test/diagnostics.py`: a look at the miss, written after the result.
- `test/test_detect.py`: the detection against a plain version of the same rules, on made-up offers.
- `inputs/SOURCES.tsv`: the input and where it comes from.
- `log/frozen.txt`: the target, the match rule and the choices, fixed before any result.
- `out/`: `checks.txt`, `table2.tsv`, `diagnostics.txt` and `choices.tsv`.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 4 of 6, does not change.

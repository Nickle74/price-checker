"""The bottles worth photographing next, biggest sellers first.

Ranked on the item's own 52-week nine-litre cases, not the brand's, so a dead
size of a big brand does not outrank a bottle that actually moves. Names each
file by the UPC, so a supplied photograph files itself.

    python next_missing.py          # the next ten, and the full CSV
    python next_missing.py 30       # the next thirty

Writes "Top missing by volume.csv" beside the app. That file carries case
volumes and average retail, so it stays on this machine -- it is gitignored,
and the shareable version for the Drive folder comes from

    python tools\\duet\\make_worklist.py

which drops both of those columns. "Missing" here means no published file at
all. It is not the same as the coverage report's count, which also counts the
fourteen bottles in the bank that have no UPC to name a file with, and says
nothing about the ones whose photograph is published but poor.
"""

import csv
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
BANK = os.path.join(APP, "docs", "data", "bottles.js")
IMG = os.path.join(APP, "docs", "img")
OUT = os.path.join(APP, "Top missing by volume.csv")

COLUMNS = ["rank", "nine_l_cases_52wk", "brand", "product", "size",
           "avg_retail", "category", "filename_to_use"]


def missing():
    src = io.open(BANK, encoding="utf-8").read()
    bottles = json.loads(
        re.search(r"window\.BOTTLES = (\[.*?\]);", src, re.S).group(1))
    published = {os.path.splitext(f)[0] for f in os.listdir(IMG)}
    out = [b for b in bottles if b.get("u") and b["u"] not in published]
    out.sort(key=lambda b: -(b.get("v") or 0))
    return out


def main():
    rows = missing()

    with io.open(OUT, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(COLUMNS)
        for i, b in enumerate(rows, 1):
            w.writerow([i, b.get("v"), b["b"], b["n"], b["s"], b["p"], b["c"],
                        b["u"] + ".jpg"])

    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    print("%d bottles have no photograph. The next %d:\n" % (len(rows), n))
    for i, b in enumerate(rows[:n], 1):
        print("%2d. %-46s %-7s %6s cases   %s.jpg"
              % (i, b["n"][:46], b["s"], b.get("v"), b["u"]))
    print("\nfull list: %s" % OUT)


if __name__ == "__main__":
    main()

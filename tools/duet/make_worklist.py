"""The shareable half of the missing list, for the Drive folder.

"Top missing by volume.csv" carries nine_l_cases_52wk and avg_retail. Both
come out of the price file, both are confidential, and the Drive folder is
shared -- so neither goes up there. Nothing about finding a photograph of a
bottle needs to know what it sells or what it costs.

What stays is the filename, the brand, the product, the size and the UPC.
Priority order is kept, so the valuable bottles are still at the top; the
numbers behind that order are not.

    python next_missing.py              # first, to refresh the source
    python tools\\duet\\make_worklist.py

Then copy "bottle shots wanted.csv" into the Drive folder.
"""

import csv
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(APP, "Top missing by volume.csv")
OUT = os.path.join(HERE, "bottle shots wanted.csv")

COLUMNS = ["filename", "brand", "product", "size", "upc", "note"]

# Searched by hand already and not found anywhere in the retail corpus. Left on
# the list because they are the three biggest sellers without a photograph and
# that should stay visible -- but flagged, so Duet gives up fast instead of
# spending the morning on them, and so a blank against these reads as a known
# dead end rather than a job half done. They need a shelf photograph.
KNOWN_HARD = {
    "850332003640",   # Royal Rooster Vodka 1.75L
    "087647112334",   # John Barr Black Scotch 1.75L
    "088352125008",   # Salvador's Orange Margarita 1.75L
}


def main():
    if not os.path.exists(SRC):
        print("no %s" % SRC)
        print("run next_missing.py first")
        return 1

    rows = list(csv.DictReader(io.open(SRC, encoding="utf-8-sig")))
    out = []
    for r in rows:
        upc = r["filename_to_use"].rsplit(".", 1)[0]
        out.append({
            "filename": upc + ".jpg",
            "brand": r["brand"],
            "product": r["product"],
            "size": r["size"],
            "upc": upc,
            "note": ("searched by hand already, probably not online"
                     if upc in KNOWN_HARD else ""),
        })

    with io.open(OUT, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(out)

    leaked = {"nine_l_cases_52wk", "avg_retail"} & set(COLUMNS)
    assert not leaked, "confidential column in the shared worklist: %s" % leaked

    print("%d rows -> %s" % (len(out), OUT))
    print("\nColumns: %s" % ", ".join(COLUMNS))
    print("No case volumes and no retail prices. Copy this one to Drive,")
    print("never \"Top missing by volume.csv\" itself.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

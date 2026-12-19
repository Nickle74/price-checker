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
NEEDSHOT = os.path.join(APP, "docs", "data", "needshot.js")
AUDIT = os.path.join(APP, "Photo Audit", "photo_audit.csv")

# How deep to go for the start screen's bottle. Twenty keeps every
# candidate a bottle most people have seen on a shelf.
HERO_POOL = 20

# The start screen's slot is tall and narrow, beside the headline. A
# landscape picture fitted into it shrinks to a stamp -- the Surfside
# carton is 593x400 and drew 62x42 in a box 126 tall. Keeping the pool
# portrait costs two of the nineteen and nothing else; the widest kept is
# Smirnoff at 0.56, which still fills the slot.
HERO_MAX_ASPECT = 0.75

COLUMNS = ["rank", "nine_l_cases_52wk", "brand", "product", "size",
           "avg_retail", "category", "filename_to_use"]


def bank():
    """Every bottle, as the app sees them. bottles.js holds two globals, so
    the regex has to stop at the first one."""
    src = io.open(BANK, encoding="utf-8").read()
    return json.loads(
        re.search(r"window\.BOTTLES = (\[.*?\]);", src, re.S).group(1))


def missing():
    published = {os.path.splitext(f)[0] for f in os.listdir(IMG)}
    out = [b for b in bank() if b.get("u") and b["u"] not in published]
    out.sort(key=lambda b: -(b.get("v") or 0))
    return out


def hero_upcs(shots):
    """The pool the start screen draws its bottle from: the biggest sellers
    whose photograph is a clean cut-out.

    Cut-out specifically, not merely "not poor". Everywhere else in the app a
    photograph sits on a light plate, so one carrying its own white -- 44 of
    them do -- blends in and nobody can tell the difference. The start screen
    is the one place a shot stands on the page's own background with nothing
    behind it, and there that photograph would be a white rectangle floating
    beside the headline. On a dark theme it would glare.

    Today this drops exactly one of the top 20, the High Noon 12-pack, which
    happens also to be the only wide carton among them. The list is written
    out rather than worked out on the phone because only the audit knows
    which photographs are cut-outs, and the audit does not ship.
    """
    ranked = sorted(bank(), key=lambda b: -(b.get("v") or 0))
    out = []
    for b in ranked[:HERO_POOL]:
        kind, w, h = shots.get(b.get("u"), (None, 0, 0))
        if kind != "cut-out":
            continue
        if not h or w / h > HERO_MAX_ASPECT:
            continue
        out.append(b["u"])
    return out


def poor_upcs():
    """UPCs the audit rates poor, so the app can offer to replace them.

    Only "opaque, boxed", which is what coverage_report counts as poor: a
    published photograph that draws a rectangle on the card instead of a
    bottle. Jack Daniel\'s Black is two of them and 87,000 cases.

    The audit is a FILE, and a photograph replaced since it ran still carries
    its old verdict. That has bitten this project once already -- twenty
    bottles reported poor against an audit written before any of them were
    filed. So this refuses to ship verdicts it can see are out of date rather
    than putting stale ones on a phone.
    """
    if not os.path.exists(AUDIT):
        print("no photo_audit.csv; shipping no poor list")
        return [], "missing", {}

    cut = os.path.getmtime(AUDIT)
    newer = [f for f in os.listdir(IMG)
             if os.path.getmtime(os.path.join(IMG, f)) > cut]
    if newer:
        print("WARNING: %d published photograph%s newer than the audit."
              % (len(newer), "" if len(newer) == 1 else "s"))
        print("Shipping no poor list rather than a stale one. Run "
              "photo_audit.py, then this again.")
        return [], "stale", {}

    out, shots = [], {}
    with io.open(AUDIT, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if not r.get("upc12"):
                continue
            try:
                wh = (float(r.get("published_w") or 0),
                      float(r.get("published_h") or 0))
            except ValueError:
                wh = (0.0, 0.0)
            shots[r["upc12"]] = (r.get("kind"), wh[0], wh[1])
            if r.get("kind") == "opaque, boxed":
                out.append(r["upc12"])
    return out, "ok", shots


def write_needshot(rows):
    """What the app needs to know about photographs: which bottles have none,
    and which have one that is not worth keeping.

    The phone cannot ask this machine, so both lists ship with the app. It is
    only UPCs -- everything else about those bottles is already in bottles.js,
    which the app precaches, so this stays a few kB and works with no signal.

    Regenerate it whenever photographs are filed, or the app will offer to
    shoot bottles that already have one.
    """
    ids = [b["u"] for b in rows if b.get("u")]
    poor, state, shots = poor_upcs()
    hero = hero_upcs(shots)
    with io.open(NEEDSHOT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("/* generated by tools/next_missing.py -- do not edit */\n")
        fh.write("window.NEEDSHOT = %s;\n"
                 % json.dumps(ids, separators=(",", ":")))
        fh.write("window.POORSHOT = %s;  /* audit: %s */\n"
                 % (json.dumps(poor, separators=(",", ":")), state))
        fh.write("window.HEROSHOT = %s;  /* top %d by volume, cut-outs only */\n"
                 % (json.dumps(hero, separators=(",", ":")), HERO_POOL))
    return len(ids), len(poor), state, len(hero)


def main():
    rows = missing()

    with io.open(OUT, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(COLUMNS)
        for i, b in enumerate(rows, 1):
            w.writerow([i, b.get("v"), b["b"], b["n"], b["s"], b["p"], b["c"],
                        b["u"] + ".jpg"])

    wrote, npoor, astate, nhero = write_needshot(rows)

    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    print("%d bottles have no photograph. The next %d:\n" % (len(rows), n))
    for i, b in enumerate(rows[:n], 1):
        print("%2d. %-46s %-7s %6s cases   %s.jpg"
              % (i, b["n"][:46], b["s"], b.get("v"), b["u"]))
    print("\nfull list: %s" % OUT)
    print("app list:  %s" % NEEDSHOT)
    print("           %d with no photo, %d rated poor (audit: %s)"
          % (wrote, npoor, astate))
    print("           %d of the top %d by volume are clean enough for the "
          "start screen" % (nhero, HERO_POOL))


if __name__ == "__main__":
    main()

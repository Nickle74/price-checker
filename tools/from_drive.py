r"""Take bottle photographs out of the shared Google Drive folder.

Claude Duet fills a Drive folder through the day, named by UPC. Google Drive
for desktop mounts that folder as an ordinary path, so nothing here talks to
an API: it is a copy with a gate in front of it.

    python from_drive.py                    # what is there and what it matches
    python from_drive.py --pull             # copy the good ones into incoming\
    cd "..\..\Bottle Shots"
    python from_incoming.py --out batch.json
    python make_cutouts.py batch.json

The gate is the point. Everything that arrives this way was found by a search
nobody watched -- Duet's browser cannot be observed -- so this is the last
place a wrong file can be stopped cheaply. It checks four things:

  the name     the stem must be a UPC that exists in the bank. A photograph
               saved as kamora.jpg is unfilable; the whole pipeline is keyed
               on the UPC and there is no second chance to guess.
  not already  a bottle with a master in the manifest is refused: replacing a
               published photograph has to be deliberate, because players
               have the old one cached and the service worker needs bumping.
               incoming\ and incoming\filed\ are skipped too, as already
               pulled.

               rejects/ is the deliberate exception. Everywhere else in the
               library a GTIN in rejects/ is untouchable -- that is what makes
               unfile.py stick, and without it a scraper cheerfully re-fetches
               the carton shot it was just told to bin. But a reject records
               that one scraped IMAGE was bad, not that the bottle is
               unphotographable, and a picture found by a person looking on
               purpose is a different picture. Refusing those would have
               blocked 14 of the 163 bottles on the worklist, 8 of them over
               a thousand cases, and the two Chi-Chi's cocktails and the 1800
               margarita among them -- the ones where a human search is most
               likely to beat the scrape that failed. So they are taken, and
               reported separately so it is never silent.
  it opens     a truncated or still-syncing file reads as a broken image
               rather than failing later, halfway through a cut-out run.
  big enough   photo_audit penalises a master whose bottle measures under
               CARD_H (330px) because the card enlarges it. A bottle rarely
               fills its frame, so a 400px photograph is usually already an
               upscale waiting to happen. Under MIN_EDGE it is refused;
               under PREFER_EDGE it is copied with a warning.

What this does NOT do is touch the Drive folder. Duet is told never to delete
from it and neither does this -- a file stays where it is after being pulled,
and the gate above is what stops it being pulled twice. The one exception is
a file whose name is not a UPC, which nothing can ever file and which would
otherwise be reported on every run forever; --tidy moves those into
unmatched\ inside the Drive folder, where a person can rename them.

It also reconciles Duet's own log. Duet records a row per bottle it attempted,
and the row it writes is its belief, not the state of the folder: the step
where its browser hands a downloaded file to the Drive connector is the one
that can fail quietly. A row saying "saved" with no file behind it is exactly
that failure, and is worth knowing about before you go looking for the photo.
"""

import argparse
import csv
import io
import os
import re
import shutil
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
LIB = r"C:\Users\admin\OneDrive\Documents\Claude\Claude\Bottle Shots"
sys.path.insert(0, LIB)
from make_cutouts import gtin14                               # noqa: E402
from from_shopify import bank                                 # noqa: E402

# Two different folders are called "Bottle Shots" and they are easy to confuse:
#   LIB    on this machine, the library itself -- masters, manifest, rejects
#   DRIVE  on the mounted Google Drive, where Duet drops what it finds
# Nothing is ever written to DRIVE and nothing is ever read from LIB except its
# manifest and rejects list, so a mix-up would be loud rather than quiet, but
# keep the names straight when reading this file.
DRIVE = r"G:\My Drive\Bottle Shots"
INCOMING = os.path.join(HERE, "incoming")
FILED = os.path.join(INCOMING, "filed")
MANIFEST = os.path.join(LIB, "manifest.csv")
REJECTS = os.path.join(LIB, "rejects")
LOG = "duet log.csv"

EXTS = (".jpg", ".jpeg", ".png", ".webp", ".heic", ".tif", ".tiff")
MIN_EDGE = 400               # below this it is refused outright
PREFER_EDGE = 650            # below this it is taken, with a warning


def s(n, one, many):
    """Pick a word for a count. Every list here can hold exactly one thing,
    and a report that says "1 are not named by UPC" reads like a bug."""
    return one if n == 1 else many


def mastered():
    """GTINs with a master in the manifest: the half of the gate that holds.

    Deliberately NOT from_shopify.already(), which unions this with rejects/.
    The docstring at the top of this file says why the two halves part company
    here and nowhere else in the library.
    """
    if not os.path.exists(MANIFEST):
        return set()
    with io.open(MANIFEST, encoding="utf-8") as fh:
        return {r["gtin14"] for r in csv.DictReader(fh)}


def binned():
    """GTINs whose earlier photograph was rejected. No master behind them."""
    if not os.path.isdir(REJECTS):
        return set()
    return {f[:14] for f in os.listdir(REJECTS) if f[:14].isdigit()}


def hunt(name):
    """Where else on the mounted drive a folder by this name might be.

    "No folder at G:\\My Drive\\..." is the one error most likely to be the
    tool's fault rather than the user's, because Drive mounts the same folder
    in three different places depending on how it came to exist: your own
    folder under My Drive, a Shared drive under its own root, and a folder
    someone shared with you, which syncs nowhere at all until you add a
    shortcut for it. Guessing wrong costs a confusing minute, so look.

    scandir on this mount measures 0.4ms an entry, so a shallow sweep is
    free. It stays shallow on purpose -- the whole of My Drive is 302 entries
    at the top and a recursive walk of someone's Drive is not free at all.
    """
    roots = [os.path.join("G:", os.sep, "My Drive"),
             os.path.join("G:", os.sep, "Shared drives")]
    hits = []
    target = (name or "").lower()
    for root in roots:
        if not os.path.isdir(root):
            continue
        try:
            for e in os.scandir(root):
                if not e.is_dir():
                    continue
                if e.name.lower() == target:
                    hits.append(e.path)
                else:
                    # one level further: a Shared drive's own contents, and
                    # the folder someone filed inside another folder
                    try:
                        for g in os.scandir(e.path):
                            if g.is_dir() and g.name.lower() == target:
                                hits.append(g.path)
                    except OSError:
                        pass
        except OSError:
            pass
    return hits


def images_in(folder):
    if not os.path.isdir(folder):
        return []
    return [f for f in sorted(os.listdir(folder))
            if f.lower().endswith(EXTS)
            and os.path.isfile(os.path.join(folder, f))]


def measure(path):
    """(long edge, None) or (None, why it could not be read).

    Drive for desktop serves files that may not be on the disk yet; opening
    one hydrates it, and that can fail while the folder is still syncing.
    A broken read here is a wait-and-retry, not a bad photograph, so it is
    reported in its own words rather than counted as a reject.
    """
    try:
        with Image.open(path) as im:
            im.load()
            return max(im.size), None
    except Exception as exc:
        return None, "%s: %s" % (type(exc).__name__, exc)


def read_log(folder):
    """Duet's own account of what it did, keyed on filename. {} if absent."""
    path = os.path.join(folder, LOG)
    if not os.path.exists(path):
        return {}
    try:
        with io.open(path, encoding="utf-8-sig") as fh:
            return {r.get("filename", "").strip(): r
                    for r in csv.DictReader(fh) if r.get("filename")}
    except Exception as exc:
        print("could not read %s (%s)" % (LOG, exc))
        return {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--folder", default=DRIVE,
                    help="the mounted Drive folder (default: %s)" % DRIVE)
    ap.add_argument("--pull", action="store_true",
                    help="actually copy into incoming\\; without this it only "
                         "reports")
    ap.add_argument("--replace", action="store_true",
                    help="also take bottles that already have a master. Unfile "
                         "them first or make_cutouts will skip them anyway")
    ap.add_argument("--tidy", action="store_true",
                    help="move files whose name is not a UPC into unmatched\\ "
                         "inside the Drive folder")
    ap.add_argument("--min-edge", type=int, default=MIN_EDGE)
    args = ap.parse_args()

    if not os.path.isdir(args.folder):
        print("no folder at %s" % args.folder)
        found = hunt(os.path.basename(args.folder.rstrip("\\/")))
        if found:
            print("\nbut %s by that name:"
                  % s(len(found), "there is one", "there are folders"))
            for p in found:
                print("  %s" % p)
            print("\n  python from_drive.py --folder \"%s\"" % found[0])
            print("\nIf that is the right one, the default at the top of this")
            print("file is worth changing to match.")
        else:
            print("\nNothing by that name anywhere on the mounted drive.")
            print("It is usually one of three things:")
            print("  - Drive for desktop is not running. This reads the mounted")
            print("    drive, not the Drive API, so the folder has to be on the")
            print("    filesystem.")
            print("  - the folder is a Shared drive, which mounts under")
            print("    G:\\Shared drives\\, not G:\\My Drive\\.")
            print("  - someone shared the folder WITH you, which puts it in")
            print("    \"Shared with me\" and syncs nothing. Right-click it in")
            print("    Drive and add a shortcut to My Drive.")
        return 1

    files = images_in(args.folder)
    if not files:
        print("no images in %s" % args.folder)
        return 0

    bottles = bank()
    by_upc = {}
    for b in bottles:
        if b.get("u"):
            by_upc[b["u"]] = b
            by_upc[b["u"].lstrip("0")] = b

    has_master = mastered()
    was_binned = binned()
    here = set(images_in(INCOMING)) | set(images_in(FILED))
    here_upcs = {os.path.splitext(f)[0] for f in here}
    log = read_log(args.folder)

    take = []            # (filename, ext, bottle, long edge, source, retry?)
    small, unreadable, delisted, notaupc = [], [], [], []
    published, pulled_already, waiting, retries = [], [], [], []

    for fn in files:
        stem, ext = os.path.splitext(fn)
        src = os.path.join(args.folder, fn)
        digits = re.sub(r"\D", "", stem)

        b = by_upc.get(digits) or by_upc.get(digits.lstrip("0"))
        if not b:
            # A real UPC that the bank does not hold is a different problem
            # from a file called kamora.jpg, and has a different answer: the
            # item has probably left the price file since the bank was built.
            (delisted if 11 <= len(digits) <= 14 else notaupc).append(fn)
            continue

        upc = b["u"]
        g = gtin14(upc)

        if upc in here_upcs:
            pulled_already.append((fn, b))
            continue
        if g in has_master and not args.replace:
            published.append((fn, b, g))
            continue

        edge, why = measure(src)
        if edge is None:
            unreadable.append((fn, why))
            continue
        if edge < args.min_edge:
            small.append((fn, b, edge))
            continue

        retry = g in was_binned
        take.append((fn, ext, b, edge, src, retry))
        if edge < PREFER_EDGE:
            waiting.append((fn, b, edge))
        if retry:
            retries.append((fn, b))

    # ---- what is there -------------------------------------------------
    print("%d image%s in %s\n" % (len(files), "" if len(files) == 1 else "s",
                                  args.folder))

    if take:
        print("%d ready to pull:" % len(take))
        for fn, _, b, edge, _, retry in take:
            flags = ("  <- small" if edge < PREFER_EDGE else "") + \
                    ("  <- was binned" if retry else "")
            print("  %-18s %4dpx  %-38s %s%s"
                  % (fn, edge, b["n"][:38], b["s"], flags))
        if waiting:
            print("\n  %d of those %s under %dpx. %s be taken, but the card"
                  % (len(waiting), "is" if len(waiting) == 1 else "are",
                     PREFER_EDGE,
                     "It will" if len(waiting) == 1 else "They will"))
            print("  draws a bottle up to 330px and the audit penalises")
            print("  anything it has to enlarge, so expect poor verdicts.")
        if retries:
            print("\n  %d had a photograph rejected before, so %s no master"
                  % (len(retries), "it has" if len(retries) == 1 else "they have"))
            print("  but %s still sitting in rejects/. These are worth having"
                  % ("is" if len(retries) == 1 else "are"))
            print("  -- a reject is a verdict on one image, not on the bottle")
            print("  -- but from_incoming and make_cutouts both read rejects/")
            print("  as final, so %s need --replace downstream." %
                  ("it will" if len(retries) == 1 else "they will"))
    else:
        print("nothing new to pull.")

    if small:
        print("\n%d too small to use (under %dpx on the long edge):"
              % (len(small), args.min_edge))
        for fn, b, edge in small:
            print("  %-18s %4dpx  %s" % (fn, edge, b["n"][:44]))

    if unreadable:
        print("\n%d could not be read. If Drive is still syncing, run this "
              "again in a minute:" % len(unreadable))
        for fn, why in unreadable:
            print("  %-18s %s" % (fn, why[:60]))

    if published:
        print("\n%d already %s a published photograph:"
              % (len(published), s(len(published), "has", "have")))
        for fn, b, g in published:
            print("  %-18s %s" % (fn, b["n"][:44]))
        print("  Replacing one is deliberate -- players hold the old file in")
        print("  IMG_CACHE, so the service worker needs bumping with it:")
        print("    cd \"..\\..\\Bottle Shots\" && python unfile.py <gtin14> --why '...'")

    if pulled_already:
        print("\n%d already pulled into incoming\\ (nothing to do):"
              % len(pulled_already))
        for fn, b in pulled_already:
            print("  %-18s %s" % (fn, b["n"][:44]))

    if delisted:
        n = len(delisted)
        print("\n%d %s like %s the bank does not hold:"
              % (n, s(n, "looks", "look"), s(n, "a real UPC", "real UPCs")))
        for fn in delisted:
            print("  %s" % fn)
        print("  Most likely the item has left the price file since the bank")
        print("  was last built. There is no card for it, so nothing to file")
        print("  against -- keep the %s, %s matter if it returns."
              % (s(n, "photograph", "photographs"), s(n, "it will", "they will")))

    if notaupc:
        n = len(notaupc)
        print("\n%d %s not named by UPC at all:" % (n, s(n, "is", "are")))
        for fn in notaupc:
            print("  %s" % fn)
        print("  The stem has to be the UPC. Rename, or pass --tidy to move")
        print("  %s into unmatched\\ out of the way." % s(n, "it", "them"))

    # ---- reconcile Duet's log ------------------------------------------
    if log:
        present = set(files)
        claimed = {fn for fn, r in log.items()
                   if (r.get("outcome") or "").strip().lower() == "saved"}
        ghosts = sorted(claimed - present)
        silent = sorted(present - set(log))
        if ghosts:
            n = len(ghosts)
            print("\n%d logged as saved with no file in the folder:" % n)
            for fn in ghosts:
                print("  %-18s %s" % (fn, (log[fn].get("notes") or "")[:46]))
            print("  Duet believes it saved %s. Either the hand-off from its"
                  % s(n, "this", "these"))
            print("  browser to Drive failed, or the file was moved since.")
        if silent:
            print("\n%d in the folder with no log row: %s"
                  % (len(silent), ", ".join(silent[:8])
                     + (" ..." if len(silent) > 8 else "")))
        noted = [(fn, r) for fn, r in sorted(log.items())
                 if (r.get("size_match") or "").strip().lower() not in ("", "exact")]
        if noted:
            print("\n%d saved at a different size than the row asked for:"
                  % len(noted))
            for fn, r in noted:
                print("  %-18s found %s" % (fn, (r.get("size_match") or "")[:30]))

    # ---- do it ---------------------------------------------------------
    if args.tidy and notaupc:
        away = os.path.join(args.folder, "unmatched")
        os.makedirs(away, exist_ok=True)
        for fn in notaupc:
            shutil.move(os.path.join(args.folder, fn), os.path.join(away, fn))
        print("\nmoved %d file%s into %s"
              % (len(notaupc), "" if len(notaupc) == 1 else "s", away))

    if not take:
        return 0

    if not args.pull:
        print("\nnothing copied. Add --pull to take the %d above." % len(take))
        return 0

    os.makedirs(INCOMING, exist_ok=True)
    ok, retried = 0, 0
    for fn, ext, b, _, src, retry in take:
        dest = os.path.join(INCOMING, b["u"] + ext.lower())
        try:
            shutil.copyfile(src, dest)
            ok += 1
            retried += 1 if retry else 0
        except Exception as exc:
            print("  could not copy %s: %s" % (fn, exc))

    print("\ncopied %d into %s" % (ok, INCOMING))

    # --replace only where it is actually needed. It is a real decision, not a
    # flag to leave on: on a scraped batch it would re-fetch binned images.
    flag = " --replace" if retried else ""
    print("\nnext:")
    print("  cd \"..\\..\\Bottle Shots\"")
    print("  python from_incoming.py%s --out batch.json" % flag)
    print("  python make_cutouts.py batch.json%s" % flag)
    if retried:
        print("\n--replace is there because %d of these %s binned before."
              % (retried, "was" if retried == 1 else "were"))
        print("It is safe on a supplied batch and wrong on a scraped one.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

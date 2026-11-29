The Duet route into the library
===============================

WHAT CHANGED, AND WHY
---------------------
The original design had Duet collect photographs into a shared Drive folder
and from_drive.py copy them in. That does not work and cannot be made to work.
Duet runs on a cloud VM that downloads only from an allowlist, and every
retailer image host is off it. It never holds the file, so it can never put
one in Drive. It could not even open an image to look at it.

Tested on one bottle, which is exactly what the one-bottle test was for.

So the job is split differently now:

    Duet finds        reads pages across the whole list, reports image URLs
                      and what the page says about them. Breadth without
                      boredom, which is the half this pipeline is worst at.

    we fetch          downloading is the half this pipeline is already good
                      at, and it goes behind the same gate as everything else.

    we judge          Duet cannot see the pictures, so every call about a
                      carton in frame, a retailer badge, or the wrong
                      expression stays here. It was always going to.

STATE OF IT
-----------
Built and working:

    tools\next_missing.py          refresh the missing list
    tools\duet\make_worklist.py    the shareable copy, confidential columns out
    tools\duet\PASTE - scout.txt   the instruction to paste into Duet
    tools\from_drive.py            pulls IMAGES out of the Drive folder

NOT built yet: nothing reads `duet finds.csv` and fetches the URLs in it.
from_drive.py handles files that are already in the folder, which is still the
right tool for photographs you or a supplier drop there by hand. The scout
model needs a --fetch mode beside it, reusing the same gate.

Until that exists, a scout run produces a spreadsheet of candidate URLs and
nothing more.

SETUP, once
-----------
1. The folder is

       G:\My Drive\Bottle Shots

   NOT the older folder of the same name inside Claude\. That one is the
   LIBRARY backed up to Drive -- make_cutouts.py, manifest.csv, the masters --
   on a synced-computer mount, which is why it does not appear under My Drive
   on the filesystem. Writing finds into it would mix raw candidates into the
   library's own backup. The scout prompt names the right one explicitly
   because Duet asked which, having found both.

2. Refresh the worklist and copy it up:

       python tools\next_missing.py
       python tools\duet\make_worklist.py

   Copy "bottle shots wanted.csv" into the Drive folder. Never copy
   "Top missing by volume.csv" itself: it carries 52-week case volumes and
   average retail, the folder is shared, and finding a photograph of a bottle
   does not require either.

3. Paste "PASTE - scout.txt" into Duet.

EVERY TIME, for photographs already in the folder
-------------------------------------------------
    cd "Price Checker\tools"
    python from_drive.py                      # look first
    python from_drive.py --pull               # then copy

    cd "..\..\Bottle Shots"
    python from_incoming.py --out batch.json  # add --replace if told to
    python make_cutouts.py batch.json         # add --replace if told to

    cd "..\Price Checker\tools"
    python sync_app_images.py --only <upc> ...
    python photo_audit.py                     # ALWAYS before the report
    python coverage_report.py

from_drive.py prints the next command with --replace already on it when the
batch needs it, so copy what it says rather than deciding again.

THE GATE, AND THE ONE PLACE IT DIFFERS FROM THE REST OF THE LIBRARY
-------------------------------------------------------------------
Everywhere else, a GTIN sitting in rejects/ is untouchable. That is what makes
unfile.py stick: without it a scraper re-fetches the carton shot it was just
told to bin, which is how Hennessy XO came back.

from_drive.py takes those bottles anyway and reports each one as it does. A
reject is a verdict on one image, not on the bottle, and a photograph found by
a person looking on purpose is a different photograph. Refusing them would
have blocked 14 of the 163 on the worklist -- 8 over a thousand cases, both
Chi-Chi's cocktails, the 1800 margarita, Tower Vodka, Garrison Brothers --
exactly the ones where a directed search beats the scrape that failed. A
bottle with a master in the manifest is still refused: replacing a published
photograph is deliberate, because players hold the old file in IMG_CACHE and
the service worker has to be bumped with it.

WHAT NOTHING AUTOMATED WILL CATCH
---------------------------------
The gate checks the name, the history, that the file opens, and that it is big
enough. It cannot see the picture, and neither can photo_audit, whose signals
are boxed, upscale, flat, dark, wide and thin. Two failure modes slip past
both:

  a retailer's badge laid over the label -- a roundel, a ribbon, a sale
  starburst. The Eagle Rare 750 wore a gold "Single Barrel Select" for a week
  and passed as good.

  the wrong expression on the right GTIN. Brand, size and UPC all agree, so
  nothing downstream can tell.

Read the contact sheet before publishing a batch. That is not a precaution
that can be automated away, and the scout model makes it matter more, not
less, because Duet is now choosing candidates it cannot see.

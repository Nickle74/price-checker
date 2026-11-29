The Duet route into the library
===============================

Claude Duet searches for bottle photographs through the day and drops them in
a shared Google Drive folder. Google Drive for desktop mounts that folder as
an ordinary path, so from_drive.py is a copy with a gate in front of it --
nothing here talks to an API and nothing needs credentials.

SETUP, once
-----------
1. Make a folder in Google Drive and share it with whoever else is
   contributing. It is at

       G:\My Drive\Bottle Shots

   which is NOT the library folder of the same name. The library --
   masters, manifest, rejects -- is at

       C:\...\Claude\Bottle Shots

   from_drive.py reads the first and writes to neither.

   Make it YOURSELF and share it outwards. The same folder mounts in three
   different places depending on how it came to exist, and only one of them
   works without further setup:

     your own folder, shared out    G:\My Drive\...            <- this one
     a Shared drive (Team Drive)    G:\Shared drives\...       pass --folder
     a folder shared WITH you       syncs nowhere at all       needs a
                                                               shortcut adding
                                                               to My Drive

   If the third happens, right-click the folder in Drive and add a shortcut
   to My Drive, or nothing will ever appear on the filesystem. from_drive.py
   looks in the other two places when the default is missing and tells you
   the command to use, so a wrong guess costs one run, not an afternoon.

2. Regenerate the worklist and put it in that folder:

       python next_missing.py                  (writes Top missing by volume.csv)
       python tools\duet\make_worklist.py      (writes the shareable version)

   Copy "bottle shots wanted.csv" into the Drive folder.

   The worklist is NOT the coverage file. It carries no 52-week case volumes
   and no average retail, because the folder is shared and those two columns
   are the confidential half of the price file. Duet does not need either one
   to find a bottle. Never copy "Top missing by volume.csv" itself up there.

3. Paste "duet prompt.md" into Duet once. It is written as a standing job.

4. Test with one bottle before turning it loose on all 163. The step nobody
   can see from outside is Duet's browser handing a downloaded file to the
   Drive connector; confirm one real file lands, with the right name, before
   trusting the rest.

EVERY TIME
----------
    cd "Price Checker\tools"
    python from_drive.py                      # look first
    python from_drive.py --pull               # then copy

    cd "..\..\Bottle Shots"
    python from_incoming.py --out batch.json  # add --replace if told to
    python make_cutouts.py batch.json         # add --replace if told to

    cd "..\Price Checker\tools"
    python sync_app_images.py --only <upc> <upc> ...
    python photo_audit.py                     # ALWAYS before the report
    python coverage_report.py

from_drive.py prints the next command with --replace already on it when the
batch needs it, so copy what it says rather than deciding again.

THE GATE, AND THE ONE PLACE IT DIFFERS FROM THE REST OF THE LIBRARY
-------------------------------------------------------------------
Everywhere else, a GTIN sitting in rejects/ is untouchable. That is what makes
unfile.py stick: without it a scraper re-fetches the carton shot it was just
told to bin, which is how Hennessy XO came back.

from_drive.py takes those bottles anyway, and reports each one as it does.
A reject is a verdict on one image, not on the bottle, and a photograph found
by a person looking on purpose is a different photograph. Refusing them would
have blocked 14 of the 163 on the worklist -- 8 over a thousand cases, both
Chi-Chi's cocktails, the 1800 margarita, Tower Vodka, Garrison Brothers --
which are exactly the ones where a directed search beats the scrape that
failed. A bottle with a master in the manifest is still refused: replacing a
published photograph is deliberate, because players hold the old file in
IMG_CACHE and the service worker has to be bumped with it.

WHAT IT WILL NOT CATCH
----------------------
The gate checks the name, the history, that the file opens, and that it is big
enough. It cannot see the picture. The two failure modes Duet is most likely
to produce are both invisible to it and to photo_audit:

  a retailer's badge laid over the label -- a roundel, a ribbon, a sale
  starburst. The audit scores boxed, upscale, flat, dark, wide and thin, and
  an overlay is none of them. The Eagle Rare 750 wore a gold "Single Barrel
  Select" for a week and passed as good.

  the wrong expression on the right GTIN. Brand, size and UPC all agree, so
  nothing downstream can tell. A 10 year is not a 12 year.

So look at the contact sheet before publishing a Duet batch, and keep an eye
on the source_url column in the log -- Duet's browser cannot be watched, so
that column is the only record of where anything came from.

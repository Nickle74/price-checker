# Adding a bottle shot from your phone

The phone's job is narrower than it looks: **take the picture, and get it
into the drop folder under the right name.** The background is cut on the
computer — rembg will not run on a phone — so nothing you do here publishes
anything. It just puts a correctly named original where the pipeline finds it.

## Once

Open the app on your phone and install it to the Home Screen if you have not
(Share → Add to Home Screen on iPhone, the install prompt on Android). It
then works with no signal: the shell, the bottle data and the list of what
still needs a photograph are all cached.

Make sure the OneDrive app can reach:

    OneDrive → Documents → Claude → Claude → Price Checker → tools → incoming

That folder is on the computer too, so anything landing there syncs by
itself. Nothing has to be emailed or uploaded anywhere else.

## In a shop

1. Open the app, go to **Brands**.
2. Tap **117 still need a photo** to see what is wanted, biggest sellers
   first — or just search for the bottle in your hand. The search reads
   bottle names as well as brands, in any word order.
3. Open the bottle, tap **Take one**, photograph it.
4. It comes back named **by its UPC** — `850332003640.jpg`. Share it to
   OneDrive, into the `incoming` folder.

That is all. Next time you ask me, it files itself.

## What makes a shot worth taking

The same things that get one thrown out when I collect them:

- The bottle alone, upright, square on, filling most of the frame.
- Against something plain and pale. A shelf edge works; the shelf behind it
  does not. rembg has to find an outline.
- No carton beside it, nothing else in frame, no hand holding it.
- Good light, no flash glare across the label.

A phone photograph against a plain wall beats anything else for the bottles
that have nothing — Royal Rooster, Salvador's Orange, the assorted cartons.
Those have been searched three times and are not online.

## Why the UPC and not the name

The library files on the UPC and nothing else. 255 of the 748 product names
in the book belong to more than one row, so `Soon Hari Lychee.jpg` could be
the 375mL or the 750mL, and `from_incoming.py` would quietly take whichever
it saw first. The app names the file for you so that cannot happen.

## Keeping the list honest

`docs/data/needshot.js` is what the phone reads. Regenerate it whenever
photographs are filed, or the app will keep offering to shoot bottles that
already have one:

    python tools\next_missing.py

It writes that file as a side effect and prints how many UPCs went into it.

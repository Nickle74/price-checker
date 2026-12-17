# Adding a bottle shot from your phone

You find the picture on the web; the app names it and the computer cuts it.
Nothing here publishes anything — it only gets a correctly named original
into the drop folder, which is where the pipeline looks.

## Once

Install the app to your Home Screen if you have not (Share → Add to Home
Screen on iPhone, the install prompt on Android). It then works with no
signal: the shell, the bottle data and the list of what still needs a
photograph are all cached.

Make sure the OneDrive app can reach:

    OneDrive → Documents → Claude → Claude → Price Checker → tools → incoming

That folder is on the computer too, so anything landing there syncs by
itself.

## Each bottle

1. Find the picture. Google Images, the brand's own site, a retailer's
   product page. **Long-press → Save to Photos.**
2. In the app, **Brands** → either tap *N still need a photo*, or search for
   the bottle. The search reads bottle names as well as brands, in any word
   order.
3. Open it, tap **Add a photo**, pick what you saved.
4. It comes back named by its UPC — `850332003640.jpg`. Share it to
   OneDrive, into `incoming`.

Next time you ask me, it files itself.

## What the app checks, and what it cannot

It measures the image before it goes:

| long edge | what happens |
|---|---|
| under 400px | refused — it would cut to a blur |
| 400–649px | sent, with a warning that it may come back poor |
| 650px and up | fine |

Those are the same two numbers `from_drive.py` gates on, so the phone and the
computer agree.

**It cannot see the picture.** Nor can the audit. These are the things that
get a shot thrown out, and only a person looking at it will catch them:

- **A carton or tube beside the bottle.** The most common way a good picture
  is useless — the background removal cuts both.
- **A retailer's badge or watermark over the label.** A gold "Single Barrel
  Select" roundel, a sale starburst, a tiled "MORE WINES". The label
  underneath can be perfect and the picture is still spoiled.
- **The wrong expression.** Within a brand the bottles look nearly identical
  and the difference matters more than the picture does. If the price on the
  card does not fit what you are looking at, it is the wrong one — that is
  how the Santa Teresa Gran Reserva got caught standing in for a $15.99 row.
- **A lifestyle shot**: wooden plank backdrops, blurred warm lighting, a hand
  holding the bottle, a shelf behind it. rembg will not separate those.

Best of all is a plain white background. A retailer that publishes with the
background already removed is better still.

## Why the UPC and not the name

The library files on the UPC and nothing else. 255 of the 748 product names
in the book belong to more than one row, so `Soon Hari Lychee.jpg` could be
the 375mL or the 750mL, and `from_incoming.py` would quietly take whichever
it saw first. The app names the file so that cannot happen.

## Keeping the list honest

`docs/data/needshot.js` is what the phone reads. Regenerate it whenever
photographs are filed, or the app will keep offering bottles that already
have one:

    python tools\next_missing.py

It writes that file as a side effect and prints how many UPCs went into it.

# Hunting down missing and poor pictures

The app's job is finding bottles that want a better picture. Getting the
picture to this machine is the OneDrive folder's job, and it needs no app
and no conversation.

## Finding them

**Brands** → the banner reads *N missing · N poor*. Tap it for the list,
biggest sellers first: the ones with nothing, then the ones whose published
picture the audit scores as a box rather than a bottle. Or just search — the
search reads bottle names as well as brands, in any word order.

Open any of them and the card says which it is and gives the filename. Tap
the filename to copy the number.

The list works with no signal: the bottle data and both lists are cached
with the app.

## Getting the picture across

Save the picture to your phone, then put it in

    OneDrive → Documents → Claude → Claude → Price Checker → tools → incoming

That folder is on this machine too, so it arrives by itself.

**The name is a convenience, not a requirement.** Naming it by the UPC —
`850332003640.jpg` — means it files itself with no questions. If that is
awkward on a phone, do not bother: send the picture and I will work out
which bottle it is, which is how all 130-odd of them have been filed so far.

## What the app cannot do

It cannot send the picture. It had a button that tried, for four rounds, and
it never worked on your phone: the iOS share sheet opens and never returns a
result, so the app sat there saying nothing useful. That has been taken out
rather than left in half-working. The folder was always the better route.

It also cannot see a picture. Neither can the audit. These get a shot thrown
out and only a person looking will catch them:

- **A carton or tube beside the bottle.** The commonest way a good picture is
  useless — background removal cuts both.
- **A retailer's badge or watermark over the label.** A gold roundel, a sale
  starburst, a tiled "MORE WINES".
- **The wrong expression.** If the price on the card does not fit the bottle
  you are looking at, it is the wrong one.
- **A lifestyle shot**: plank backdrops, blurred warm light, a hand holding
  it, a shelf behind it.

At least 650px on the long edge. Under 400 it cuts to a blur.

## Replacing one that is already there

Same folder, same name. On this side it needs more:

    cd "..\..\Bottle Shots"
    python unfile.py <gtin14> --why "replaced with a better shot"
    python from_incoming.py --replace --out batch.json
    python make_cutouts.py batch.json --replace

and **IMG_CACHE in sw.js must be bumped**, because players hold the old
picture. A new photograph needs no bump; a replaced one does.

## Keeping the lists honest

`docs/data/needshot.js` is what the app reads. Regenerate it whenever
photographs are filed:

    python tools\next_missing.py

It writes both lists and prints the counts. The poor list comes from
photo_audit.csv and is deliberately withheld when a published photograph is
newer than the audit that judged it — an empty list means "not known", never
"none".

## Reaching this conversation from a phone

Remote Control is on for the session, so it appears under **Code** in the
Claude app — but it runs on this computer, so the computer has to be awake
with the desktop app running. Away from the desk that will not help, which
is why none of the above depends on it.

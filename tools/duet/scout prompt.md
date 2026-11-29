# The scout instruction

This replaces the standing instruction. Duet cannot collect photographs: its
cloud VM downloads only from an allowlist and every retailer image host is off
it. It never holds the file, so it can never put one in Drive.

It also could not open the image to look at it, which means it cannot judge a
shot — no asking it whether the background is clean or whether a carton is in
frame. Anything the prompt asks it to see, it will have to invent.

What it can do is read pages and report what they say, across 163 bottles,
without getting bored. That is the breadth-heavy half of this job, and the
half my pipeline is worst at. Fetching is the half my pipeline is already good
at, and `from_drive.py --fetch` does it behind the same gate as everything
else.

So the division is: **Duet finds, I fetch, I judge.** The prompt below asks for
URLs and page facts only, and is explicit that a guess about a picture it
cannot see is worse than a blank.

---

I need you to find bottle photographs for me — find them, not download them.
Your browser can't download from image hosts, so don't try, and don't put
anything in Drive except the one spreadsheet described below.

**The list.** In the "Bottle Shots" folder in my Google Drive — the one at the
top level of My Drive, not the older one inside the Claude folder — there is a
file called `bottle shots wanted.csv`. Each row is one bottle. Work down it
from the top, a handful at a time, and report back as you go.

**For each bottle, find the best product photograph you can and tell me where
it is.** Look at retailer product pages, the brand's own site, and distributor
catalogues. What I want from you is the direct URL of the image file itself —
the one ending .jpg, .png or .webp — not the page it sits on.

**Record what the page actually tells you, and nothing more.**

You cannot open these images, so you cannot see them. Do not describe a
photograph you have not looked at. If the page states the image dimensions, or
the URL contains them, record that; otherwise leave it blank. I will fetch
each one and judge it myself — a blank costs me a second, a confident guess
costs me a published photograph of the wrong thing.

**Get the right bottle.** Match brand, product and size. Within a brand the
expressions are nearly identical and the difference matters far more than the
picture does: a 10 year is not a 12 year, Reposado is not Añejo, Original is
not Black, flavoured is not plain. If you cannot confirm from the page that it
is the exact product and size in the row, say so in the notes rather than
quietly offering it.

Two or three good searches is enough. Some of these are small regional labels
that were never photographed for the web, and the list flags the ones I have
already looked for by hand.

**Give me up to three candidates per bottle**, best first. More than one is
genuinely useful here: if the first fails to fetch, I have somewhere to go
without asking you again.

**Where to put it.** Build a spreadsheet called `duet finds.csv` in that same
Drive folder, with these columns:

`upc, product, image_url, page_url, pixels, exact_match, notes`

- `upc` — copied from the row. This is what everything downstream is keyed on,
  so it has to be exact.
- `image_url` — the direct link to the image file.
- `pixels` — like `900x1200`, only if the page or the URL says so. Blank
  otherwise. Do not estimate.
- `exact_match` — `yes` if the page confirms the product and size in the row,
  `no` if it is a different size or expression, and say which in the notes.
- `notes` — anything the page says that I would want to know: that it is a
  gift set, that the image is shared across sizes, that the only photograph is
  a shelf shot.

Append as you go rather than waiting until the end, so a long run is never
lost. If you cannot write the file to Drive at all, just message me the rows
and say that is what happened — that failure is worth knowing about on its own.

**Then tell me** how many bottles you got through, how many you found nothing
for, and anything on the list that looks wrong.

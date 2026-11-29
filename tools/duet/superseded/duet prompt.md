# The Duet standing instruction

Paste the block below into Claude Duet once, after you have put
`bottle shots wanted.csv` in the shared Drive folder and told Duet the folder
name. It is written to be a standing job, not a one-off: Duet holds a task list
across hours, so it will keep working down the list and report back.

Two things make or break this and both are in the prompt for a reason:

1. **The filename is the whole contract.** Everything downstream is keyed on the
   UPC. A perfect photograph saved as `kamora.jpg` is lost work.
2. **A blank beats a wrong bottle.** An empty card is honest and I can see it in
   the coverage report. A confident photograph of the wrong expression gets
   published, passes the audit, and sits in the app telling players something
   untrue. Duet is told to skip rather than guess, and that instruction is
   load-bearing.

---

Work through a list of bottle photographs for me. This is an ongoing job — keep
going a few at a time and report back as you finish batches, not all at once.

**The list.** In the shared Google Drive folder "Bottle Shots Incoming" there is
a file called `bottle shots wanted.csv`. Each row is one bottle I need a
photograph of, in priority order, with the exact filename to use. Work from the
top down and skip any row whose file already exists in the folder.

**For each bottle, find one product photograph and save it to that same folder.**

The filename must be exactly the `filename` column — the UPC, then `.jpg`. Do
not add the brand name, a date, a number, or anything else. One file per row. If
you save a PNG or a WebP, keep the UPC and change only the extension.

**What makes a photograph usable.** I cut the background out of these and draw
them small on a phone screen, so:

- The bottle, alone, upright, square on to the camera, filling most of the frame.
- A plain white or plain light background. A transparent PNG is ideal.
- **At least 650 pixels on the long edge**, and bigger is better. Under 400 I
  cannot use it at all. Never enlarge a small image to meet that — a blurry
  upscale is worse than nothing, and I can tell.
- Save the actual image file at its native size. Not a screenshot, not a crop of
  a page, not a photograph of a screen.

**What to reject, even when it is the only thing you can find.** These all look
fine on a retail page and are useless to me:

- The presentation box or carton in the frame, next to the bottle or behind it.
- A retailer's own badge, roundel, ribbon or price flash laid over the bottle —
  "Single Barrel Select", "375 ml", "Limited", a sale starburst. The label
  underneath may be perfect and the picture is still spoiled.
- More than one bottle, a gift set, or a bottle with a glass or mixers.
- A shelf shot, a counter shot, a bar scene, or anything that looks like it was
  taken on a phone.
- A dark, flat or heavily styled lifestyle image.

**Get the right bottle.** Match the brand, the product and the size in the row.
Within a brand the expressions look nearly identical and the difference matters
more than the picture does — a 10 year is not a 12 year, Reposado is not
Añejo, Original is not Black, and a flavoured version is not the plain one.

If you cannot find a photograph that is clearly the right bottle, **save nothing
for that row and move on.** Do not substitute a near miss, a different
expression, or the brand's other product. A missing photograph is a small
problem I can see; a wrong one is a large problem I cannot. Two or three good
searches is enough — if it is not there, it is not there, and some of these are
small regional labels that were never photographed for the web at all.

If the only photograph you can find is the right bottle in a **different size**,
that is usually still worth having. Save it under the row's filename and record
the mismatch in the log, so I know.

**Keep a log.** In the same folder, maintain a file called `duet log.csv` with
one row per bottle you attempted, and these columns:

`filename, upc, product, outcome, source_url, size_match, notes`

- `outcome` — `saved`, `not found`, or `rejected` (and in `notes`, why: boxed,
  badge overlay, too small, wrong expression, only a shelf shot).
- `source_url` — the page you took it from. I cannot see your browser, so this
  column is the only record of where anything came from. Fill it in every time.
- `size_match` — `exact`, or the size you actually found.

Append to the log, never rewrite it, and never delete anything from the folder.

**How to pace it.** Do a handful at a time through the day rather than one long
run. Message me when you have finished a batch with: how many you saved, how
many you could not find, and anything on the list that looks wrong to you.
Do not ask me to approve each file — just save them and tell me afterwards.

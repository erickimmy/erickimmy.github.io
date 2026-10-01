# Fishing Fun — Coloring Book for Kids Ages 4-8

A 50-page fishing-themed coloring book for Amazon KDP (paperback). It's ready to upload.

## Files to upload

| File | What it is |
|---|---|
| `output/interior.pdf` | Manuscript (interior): 104 pages at 8.5" x 11" |
| `output/cover.pdf` | Full-wrap cover (back + spine + front) with bleed |

## KDP settings to choose

| Setting | Value |
|---|---|
| Ink and paper | **Black & white interior with white paper** |
| Trim size | **8.5" x 11" (21.59 x 27.94 cm)** |
| Bleed | **No bleed** (interior) |
| Paperback cover finish | Matte or Glossy (glossy pops more for kids' books) |
| Cover | "Upload a cover you already have" → `output/cover.pdf` |
| AI-generated content | No (all artwork is hand-coded vector line art) |

## What's inside

- p1 title page, p2 copyright, p3 "This Book Belongs To", p4 blank
- pp5-104: **50 coloring pages**. Each sits on a right-hand page with a "test your
  colors" page on its back, so markers never bleed through onto the next picture.
- Thick, bold outlines and big open shapes sized for ages 4-8. Every page has a
  frame and a title in outline letters that kids can color too.

## How it meets KDP specs

- Interior is 612 x 792 pt (8.5" x 11"). All artwork sits inside a frame
  0.5" from every edge, well past KDP's minimum margins (0.375" inside, 0.25" outside).
- Page count is 104, which is even and between 24 and 828. That's over 79 pages, so spine text is allowed.
- Cover is 17.484" x 11.25":
  `0.125 bleed + 8.5 back + 0.2342 spine + 8.5 front + 0.125 bleed`.
  The spine is 104 x 0.002252" (white paper). Spine text clears each fold by more than 0.0625".
- The barcode area (2" x 1.2", bottom-right of the back cover) is left blank for KDP.
- All fonts are embedded: Luckiest Guy (Apache 2.0) and DejaVu Sans (free license).
- Everything is 100% vector, so it prints razor sharp at any DPI. There's no transparency.

> If you change the page count or paper type, update `PAGE_COUNT` (and the
> 0.002252 factor; cream paper is 0.0025) in `build_cover.py`. Alternatively, download
> KDP's cover template for your exact page count to double-check.

## Rebuilding

```bash
pip install reportlab
python3 build_interior.py   # -> output/interior.pdf
python3 build_cover.py      # -> output/cover.pdf
```

- `lib.py`: drawing toolkit (fish, sea creatures, kids, animals, boats, scenery)
- `pages.py`: the 50 scenes and their titles (edit `PAGES` to reorder or rename)
- Title, subtitle and blurb text live in `build_interior.py` / `build_cover.py`

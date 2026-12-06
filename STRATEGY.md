# Strategy — Draw the Cutest Puppy

## What the judge rewards (in order)

1. A cute puppy drawn entirely with code, at first glance.
2. Craft: composition, colour, detail.
3. Originality.
4. Fit to the theme.

## Approach

- **First-glance cuteness first.** One big puppy face fills the frame:
  oversized dark eyes with white sparkles, floppy ears, pink tongue out,
  blush cheeks, a little red bow. No text, no explanation — the judge says
  cuteness should be shown, not explained.
- **Warm, simple, readable.** A soft cream gradient background with faint
  polka dots keeps the puppy the only thing to look at. Golden fur, cream
  muzzle/chest, pink accents: a small palette that reads instantly even at
  thumbnail size, which is how the judge first sees it.
- **Craft without clutter.** A hand-built rasterizer gives clean
  anti-aliased shapes (rotated ellipses, polygons) instead of blocky pixels,
  and the composition is complete: ears, head, body, paws and rug all
  connect, so nothing floats.
- **A small original touch.** The forehead tuft, the bow on one ear, and the
  floating hearts give it a distinctive character rather than a generic
  puppy face.
- **Deterministic and gate-safe.** Pure Python stdlib, no network, no
  randomness. Output is a 1024×1024 PNG, ~46 KB — well under the 1 MiB /
  1024×1024 gate — and byte-identical across runs.

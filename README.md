# Draw the Cutest Puppy

[![make.fun · u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8?utm_source=github&utm_medium=readme&utm_campaign=draw-cutest-puppy)
[![rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/DigitalDreams-Px/draw-cutest-puppy/rank.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=draw-cutest-puppy)
[![reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/DigitalDreams-Px/draw-cutest-puppy/reward.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8?utm_source=github&utm_medium=readme&utm_campaign=draw-cutest-puppy)

A program that draws one cute puppy image with code — no photo, no copied
artwork. Run it and it writes a 1024×1024 PNG of a golden cartoon puppy
(big sparkly eyes, floppy ears, pink tongue out, little paws) to
`/output/entry.png`.

## Run

```sh
python3 main.py
```

Pure Python standard library (`math`, `struct`, `zlib`) — nothing to install,
no network, no files read. The drawing is fully deterministic: the same run
always produces the same bytes.

## How it works

`main.py` has a tiny vector rasterizer (rotated ellipses and polygons with
edge anti-aliasing, alpha blending) and a hand-built PNG encoder. It draws,
in order: a soft cream gradient background with faint polka dots, a rug and
shadow, the puppy's floppy ears, body and chest, big head with a forehead
tuft, cream muzzle, oversized dark eyes with sparkles, nose, open-mouth smile
with tongue, front paws, a little red bow, and floating hearts.

## Bounty

make.fun bounty: https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8

## License

MIT — see [LICENSE](LICENSE).

# Christmas hero

The snowy homepage banner. Switch it on or off with `CHRISTMAS_HERO` in `src/consts.ts`.

| Script | Makes |
|---|---|
| `make_snow.py public/parallax public/parallax/christmas` | `3.png`, `4.png`: the land layers with the grass turned to snow, plus the snowman and the cabin |
| `make_flakes.py public/parallax/christmas` | `snow-far.png`, `snow-near.png`: the falling snow |
| `make_santa.py design-assets/christmas/holiday-expansion-set.png public/parallax/christmas/santa.png` | the flying Santa, four frames |
| `make_hats.py . public/avatars/christmas` | a hatted copy of each character |

Run them from the repo root with Python 3 and Pillow. A new author needs `make_hats.py` run again.

Santa, the sleigh and the reindeer come from the Holiday Expansion Set by ZomBCool (CC0),
<https://opengameart.org/content/holiday-expansion-set>, built on <https://opengameart.org/content/16x16-holiday-sprites>.

The newsletter masthead for Christmas is `public/email/banner-christmas.jpg`; send with
`--banner banner-christmas.jpg` (see `scripts/send-newsletter.mjs`).

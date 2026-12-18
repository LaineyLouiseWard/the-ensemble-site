"""Santa hats for the hero's little people: writes <out>/<author id>.png, the same avatar on a canvas
30% taller with a hat drawn on the head at the avatar's own pixel size. Originals are not touched."""
import sys, json, glob, os, colorsys
from PIL import Image
ROOT, OUT = sys.argv[1], sys.argv[2]
SKIP = {'anonymous'}                          # already Santa
RECOLOUR = {'anton'}                          # wears a tall hat already: it turns red with a white brim and bobble
RED, DARK, WHITE, SHADE = (228, 59, 68, 255), (162, 38, 51, 255), (255, 255, 255, 255), (214, 227, 233, 255)
ART_ROWS = 26                                  # every avatar is drawn 26 art pixels tall
GROW = 1.3


def hat(n):
    """Hat on an art-pixel grid for a band n pixels wide: fur band, cone leaning right, bobble at the tip."""
    rows = []
    i = 1
    while n - 2 * i >= 2:
        rows.append((i + i // 2, n - 2 * i)); i += 1      # (x offset, width) of each cone row, bottom to top
    top_x, top_w = rows[-1]
    w = max(n, top_x + top_w + 2); hgt = len(rows) + 2
    im = Image.new('RGBA', (w, hgt + 1), (0, 0, 0, 0)); px = im.load()
    for r, (x0, wd) in enumerate(rows):
        y = hgt - 2 - r
        for x in range(x0, x0 + wd):
            px[x, y] = DARK if x == x0 + wd - 1 and wd > 2 else RED      # shaded right edge
    by = hgt - 1                                                           # band: two rows
    for x in range(n):
        px[x, by] = WHITE; px[x, by + 1] = SHADE if x in (0, n - 1) else WHITE
    bx, byy = top_x + top_w, hgt - 1 - len(rows)                           # bobble hangs off the tip
    for dx in (0, 1):
        for dy in (0, 1): px[min(w - 1, bx + dx), byy + dy] = WHITE
    return im


os.makedirs(OUT, exist_ok=True)
for f in sorted(glob.glob(f'{ROOT}/src/content/authors/*.json')):
    aid = os.path.basename(f)[:-5]
    if aid in SKIP: continue
    av = Image.open(ROOT + '/public' + json.load(open(f))['avatar']).convert('RGBA')
    x0, y0, x1, y1 = av.getbbox(); b = (y1 - y0) / ART_ROWS; px = av.load()
    if aid in RECOLOUR:
        H2 = round(av.height * GROW); padx = round(2 * b)
        out = Image.new('RGBA', (av.width + 2 * padx, H2), (0, 0, 0, 0)); hat_rows = 7.2 * b; brim = (7.0 * b, 8.3 * b)
        for y in range(y0, y1):
            for x in range(x0, x1):
                r, g, bl, a = px[x, y]
                hh, ss, vv = colorsys.rgb_to_hsv(r / 255, g / 255, bl / 255)
                if a and 0.80 < hh < 0.96 and ss > 0.3 and y - y0 < brim[1]:       # the hat's purples
                    if y - y0 >= brim[0] - 0.5: px[x, y] = WHITE if vv > 0.42 else SHADE          # brim -> fur
                    else: px[x, y] = tuple(round(255 * c) for c in colorsys.hsv_to_rgb(0.985, min(1, ss * 1.05), min(1, vv * 1.95))) + (a,)
        out.alpha_composite(av, (padx, H2 - av.height))
        tx = padx + x0 + round(0.3 * b); ty = H2 - av.height + y0 - round(0.6 * b)   # bobble on the bent tip
        for yy2 in range(round(2 * b)):
            for xx2 in range(round(2 * b)): out.putpixel((tx + xx2, ty + yy2), WHITE)
        out.save(f'{OUT}/{aid}.png'); print(aid, 'recoloured', out.size); continue
    yy = min(av.height - 1, round(y0 + 1.5 * b))                           # a row just under the crown
    xs = [x for x in range(av.width) if px[x, yy][3] > 128]
    span = (xs[-1] + 1 - xs[0]) / b
    n = max(7, min(11, round(span) + 1))
    h = hat(n); hs = h.resize((round(h.width * b), round(h.height * b)), Image.NEAREST)
    H2 = round(av.height * GROW); padx = max(0, round(2 * b))
    out = Image.new('RGBA', (av.width + 2 * padx, H2), (0, 0, 0, 0))
    out.alpha_composite(av, (padx, H2 - av.height))
    cx = padx + (xs[0] + xs[-1] + 1) / 2
    hx = round(cx - n * b / 2); hy = (H2 - av.height) + y0 + round(1.0 * b) - hs.height   # band covers the top art row
    out.alpha_composite(hs, (max(0, hx), max(0, hy)))
    out.save(f'{OUT}/{aid}.png'); print(aid, 'block %.2f' % b, 'span %.1f' % span, 'band', n, out.size)

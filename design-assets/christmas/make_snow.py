"""Snowy versions of the hero's land (3.png) and foreground (4.png) layers.
Only the ground changes: its greens are swapped for snow shades. Trees and bushes stay as drawn.
The snowman and the small lit cabin are saved as their own pictures."""
import sys
from PIL import Image

SRC, OUT = sys.argv[1], sys.argv[2]
h = lambda s: tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))
hexof = lambda c: '#%02x%02x%02x' % c[:3]

# foreground grass -> snow (lightest grass = brightest snow)
GROUND4 = {
    '#51ad62': '#f6f8f7', '#45a460': '#e7eef0', '#428f41': '#d6e3e9',
    '#1f7f41': '#bfd4de', '#156a33': '#a3c0cf', '#6d974d': '#dfe8ea',
    # flower heads melt into the snow, stalks turn to frosted reeds
    '#f9c758': '#f6f8f7', '#eaedeb': '#f6f8f7', '#08ceb1': '#9fd0df', '#022974': '#7fa9bf',
    # odd greens that turn up only as a few specks in the grass
    '#1e8e60': '#bfd4de', '#0e7c4d': '#bfd4de', '#1ca672': '#d6e3e9', '#0b8748': '#bfd4de',
}
GRASS_TOP = {'#51ad62', '#45a460'}          # the two shades the top edge of the grass is drawn in
# far land -> slightly bluer snow that brightens toward the viewer, so it meets the foreground without a step; its tree line stays
LAND3 = {'#1ca672': '#e6eef1', '#6cb184': '#d5e2e9', '#ccd278': '#eef3f4', '#99c07f': '#d2e1e8', '#8cbc80': '#d2e1e8', '#61a96e': '#c6d9e3'}


# snowman, drawn at the layer's own pixel size and lit from the upper left like the trees
SM = {'W': '#ffffff', 'w': '#e9f0f2', 's': '#c6d6e0', 'd': '#9db8c9', 'k': '#312921', 'o': '#f08a3c', 'O': '#c9652b',
      'r': '#e43b44', 'R': '#a22633', 'b': '#594736'}


# one character per pixel; the letters are the SM shades above, '.' is empty
SNOWMAN = [
    ".....kkkkk.....",
    ".....kkkkk.....",
    ".....rrrrR.....",
    "...kkkkkkkkk...",
    ".....Wwwws.....",
    "....WwkwkwD....",
    "..Oowwwwwsd....",
    "....wwwwwsd....",
    "....rrrrrrR....",
    "b...WwwwwrRd...",
    ".b.WwwwkwrRsD.b",
    "b.bWwwwwwrRsDb.",
    "...bwwwkwwssD..",
    "....wwwwwssD...",
    "...WWwwwwwsD...",
    "..WWwwwkwwwsD..",
    "..WwwwwwwwwsD..",
    "..wwwwwwwwssD..",
    "..wwwwwwwsssD..",
    "...wwwwwsssD...",
    "....sssssdd....",
    "...xxxxxxxxxxx.",
]


# a cabin with lit windows, far off on the snow
CABIN = [
    "................WW......",
    "...............W........",
    "..............cc........",
    "........nnnnnnccnn......",
    "......nnnnnnnnccnnnm....",
    "....nnnnnnnnnnnnnnnnmm..",
    "..nnnnnnnnnnnnnnnnnnnmm.",
    ".mmmmmmmmmmmmmmmmmmmmmmm",
    "...BBBBBBBBBBBBBBBBBBk..",
    "...BByyBBBBBBBBBByyBBk..",
    "...BByYBBBkkkBBBByYBBk..",
    "...BBBBBBBkkkBBBBBBBBk..",
    "...BBBBBBBkkkBBBBBBBBk..",
    "..xxxxxxxxxxxxxxxxxxxxxx",
]
KEY = dict(SM, D=SM['d'], x='#b3cbd8',                      # x: shadow on the snow
           n='#ffffff', m='#c6d6e0', B='#594736', y='#f9c758', Y='#feae34', c='#a22633')


def stamp(px, grid, cx, base):
    """Draw a grid with its bottom row on `base`, centred on column cx."""
    w = len(grid[0])
    for r, line in enumerate(grid):
        assert len(line) == w, (r, line)
        for c, ch in enumerate(line):
            if ch != '.':
                px[cx - w // 2 + c, base - len(grid) + 1 + r] = h(KEY[ch]) + (255,)


def layer3():
    im = Image.open(f'{SRC}/3.png').convert('RGBA'); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            c = px[x, y]
            if c[3] and hexof(c) in LAND3:
                px[x, y] = h(LAND3[hexof(c)]) + (c[3],)
    im.save(f'{OUT}/3.png')


def layer4():
    im = Image.open(f'{SRC}/4.png').convert('RGBA'); px = im.load()
    W, H = im.size
    first = [next((y for y in range(H) if px[x, y][3]), H) for x in range(W)]
    # ground line: where nothing grows above the grass the first pixel gives it; under trees and bushes it is
    # the first row from which the column is grass-top shades for 3 pixels running
    ground = []
    for x in range(W):
        y = first[x]
        if not (y >= 268 and hexof(px[x, y]) in GRASS_TOP):
            y = next((v for v in range(max(first[x], 262), H - 3)
                      if all(hexof(px[x, v + d]) in GRASS_TOP for d in range(3))), None)
        ground.append(y)
    known = [x for x in range(W) if ground[x] is not None]
    for x in range(W):                      # columns with no clear edge take their neighbours' line
        if ground[x] is None:
            l = max((k for k in known if k < x), default=None); r = min((k for k in known if k > x), default=None)
            ground[x] = ground[r] if l is None else ground[l] if r is None else round(ground[l] + (ground[r] - ground[l]) * (x - l) / (r - l))
    # one-column dips in the line come from a stray dark pixel in the grass edge; level them with their neighbours
    for x in range(W):
        near = sorted(ground[(x + d) % W] for d in range(-4, 5))
        if ground[x] > near[4] + 2: ground[x] = near[4]
    for x in range(W):
        for y in range(ground[x], H):
            c = px[x, y]
            if c[3] and hexof(c) in GROUND4:
                px[x, y] = h(GROUND4[hexof(c)]) + (c[3],)
    im.save(f'{OUT}/4.png')




def sprite(grid, name):
    """The snowman and the cabin are separate pictures, so the page can make them links.
    On the land layer they sit at x 393, y 222 (snowman) and x 106, y 225 (cabin); see SCENERY in ParallaxHero.astro."""
    im = Image.new('RGBA', (len(grid[0]), len(grid)), (0, 0, 0, 0))
    stamp(im.load(), grid, len(grid[0]) // 2, len(grid) - 1)
    im.save(f'{OUT}/{name}')


layer3(); layer4(); sprite(SNOWMAN, 'snowman.png'); sprite(CABIN, 'cabin.png')

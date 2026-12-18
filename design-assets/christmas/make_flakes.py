"""Two see-through tiles of snowflakes, the size of the other hero layers (576x324): small far flakes and fewer near ones."""
import sys, random
from PIL import Image
out = sys.argv[1]
def tile(name, n, size, alphas, seed):
    rnd = random.Random(seed); im = Image.new('RGBA', (576, 324), (0, 0, 0, 0)); px = im.load(); placed = []
    while len(placed) < n:
        x, y = rnd.randrange(2, 572), rnd.randrange(2, 320)
        if any(abs(x - a) < 14 and abs(y - b) < 14 for a, b in placed): continue   # keep flakes apart, no clumps
        placed.append((x, y)); al = rnd.choice(alphas)
        for dx in range(size):
            for dy in range(size): px[x + dx, y + dy] = (255, 255, 255, al)
    im.save(f'{out}/{name}')
tile('snow-far.png', 110, 1, (150, 190, 230), 7)
tile('snow-near.png', 34, 2, (215, 245), 11)

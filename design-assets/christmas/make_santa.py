"""Flying Santa strip (4 gallop frames) from the CC0 'Holiday Expansion Set' sheet by ZomBCool
(https://opengameart.org/content/holiday-expansion-set). Each frame is the artist's own
sleigh-and-reindeer frame with two more harnessed reindeer added in front, Rudolph leading."""
import sys
from PIL import Image
sheet = Image.open(sys.argv[1]).convert('RGBA'); out = sys.argv[2]
FW, FH, N = 80, 20, 4
plain = [sheet.crop((64 + 48 * f, 28, 112 + 48 * f, 48)) for f in range(4)]   # sleigh + harnessed reindeer
rud = [sheet.crop((64 + 48 * f, 60, 112 + 48 * f, 80)) for f in range(4)]     # sleigh + harnessed Rudolph
strip = Image.new('RGBA', (FW * N, FH), (0, 0, 0, 0))
for f in range(N):
    fr = Image.new('RGBA', (FW, FH), (0, 0, 0, 0))
    fr.alpha_composite(plain[f], (0, 0))
    fr.alpha_composite(plain[(f + 2) % 4].crop((32, 0, 48, 20)), (48, 0))
    fr.alpha_composite(rud[(f + 1) % 4].crop((32, 0, 48, 20)), (64, 0))
    strip.alpha_composite(fr, (FW * f, 0))
strip.save(out)

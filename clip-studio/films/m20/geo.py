"""m20: the measures and the times that the pages, the flaps, the scene and the sound share."""
COLS, ROWS, CW, CH = 32, 36, .5, .75                  # the wall: 32 × 36 flaps, a page is 800 × 1350 (25 × 37.5 each)
W, H = COLS * CW, ROWS * CH; Z0 = 1.7; DUR = 14.8; FD, GAP = .115, .082      # a flap's fall, and the time between two falls of the same place
SOON, NIGHT, DUSK, DAY, BOOK, EN, BRAND, BLANK = range(8)
T = dict(live=2.5, pick=5.95, pic=6.02, day=8.05, book=9.0, en=10.15, out=11.95, brand=12.05)

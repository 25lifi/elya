#!/bin/bash
# ./sheet.sh <name> <positions...>  → desktop + mobile contact sheets in $SH, plus errors and overflow check
n=$1; shift; SH=${SH:-/tmp/elya-shots}; mkdir -p $SH; rm -f $SH/$n-desktop-*.png $SH/$n-mobile-*.png
node shoot.cjs $n $SH/$n desktop "$@" 2>&1 | tail -3
node shoot.cjs $n $SH/$n mobile "$@" 2>&1 | tail -3
node ovf.cjs $n | tail -1
python3 - "$n" "$SH" <<'PY'
import sys,glob
from PIL import Image
n,SH=sys.argv[1:]
d=[Image.open(f) for f in sorted(glob.glob(f'{SH}/{n}-desktop-*.png'))]
W=720;h=int(860*W/1440);rows=(len(d)+1)//2
s=Image.new('RGB',(W*2,h*rows),'#888')
for i,im in enumerate(d): s.paste(im.resize((W,h)),((i%2)*W,(i//2)*h))
s.save(f'{SH}/{n}-D.png')
m=[Image.open(f) for f in sorted(glob.glob(f'{SH}/{n}-mobile-*.png'))]
s=Image.new('RGB',(390*len(m),m[0].height),'#888')
for i,im in enumerate(m): s.paste(im,(i*390,0))
if s.width>1900: s=s.resize((1900,int(s.height*1900/s.width)))
s.save(f'{SH}/{n}-M.png')
PY

"""elyaweb logo generator — outlines text from the self-hosted Cormorant font so SVGs need no font."""
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
f=TTFont('site/assets/fonts/cormorant-garamond-latin-600-normal.woff2')
gs=f.getGlyphSet(); cmap=f.getBestCmap(); hm=f['hmtx']; ASC=760
def path(s, x0=0, track=0):
    x=x0; out=[]
    for ch in s:
        g=cmap[ord(ch)]; p=SVGPathPen(gs); gs[g].draw(TransformPen(p,(1,0,0,-1,x,ASC))); out.append(p.getCommands()); x+=hm[g][0]+track
    return ' '.join(out), x
A,xa=path('elya',0,-6); B,xb=path('web',xa+4,-6)
W=int(xb)+40
STAR="M0,-60 C6,-12 12,-6 60,0 C12,6 6,12 0,60 C-6,12 -12,6 -60,0 C-12,-6 -6,-12 0,-60Z"
def word(ink,acc,label=True):
    # star sits above the y of "elya" like a spark of light
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="-20 180 {W+120} 820" role="img" aria-label="elyaweb">
<path d="{A}" fill="{ink}"/><path d="{B}" fill="{acc}"/>
<path d="{STAR}" transform="translate({W+40} 300) scale(1.05)" fill="{acc}"/></svg>'''
open('site/assets/img/logo.svg','w').write(word('#F8F6F1','#D6C4E5'))
open('site/assets/img/logo-dark.svg','w').write(word('#21082F','#7A3FA0'))
open('site/assets/img/logo-compact.svg','w').write(word('#F8F6F1','#D6C4E5'))
E,ew=path('e')
bp=BoundsPen(gs); gs[cmap[ord('e')]].draw(bp); x0,y0,x1,y1=bp.bounds
s=300/(y1-y0); tx=256-(x0+x1)/2*s; ty=270+(y1+y0)/2*s- ASC*s
def mark(bg1,bg2,ink,acc,rx=112):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><defs><radialGradient id="g" cx=".75" cy=".15" r="1"><stop offset="0" stop-color="{bg1}"/><stop offset="1" stop-color="{bg2}"/></radialGradient></defs>
<rect width="512" height="512" rx="{rx}" fill="url(#g)"/>
<g transform="translate({tx:.1f} {ty:.1f}) scale({s:.4f})"><path d="{E}" fill="{ink}"/></g>
<path d="{STAR}" transform="translate(372 138) scale(.62)" fill="{acc}"/></svg>'''
open('site/assets/img/favicon.svg','w').write(mark('#54266D','#16051F','#F8F6F1','#D6C4E5'))
open('site/assets/img/mark-square.svg','w').write(mark('#54266D','#16051F','#F8F6F1','#D6C4E5',0))
open('site/assets/img/wordmark-path.txt','w').write(A+' '+B)
print(W)

# profile picture (safe for circular crop): smaller e, centred, star inside the circle
s2=230/(y1-y0); tx2=256-(x0+x1)/2*s2-10; ty2=262+(y1+y0)/2*s2-ASC*s2
open('site/assets/img/profile.svg','w').write(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><defs><radialGradient id="g" cx=".7" cy=".2" r="1"><stop offset="0" stop-color="#54266D"/><stop offset="1" stop-color="#14041C"/></radialGradient></defs>
<rect width="512" height="512" fill="url(#g)"/><g transform="translate({tx2:.1f} {ty2:.1f}) scale({s2:.4f})"><path d="{E}" fill="#F8F6F1"/></g>
<path d="{STAR}" transform="translate(338 170) scale(.5)" fill="#D6C4E5"/></svg>''')

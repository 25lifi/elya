# stills → the film's pictures: jpg for the places, a see-through mask for the bottle
cd /home/user/clip-studio; ../clip-studio/.venv/bin/python - <<'P'
import cv2, numpy as np, os, glob
S='out/films/m05-set/'; D='films/m05/img/'
for f in glob.glob(S+'*.png'):
    n=os.path.basename(f)[:-4]; a=cv2.imread(f)
    if n=='mask':
        g=a.max(-1); b=np.zeros(g.shape+(4,),'uint8'); b[...,:3]=255; b[...,3]=g; cv2.imwrite(D+'mask.png',b)
    elif not os.path.exists(D+n+'.jpg') or os.path.getmtime(D+n+'.jpg')<os.path.getmtime(f): cv2.imwrite(D+n+'.jpg',a,[1,96])
m=cv2.imread(D+'mask.png',-1)[...,3]
for n in ('dune','water','rose','pop','oud'):
    if os.path.exists(D+n+'.jpg'):
        a=cv2.imread(D+n+'.jpg'); cv2.imwrite(D+'cut-'+n+'.png',np.dstack([a,cv2.resize(m,a.shape[1::-1],interpolation=cv2.INTER_AREA)]))
print(sorted(os.listdir(D)))
P

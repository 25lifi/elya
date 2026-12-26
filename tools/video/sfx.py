"""Original sound effects synthesised in code (no samples): whoosh, pop, click, ding, error, riser, swoosh-down. 48 kHz WAV."""
import numpy as np, wave, sys, os
SR=48000; out=sys.argv[1]; os.makedirs(out,exist_ok=True)
rng=np.random.default_rng(7)
def save(n,x):
    x=x/ (np.abs(x).max()+1e-9)*0.8; s=(np.stack([x,x],1)*32767).astype(np.int16)
    w=wave.open(f'{out}/{n}.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(s.tobytes());w.close()
def t(d): return np.arange(int(SR*d))/SR
def lp(x,a):  # one-pole lowpass with time-varying coefficient
    y=np.zeros_like(x);p=0
    for i in range(len(x)): p+=a[i]*(x[i]-p);y[i]=p
    return y
# whoosh: noise through sweeping lowpass, bell envelope
d=0.55;tt=t(d);n=rng.standard_normal(len(tt));env=np.sin(np.pi*tt/d)**2
save('whoosh',lp(n,0.02+0.25*np.sin(np.pi*tt/d)**3)*env)
# pop: quick pitch-drop sine
tt=t(0.14);f=900*np.exp(-tt*25)+250;save('pop',np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*30))
# click
tt=t(0.05);save('click',(rng.standard_normal(len(tt))*np.exp(-tt*300)+np.sin(2*np.pi*2400*tt)*np.exp(-tt*150)*.6))
# ding: two partials
tt=t(1.1);save('ding',(np.sin(2*np.pi*1318*tt)+.5*np.sin(2*np.pi*2637*tt)+.3*np.sin(2*np.pi*1975*tt))*np.exp(-tt*4.5))
# error: low double buzz
tt=t(0.32);b=np.sign(np.sin(2*np.pi*140*tt))*.5+np.sin(2*np.pi*70*tt);g=((tt<.12)|((tt>.17)&(tt<.3))).astype(float);save('error',lp(b*g,np.full(len(tt),.15)))
# riser: rising filtered noise + tone
d=1.2;tt=t(d);n=rng.standard_normal(len(tt));save('riser',lp(n,0.01+0.3*(tt/d)**2)*(tt/d)**1.5+0.3*np.sin(2*np.pi*np.cumsum(300+900*(tt/d)**2)/SR)*(tt/d)**2)
# tick (soft UI tick for word pops)
tt=t(0.03);save('tick',np.sin(2*np.pi*3200*tt)*np.exp(-tt*220))
print('sfx ok')

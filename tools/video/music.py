"""Original background music, synthesised in code (no samples, no third-party audio) -> royalty-free by construction.
Two moods: 'warm' (slow pads + soft pluck arpeggio) and 'bright' (faster pulse). 30 s, 48 kHz stereo WAV."""
import numpy as np, wave, sys, os
SR=48000
def note(f,d,a=.01,r=.6,shape='sine'):
    t=np.arange(int(SR*d))/SR
    w=np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*2*f*t)*np.exp(-t*3) if shape=='pluck' else np.sin(2*np.pi*f*t)+.2*np.sin(2*np.pi*f*1.002*t)+.12*np.sin(2*np.pi*2*f*t)
    env=np.minimum(1,t/a)*(np.exp(-t*4) if shape=='pluck' else np.minimum(1,(d-t)/r).clip(0,1))
    return w*env
def hz(m): return 440*2**((m-69)/12)
def track(mood,dur=30):
    out=np.zeros((int(SR*(dur+8)),2))
    prog=[[57,60,64,67],[53,57,60,64],[48,52,55,59],[55,59,62,65]] if mood=='warm' else [[60,64,67,71],[57,60,64,67],[53,57,60,65],[55,59,62,67]]
    bar=4.0 if mood=='warm' else 2.4
    step=bar/8
    i=0;t=0.0
    while t<dur:
        ch=prog[i%4];s=int(t*SR)
        for m in ch:  # pad
            n=note(hz(m),bar+.8,a=.8,r=1.2)*.07
            out[s:s+len(n),0]+=n;out[s:s+len(n),1]+=n*.9
        b=note(hz(ch[0]-24),bar,a=.05,r=.5)*.12;out[s:s+len(b)]+=b[:,None]
        for k in range(8):  # pluck arpeggio
            m=ch[[0,2,1,3,2,1,3,2][k]]+12;n=note(hz(m),step*2.5,shape='pluck')*.08
            p=s+int(k*step*SR);pan=.5+.35*np.sin(k)
            out[p:p+len(n),0]+=n*(1-pan)*1.4;out[p:p+len(n),1]+=n*pan*1.4
        t+=bar;i+=1
    out=out[:int(SR*dur)]
    # simple echo for space
    d=int(SR*.33);out[d:]+=out[:-d]*.25
    fade=np.ones(len(out));fl=int(SR*1.5);fade[:int(SR*.3)]=np.linspace(0,1,int(SR*.3));fade[-fl:]=np.linspace(1,0,fl)
    out*=fade[:,None];out/=np.abs(out).max()/0.7
    return (out*32767).astype(np.int16)
os.makedirs(sys.argv[1],exist_ok=True)
for mood in ['warm','bright']:
    w=wave.open(f'{sys.argv[1]}/elyaweb-original-{mood}.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(track(mood).tobytes());w.close()
print('music ok')

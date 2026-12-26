"""Élya studio v3 — audio mix, muxed with the rendered video.
usage: python mix.py ep01 OUT.mp4   (uses ep01/voice.wav when it exists)
  with "music" in the timeline: music bed (ducked under the voice) + sound cues + voice
  with "music": null          : no music at all, only the interface sounds (and the voice when there is one), ready for the owner's own track
a cue is [time, name, gain] or [time, name, gain, pan 0..1]"""
import json, os, subprocess, sys
ep, out = sys.argv[1:3]; H = os.path.dirname(os.path.abspath(__file__)); P = f'{H}/{ep}'
TL = json.load(open(f'{P}/timeline.json', encoding='utf-8')); END = TL['END']
voice = f'{P}/voice.wav' if os.path.exists(f'{P}/voice.wav') else None
if not TL.get('music'):
    import numpy as np, soundfile as sf
    SR = 48000; bed = np.zeros((int(END * SR) + SR, 2)); lib = {}
    for c in TL['sfx']:
        t, n, g = c[:3]
        if n not in lib: lib[n] = sf.read(f'{H}/sfx/{n}.wav', always_2d=True)[0]
        x = lib[n] * g * 0.9
        if len(c) > 3: x = x * np.array([2 * (1 - c[3]), 2 * c[3]]).clip(0, 1.4)
        i = max(0, int(t * SR)); x = x[:len(bed) - i]; bed[i:i + len(x)] += x
    bed = bed[:int(END * SR)]; bed = np.tanh(bed * 1.05) / 1.05 * 1.4      # a soft ceiling where cues pile up, then up to a level that still reads under a music track
    fo = int(SR * 0.03); bed[-fo:] *= np.linspace(1, 0, fo)[:, None]
    sf.write(f'{P}/sfx.wav', bed.astype(np.float32), SR)
    ins = ['-i', f'{P}/video.mp4', '-i', f'{P}/sfx.wav']
    if voice:
        at = int(TL.get('voice_at', 0) * 1000)
        fc = f'[2:a]highpass=f=70,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=140,loudnorm=I=-16:TP=-2,aresample=48000,adelay={at}|{at}[vo];[1:a]volume=0.8[fx];[fx][vo]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.89:level=false[a]'
        ins += ['-i', voice]
    else: fc = '[1:a]alimiter=limit=0.89:level=false[a]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-t', f'{END:.3f}', out], check=True)
    print(out, 'no music,', len(TL['sfx']), 'sound cues,', 'with voice' if voice else 'no voice'); sys.exit(0)
ins = ['-i', f'{P}/video.mp4', '-i', f'{H}/music/elyaweb-{TL["music"]}.wav']
names = sorted({n for _, n, _ in TL['sfx']})
for n in names: ins += ['-i', f'{H}/sfx/{n}.wav']
fc = []; labels = []
for j, (t, n, g) in enumerate(TL['sfx']):
    idx = 2 + names.index(n); ms = max(0, int(t * 1000))
    fc.append(f'[{idx}:a]adelay={ms}|{ms},volume={g * 0.55:.3f}[s{j}]'); labels.append(f'[s{j}]')
# copies of each sfx input are needed when one input feeds several cues
used = {}
for j, (t, n, g) in enumerate(TL['sfx']): used.setdefault(n, []).append(j)
split = []
for n, js in used.items():
    idx = 2 + names.index(n)
    if len(js) > 1:
        split.append(f'[{idx}:a]asplit={len(js)}' + ''.join(f'[x{j}]' for j in js))
        for j in js: fc[j] = fc[j].replace(f'[{idx}:a]', f'[x{j}]', 1)
fc = split + fc
fc.append(f'[1:a]atrim=duration={END:.3f},afade=t=in:d=0.05,afade=t=out:st={END - 1.6:.3f}:d=1.6,volume=0.30[mus0]')
fc.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0:duration=longest,atrim=duration={END:.3f}[sfx]')
if voice:
    vi = len(ins) // 2; ins += ['-i', voice]
    fc.append(f'[{vi}:a]highpass=f=70,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=140,loudnorm=I=-16:TP=-2,asplit=2[vo][sc]')
    fc.append('[mus0][sc]sidechaincompress=threshold=0.03:ratio=5:attack=25:release=350:makeup=1[mus]')
    fc.append('[mus][sfx][vo]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9[a]')
else:
    fc.append('[mus0][sfx]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9[a]')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '0:v', '-map', '[a]', '-c:v', 'copy',
                '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-t', f'{END:.3f}', out], check=True)
print(out, 'voice' if voice else 'no voice yet')

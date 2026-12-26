"""Remove one spoken line from an episode's real voice and keep everything in sync.
Cuts EP/voice.wav between a and b (seconds, chosen in the pauses around the line), inserts `pad` seconds of silence,
removes the line from script.json and timing.json and shifts every later word. usage: python cutline.py ep01 6 23.92 27.66 0.35"""
import json, sys, os, subprocess
ep, li, a, b, pad = sys.argv[1], int(sys.argv[2]), *map(float, sys.argv[3:6]); H = os.path.dirname(os.path.abspath(__file__)); P = f'{H}/{ep}'
f = 0.03
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{P}/voice.wav', '-filter_complex',
    f'[0:a]asplit=2[x][y];[x]atrim=0:{a + f},asetpts=PTS-STARTPTS,afade=t=out:st={a}:d={f},apad=pad_dur={pad}[p];'
    f'[y]atrim=start={b - f},asetpts=PTS-STARTPTS,afade=t=in:d={f}[q];[p][q]concat=n=2:v=0:a=1[o]', '-map', '[o]', f'{P}/voice.cut.wav'], check=True)
os.replace(f'{P}/voice.cut.wav', f'{P}/voice.wav')
shift = (b - a) - pad - f
S = json.load(open(f'{P}/script.json', encoding='utf-8')); gone = S['lines'].pop(li)
L = json.load(open(f'{P}/timing.json', encoding='utf-8')); L.pop(li)
for l in L[li:]:
    l['s'] = round(l['s'] - shift, 3); l['e'] = round(l['e'] - shift, 3)
    for w in l['words']: w['s'] = round(w['s'] - shift, 3); w['e'] = round(w['e'] - shift, 3)
for i, l in enumerate(L): l['i'] = i
json.dump(S, open(f'{P}/script.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(L, open(f'{P}/timing.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(f'{P}/voice-text.txt', 'w', encoding='utf-8').write('\n'.join((l.get('tag', '') + ' ' + l['text']).strip() for l in S['lines']) + '\n')
print(ep, 'removed line', li, repr(gone['text']), 'shift', round(shift, 3))

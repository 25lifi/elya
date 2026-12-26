"""Few words over a finished film: the voice's line as a quiet caption, and a closing line that says what Élya does. Drawn by Chromium in Alexandria, laid on with ffmpeg.
  films/gNN.words.json = {"voice": [[time, "file.wav"]…], "lines": [[from, to, "text", {"y": .70, "size": 46, "kind": "say"|"end", "sub": "…"}]…]}
  python3 films/words.py g03 in.mp4 out.mp4 [WIDTH]     (WIDTH 720 for previews, 1080 for finals; sizes are for 720)
Text stays between 9% and 80% of the height: TikTok covers the rest."""
import json, os, subprocess, sys, tempfile
R = '/home/user/clip-studio'
JS = r"""
const {chromium}=require('playwright');const fs=require('fs');(async()=>{const [,,spec,out,w]=process.argv;const S=JSON.parse(fs.readFileSync(spec)),W=+w,H=W*16/9,k=W/720;
const b=await chromium.launch();const p=await b.newPage({viewport:{width:W,height:H}});
for(let i=0;i<S.length;i++){const [,,t,o={}]=S[i],end=o.kind==='end',y=(o.y??.70)*H,sz=(o.size??(end?50:44))*k,mark=t.replace(/\*(.+?)\*/g,'<b>$1</b>');
await p.setContent(`<style>@font-face{font-family:Al;src:url(file:///root/.local/share/fonts/alexandria/Alexandria[wght].ttf);font-weight:100 900}*{margin:0}body{width:${W}px;height:${H}px;background:transparent;position:relative;font-family:Al,Alexandria;color:#fdf8ee;text-align:center;direction:rtl}
.w{position:absolute;left:${end?4:6}%;right:${end?4:6}%;top:${y}px;transform:translateY(-50%);text-wrap:balance;text-shadow:0 0 ${3*k}px rgba(10,3,14,.75),0 ${2*k}px ${14*k}px rgba(10,3,14,.8),0 0 ${44*k}px rgba(10,3,14,.6)}
.t{font-weight:${end?600:560};font-size:${sz}px;line-height:1.42}.t b{font-weight:760;color:#f4d59c}.s{font-weight:420;font-size:${26*k}px;line-height:1.5;margin-top:${10*k}px;color:#fdf8ee}.s bdi{direction:ltr;letter-spacing:.02em}</style>${o.veil?`<div style="position:absolute;inset:0 0 auto 0;height:38%;background:linear-gradient(rgba(16,6,14,${o.veil}),rgba(16,6,14,${o.veil*.72}) 45%,transparent)"></div>`:''}<div class=w><div class=t>${mark}</div>${o.sub?`<div class=s>${o.sub}</div>`:''}</div>`);
await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:`${out}/${i}.png`,omitBackground:true});
const r=await p.evaluate(()=>{const r=document.querySelector('.w').getBoundingClientRect();return [r.top/innerHeight,r.bottom/innerHeight]});if(r[0]<.09||r[1]>.80){console.error('text leaves the safe area',t,r);process.exit(1)}}
await b.close()})()"""


def lay(film, src, out, width=720, extra=('-b:v', '6500k', '-maxrate', '8000k', '-bufsize', '12000k', '-preset', 'slow', '-profile:v', 'high')):
    L = json.load(open(f'{R}/films/{film}.words.json'))['lines']; d = tempfile.mkdtemp(dir=f'{R}/out/films'); js, sp = d + '/w.cjs', d + '/s.json'; open(js, 'w').write(JS); json.dump(L, open(sp, 'w'), ensure_ascii=False)
    subprocess.run(['node', js, sp, d, str(width)], check=True); a = ['ffmpeg', '-v', 'error', '-y', '-i', src]; f = []; last = '0:v'
    for i, (t0, t1, _, *o) in enumerate(L):
        end_ = bool(o) and o[0].get('kind') == 'end'
        a += ['-loop', '1', '-t', f'{t1 - t0:.3f}', '-r', '60', '-i', f'{d}/{i}.png']; f += [f'[{i + 1}:v]format=rgba,fade=in:st=0:d=0.22:alpha=1{'' if end_ else f',fade=out:st={t1 - t0 - .22:.3f}:d=0.22:alpha=1'},setpts=PTS+{t0}/TB[w{i}]', f"[{last}][w{i}]overlay=0:0:eof_action=pass:format=auto[v{i}]"]; last = f'v{i}'
    subprocess.run([*a, '-filter_complex', ';'.join(f) + f';[{last}]format=yuv420p[o]', '-map', '[o]', '-map', '0:a', '-c:v', 'libx264', *extra, '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'copy', '-movflags', '+faststart', out], check=True)
    subprocess.run(['rm', '-r', d]); print(out, f'{os.path.getsize(out) / 1e6:.1f} MB')


if __name__ == '__main__': lay(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 720)


def still(film, i, frame, out, width=720):
    """One line over one picture, to choose its place before the film is ready."""
    L = [json.load(open(f'{R}/films/{film}.words.json'))['lines'][i]]; d = tempfile.mkdtemp(dir=f'{R}/out/films'); js, sp = d + '/w.cjs', d + '/s.json'; open(js, 'w').write(JS); json.dump(L, open(sp, 'w'), ensure_ascii=False)
    subprocess.run(['node', js, sp, d, str(width)], check=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', frame, '-i', f'{d}/0.png', '-filter_complex', f'[0]scale={width}:{width * 16 // 9}[a];[a][1]overlay', '-frames:v', '1', out], check=True); subprocess.run(['rm', '-r', d])

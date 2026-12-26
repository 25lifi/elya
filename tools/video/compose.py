"""Compose 1080x1920 vertical ads from real screen recordings + rendered layers.
Outputs marketing/videos/{with-music,no-music}/elyaweb-vNN-*.mp4 (H.264, 30 fps, AAC)."""
import json, subprocess, os, sys
R='marketing/src/rec'; LY='marketing/src/vlayers'; OUT='marketing/videos'
scenes=json.loads(subprocess.check_output(['node','-e','console.log(JSON.stringify(require("./tools/video/scenes.js")))']))
only=sys.argv[1:]
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
for d in ['with-music','no-music']: os.makedirs(f'{OUT}/{d}',exist_ok=True)
for i,sc in enumerate(scenes):
    vid=sc['id']
    if only and vid not in only: continue
    rec=f'{R}/{vid}.mp4'
    if not os.path.exists(rec): print('missing',vid); continue
    mac=sc.get('device')=='mac'
    x,y,w,h=(60,700,960,600) if mac else (240,450,600,1298)
    ss=0.5; L=min(dur(rec)-ss-0.1,19.0); T=L+3.2
    sw=L*0.46  # switch hook -> second message
    mood='bright' if i%2 else 'warm'
    fc=(f"[1:v]trim=start={ss}:duration={L},setpts=PTS-STARTPTS,scale={w}:{h}:flags=lanczos,tpad=stop_mode=clone:stop_duration=4[rec];"
        f"[0:v][rec]overlay={x}:{y}:shortest=0[b1];[b1][2:v]overlay=0:0[b2];"
        f"[3:v]format=rgba,fade=in:st=0:d=0.25:alpha=1,fade=out:st={sw-0.3:.2f}:d=0.3:alpha=1[ta];"
        f"[4:v]format=rgba,fade=in:st={sw:.2f}:d=0.35:alpha=1,fade=out:st={L-0.4:.2f}:d=0.3:alpha=1[tb];"
        f"[b2][ta]overlay=0:0[b3];[b3][tb]overlay=0:0[b4];"
        f"[5:v]format=rgba,fade=in:st={L-0.35:.2f}:d=0.5:alpha=1[end];[b4][end]overlay=0:0,trim=duration={T:.2f},fps=30,format=yuv420p[v]")
    inp=['-loop','1','-t',f'{T+1}','-i',f'{LY}/{vid}/bg.png','-i',rec]
    for f in [f'{LY}/{vid}/mask.png',f'{LY}/{vid}/a.png',f'{LY}/{vid}/b.png',f'{LY}/end.png']: inp+=['-loop','1','-t',f'{T+1}','-i',f]
    n=f'elyaweb-{vid}.mp4'
    nomus=f'{OUT}/no-music/{n}'
    subprocess.run(['ffmpeg','-y','-loglevel','error',*inp,'-f','lavfi','-t',f'{T:.2f}','-i','anullsrc=r=48000:cl=stereo','-filter_complex',fc,'-map','[v]','-map','6:a',
        '-c:v','libx264','-preset','slow','-crf','19','-profile:v','high','-pix_fmt','yuv420p','-movflags','+faststart','-c:a','aac','-b:a','128k','-shortest',nomus],check=True)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',nomus,'-i',f'{OUT}/music/elyaweb-original-{mood}.wav','-filter_complex',
        f'[1:a]atrim=duration={T:.2f},afade=t=out:st={T-1.2:.2f}:d=1.2,volume=0.9[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart','-shortest',f'{OUT}/with-music/{n}'],check=True)
    print(vid, f'{T:.1f}s', mood)

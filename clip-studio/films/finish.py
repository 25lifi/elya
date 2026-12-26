"""Picture + voice + effects + words → the clip to look at.   .venv/bin/python films/finish.py g03 deliver/elya-cgi03-cliff-720p.mp4 out.mp4 [WIDTH]
The picture comes from make.py; the voice and the words from films/gNN.words.json; the effects are mixed again so they step back under the voice."""
import json, os, subprocess, sys
R = '/home/user/clip-studio'; os.chdir(R); sys.path[:0] = [R, R + '/films']
import mix, words
f, src, out = sys.argv[1:4]; w = int(sys.argv[4]) if len(sys.argv) > 4 else 720; v = json.load(open(f'films/{f}.words.json'))['voice']; wav = f'out/films/{f}.voiced.wav'; tmp = out[:-4] + '.t.mp4'
mix.render(f, wav, v); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', tmp], check=True)
words.lay(f, tmp, out, w, *([('-crf', '14', '-preset', 'slow', '-profile:v', 'high')] if w > 720 else [])); os.remove(tmp)

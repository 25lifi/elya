// Render an episode: drive comp.html frame by frame in Chromium and pipe PNG frames to ffmpeg.
// usage: node render.js ep01 out.mp4 [fps] [--stills t1,t2,...]
const {chromium} = require('playwright'); const {spawn} = require('child_process'); const fs = require('fs');
const [ep, out, fpsArg] = process.argv.slice(2); const FPS = +(fpsArg || 60);
const TL = JSON.parse(fs.readFileSync(`${__dirname}/${ep}/timeline.json`, 'utf8'));
const si = process.argv.indexOf('--stills');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({viewport: {width: 1080, height: 1920}, deviceScaleFactor: 1});
  await p.goto('http://127.0.0.1:8812/studio3/' + (process.env.COMP || 'comp.html')); await p.evaluate((d) => window.setup(d), TL); await p.waitForTimeout(500);
  if (si > 0) {
    for (const t of process.argv[si + 1].split(',').map(Number)) { await p.evaluate((t) => seek(t), t); await p.screenshot({path: `${out}-${t}.png`}); }
    await b.close(); return;
  }
  const N = Math.round(TL.END * FPS);
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], {stdio: ['pipe', 'inherit', 'inherit']});
  for (let i = 0; i < N; i++) {
    await p.evaluate((t) => seek(t), i / FPS);
    const buf = await p.screenshot({type: 'png'});
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
    if (i % 300 === 0) console.log('frame', i, '/', N);
  }
  ff.stdin.end(); await new Promise((r) => ff.on('close', r)); await b.close(); console.log('video', out, N, 'frames');
})();

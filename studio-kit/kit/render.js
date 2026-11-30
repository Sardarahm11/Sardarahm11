// HTML page -> MP4 / stills. The page defines window.renderAt(t) (may be async) and sets window.ready=true.
// Pages are served over a local http server rooted at "/", so ES modules / import maps work with absolute paths
// e.g. <script type="importmap">{"imports":{"three":"/home/claude/toolkit/node/node_modules/three/build/three.module.js"}}</script>
// Usage: node render.js page.html stills outdir 1.5 4.2 ...
//        node render.js page.html startFrame endFrame out.mp4 [fps]      (env W,H default 1080x1920; ALPHA=1 -> ProRes 4444 .mov)
const { chromium } = require('playwright'); const { spawn } = require('child_process'); const fs = require('fs'); const path = require('path'); const http = require('http');
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.gif': 'image/gif', '.mp4': 'video/mp4', '.webm': 'video/webm', '.mp3': 'audio/mpeg', '.wav': 'audio/wav', '.ttf': 'font/ttf', '.otf': 'font/otf', '.woff': 'font/woff', '.woff2': 'font/woff2', '.glb': 'model/gltf-binary', '.gltf': 'model/gltf+json', '.hdr': 'application/octet-stream', '.wasm': 'application/wasm', '.lottie': 'application/zip' };
function serve() {
  return new Promise(res => {
    const s = http.createServer((q, r) => {
      const f = decodeURIComponent(q.url.split('?')[0]);
      fs.stat(f, (e, st) => {
        if (e || !st.isFile()) { r.writeHead(404); return r.end(); }
        r.writeHead(200, { 'Content-Type': MIME[path.extname(f).toLowerCase()] || 'application/octet-stream', 'Access-Control-Allow-Origin': '*' });
        fs.createReadStream(f).pipe(r);
      });
    }).listen(0, '127.0.0.1', () => res(s));
  });
}
(async () => {
  const a = process.argv.slice(2); const W = +(process.env.W || 1080), H = +(process.env.H || 1920); const ALPHA = process.env.ALPHA === '1';
  const srv = await serve(); const port = srv.address().port;
  const b = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: W, height: H } });
  p.on('pageerror', e => console.log('PAGEERR', e.message));
  p.on('console', m => { if (m.type() === 'error') console.log('CONSOLE', m.text()); });
  await p.goto(`http://127.0.0.1:${port}${path.resolve(a[0])}`); await p.waitForFunction('window.ready===true', null, { timeout: 180000 });
  // GSAP timelines are thenables, so never await renderAt's return value unless it is a real Promise
  const seek = t => p.evaluate(`(()=>{const r=renderAt(${t});return (r instanceof Promise)?r.then(()=>0):0})()`);
  const shot = o => p.screenshot(ALPHA ? { type: 'png', omitBackground: true, ...o } : { type: 'jpeg', quality: 95, ...o });
  if (a[1] === 'stills') {
    fs.mkdirSync(a[2], { recursive: true });
    for (const t of a.slice(3)) { await seek(t); await p.screenshot({ path: `${a[2]}/s_${(+t).toFixed(2).padStart(6, '0')}.jpg`, type: 'jpeg', quality: 90 }); }
    await b.close(); srv.close(); return;
  }
  const s = +a[1], e = +a[2], out = a[3], FPS = +a[4] || 30, tmp = out.replace(/\.(mp4|mov)$/, '') + '.part' + path.extname(out);
  const enc = ALPHA ? ['-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le']
    : ['-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709'];
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', ALPHA ? 'png' : 'mjpeg', '-i', '-', ...enc, tmp]);
  for (let f = s; f < e; f++) { await seek((f / FPS).toFixed(5)); const buf = await shot(); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); }
  ff.stdin.end(); const rc = await new Promise(r => ff.on('close', r)); if (rc === 0) fs.renameSync(tmp, out); console.log('done', s, e, rc); await b.close(); srv.close();
})();

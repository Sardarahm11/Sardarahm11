/* FX pack — deterministic helpers for frame-seeked video pages (everything is a function of time t).
   <script src="/home/claude/toolkit/js/gsap.min.js"></script> (+ plugins) then <script src="/home/claude/toolkit/fx/fx.js"></script> */
(function (G) {
  const FX = {};
  FX.rng = function (seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
  FX.hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
  FX.clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  FX.ease = { out: p => 1 - Math.pow(1 - p, 3), inOut: p => p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2, expo: p => p === 1 ? 1 : 1 - Math.pow(2, -10 * p), back: p => { const c = 1.70158; return 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); } };
  FX.prog = (t, start, dur) => FX.clamp((t - start) / dur);

  // split text into spans: by 'chars' | 'words' | 'lines'(manual \n)
  FX.split = function (el, by = 'chars') {
    const txt = el.textContent; el.textContent = ''; el.setAttribute('aria-label', txt); const out = [];
    const parts = by === 'words' ? txt.split(/(\s+)/) : Array.from(txt);
    for (const p of parts) {
      if (/^\s+$/.test(p)) { el.appendChild(document.createTextNode(p)); continue; }
      const s = document.createElement('span'); s.textContent = p; s.style.display = 'inline-block'; s.style.whiteSpace = 'pre'; el.appendChild(s); out.push(s);
    }
    // gradient text (background-clip:text) does not reach inline-block children: give each piece the parent's
    // gradient, sized and offset to the parent box so the whole word still reads as one continuous gradient
    const cs = getComputedStyle(el);
    if ((cs.webkitBackgroundClip || cs.backgroundClip) === 'text' && cs.backgroundImage !== 'none') {
      const W = el.offsetWidth, H = el.offsetHeight;
      for (const s of out) Object.assign(s.style, { backgroundImage: cs.backgroundImage, backgroundSize: `${W}px ${H}px`, backgroundPosition: `${-s.offsetLeft}px ${-s.offsetTop}px`, webkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent' });
      el.style.backgroundImage = 'none'; // the parent's own clipped gradient would otherwise leave a stray sliver
    }
    return out;
  };

  // text shine: a bright band sweeping across the letters only. Animate the returned element's --sweep 100% -> 0%
  FX.shine = function (el, color = 'rgba(255,255,255,.95)') {
    const s = document.createElement('span'); s.className = 'fx-shine'; s.textContent = el.getAttribute('aria-label') || el.textContent;
    s.style.setProperty('--shine', color); if (getComputedStyle(el).position === 'static') el.style.position = 'relative'; el.appendChild(s); return s;
  };

  // number counter bound to a GSAP timeline: FX.counter(tl, el, 0, 1e6, at, dur, {prefix:'$', decimals:0})
  FX.counter = function (tl, el, from, to, at, dur, o = {}) {
    const obj = { v: from }; const fmt = v => (o.prefix || '') + Number(v).toLocaleString('en-US', { minimumFractionDigits: o.decimals || 0, maximumFractionDigits: o.decimals || 0 }) + (o.suffix || '');
    el.textContent = fmt(from);
    tl.to(obj, { v: to, duration: dur, ease: o.ease || 'power3.out', onUpdate: () => el.textContent = fmt(obj.v) }, at);
  };

  // typewriter: reveals text over [at, at+dur]
  FX.typewriter = function (tl, el, text, at, dur, caret = true) {
    const obj = { n: 0 }; el.textContent = '';
    tl.to(obj, { n: text.length, duration: dur, ease: 'none', onUpdate: () => { const n = Math.round(obj.n); el.textContent = text.slice(0, n) + (caret && n < text.length ? '▍' : ''); } }, at);
  };

  // glitch bursts on a .fx-glitch element (CSS vars), deterministic per time
  FX.glitch = function (el, t, bursts, seed = 1) {
    let on = false; for (const [s, d] of bursts) if (t >= s && t < s + d) on = true;
    if (!on) { el.style.setProperty('--gx', '0px'); el.style.setProperty('--gy', '0px'); el.style.setProperty('--gclip', 'inset(0 0 100% 0)'); el.style.transform = ''; return; }
    const f = Math.floor(t * 30) + seed * 1000, r = i => FX.hash(f * 13 + i);
    const top = r(1) * 80, h = 6 + r(2) * 30;
    el.style.setProperty('--gx', ((r(3) - .5) * 40) + 'px'); el.style.setProperty('--gy', ((r(4) - .5) * 10) + 'px');
    el.style.setProperty('--gclip', `inset(${top}% 0 ${Math.max(0, 100 - top - h)}% 0)`);
    el.style.transform = `translateX(${(r(5) - .5) * 24}px) skewX(${(r(6) - .5) * 10}deg)`;
  };

  // camera shake value at time t
  FX.shake = (t, at, dur, amp = 18, seed = 3) => { const p = FX.prog(t, at, dur); if (p <= 0 || p >= 1) return { x: 0, y: 0, r: 0 }; const k = (1 - p) * amp, f = Math.floor(t * 60); return { x: (FX.hash(f + seed) - .5) * 2 * k, y: (FX.hash(f + seed + 7) - .5) * 2 * k, r: (FX.hash(f + seed + 13) - .5) * k * .1 }; };

  // particle field on a canvas: dust/bokeh/sparks. draw(t)
  FX.particles = function (canvas, o = {}) {
    const W = canvas.width = o.w || canvas.clientWidth || 1080, H = canvas.height = o.h || canvas.clientHeight || 1920; const ctx = canvas.getContext('2d');
    const rnd = FX.rng(o.seed || 7), N = o.count || 140, col = o.color || [245, 197, 66];
    const P = Array.from({ length: N }, () => ({ x: rnd() * W, y: rnd() * H, r: (o.minR || 1.5) + rnd() * (o.maxR || 5), vx: (rnd() - .5) * (o.drift || 20), vy: -(o.rise || 30) * (0.3 + rnd()), ph: rnd() * 6.28, tw: .5 + rnd() * 2, blur: rnd() < (o.bokeh || .15) }));
    return { canvas, draw(t) {
      ctx.clearRect(0, 0, W, H);
      for (const p of P) {
        let x = (p.x + p.vx * t) % W, y = (p.y + p.vy * t) % H; if (x < 0) x += W; if (y < 0) y += H;
        const a = (0.35 + 0.65 * (0.5 + 0.5 * Math.sin(p.ph + t * p.tw))) * (o.alpha || 1), r = p.blur ? p.r * 4 : p.r;
        const g = ctx.createRadialGradient(x, y, 0, x, y, r * 2.2); g.addColorStop(0, `rgba(${col},${a})`); g.addColorStop(1, `rgba(${col},0)`);
        ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r * 2.2, 0, 6.283); ctx.fill();
      }
    } };
  };

  // radial burst (mo.js-style) on canvas at time t: FX.burst(ctx, cx, cy, t - t0, {count, radius, color})
  FX.burst = function (ctx, cx, cy, lt, o = {}) {
    if (lt < 0 || lt > (o.dur || .9)) return; const p = lt / (o.dur || .9), e = FX.ease.expo(p), n = o.count || 14, R = (o.radius || 260) * e;
    ctx.save(); ctx.globalAlpha = 1 - p; ctx.strokeStyle = o.color || '#f5c542'; ctx.lineWidth = (o.width || 6) * (1 - p) + 1; ctx.lineCap = 'round';
    for (let i = 0; i < n; i++) { const a = i / n * 6.283 + (o.rot || 0), r0 = R * .55, r1 = R; ctx.beginPath(); ctx.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0); ctx.lineTo(cx + Math.cos(a) * r1, cy + Math.sin(a) * r1); ctx.stroke(); }
    ctx.beginPath(); ctx.lineWidth = 3 * (1 - p); ctx.arc(cx, cy, R * .9, 0, 6.283); ctx.stroke(); ctx.restore();
  };

  // film grain on a canvas (deterministic per frame)
  FX.grain = function (canvas, t, amount = 26) {
    const w = canvas.width = 540, h = canvas.height = 960, ctx = canvas.getContext('2d'), img = ctx.createImageData(w, h), r = FX.rng(Math.floor(t * 24) + 1);
    for (let i = 0; i < img.data.length; i += 4) { const v = 128 + (r() - .5) * 2 * amount; img.data[i] = img.data[i + 1] = img.data[i + 2] = v; img.data[i + 3] = 255; }
    ctx.putImageData(img, 0, 0);
  };

  // scene switcher: scenes = [{el, start, dur, tl, draw(lt)}]; shows only the active one
  FX.scenes = function (list) {
    return function (t) {
      for (const s of list) {
        const on = t >= s.start && t < s.start + s.dur; s.el.style.display = on ? '' : 'none';
        if (on) { const lt = t - s.start; if (s.tl) s.tl.seek(lt, false); if (s.draw) s.draw(lt); }
      }
    };
  };
  G.FX = FX;
})(window);

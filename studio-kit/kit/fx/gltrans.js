/* gl-transitions runner (100+ GLSL transitions). Deterministic: render(from, to, progress).
   const T = await GLTrans.create(canvas); T.render(fromCanvasOrImg, toCanvasOrImg, 'cube', 0.4);
   GLTrans.names lists all transitions after create(). */
(function (G) {
  const SRC = '/home/claude/toolkit/node/node_modules/gl-transitions/gl-transitions.json';
  const VS = `attribute vec2 p; varying vec2 _uv; void main(){ gl_Position=vec4(p,0.,1.); _uv=vec2(.5,.5)*(p+1.); }`;
  const wrapFS = (glsl) => `precision highp float; varying vec2 _uv; uniform sampler2D from, to; uniform float progress, ratio, _fromR, _toR;
vec4 getFromColor(vec2 uv){ return texture2D(from, vec2(uv.x, 1.-uv.y)); }
vec4 getToColor(vec2 uv){ return texture2D(to, vec2(uv.x, 1.-uv.y)); }
${glsl}
void main(){ gl_FragColor = transition(_uv); }`;
  async function create(canvas) {
    const list = await (await fetch(SRC)).json(); const byName = {}; for (const t of list) byName[t.name] = t;
    const gl = canvas.getContext('webgl', { preserveDrawingBuffer: true, premultipliedAlpha: false }); const progs = {};
    const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, -1, 1, 1, -1, 1, 1]), gl.STATIC_DRAW);
    const texs = [gl.createTexture(), gl.createTexture()];
    for (const t of texs) { gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); }
    function prog(name) {
      if (progs[name]) return progs[name]; const t = byName[name]; if (!t) throw new Error('no transition ' + name);
      const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(name + ': ' + gl.getShaderInfoLog(s)); return s; };
      const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, wrapFS(t.glsl))); gl.linkProgram(p);
      return progs[name] = { p, t };
    }
    function setParam(p, k, v, type) {
      const loc = gl.getUniformLocation(p, k); if (!loc) return; const a = Array.isArray(v) ? v : [v];
      if (type === 'int' || type === 'bool') gl.uniform1i(loc, +v); else if (type === 'ivec2') gl.uniform2iv(loc, a);
      else if (type === 'vec2') gl.uniform2fv(loc, a); else if (type === 'vec3') gl.uniform3fv(loc, a); else if (type === 'vec4') gl.uniform4fv(loc, a); else gl.uniform1f(loc, v);
    }
    return {
      names: list.map(t => t.name), gl,
      render(from, to, progress, name = 'fade', params = {}) {
        const { p, t } = prog(name); gl.viewport(0, 0, canvas.width, canvas.height); gl.useProgram(p);
        [from, to].forEach((img, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, texs[i]); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img); });
        gl.uniform1i(gl.getUniformLocation(p, 'from'), 0); gl.uniform1i(gl.getUniformLocation(p, 'to'), 1);
        gl.uniform1f(gl.getUniformLocation(p, 'progress'), progress); gl.uniform1f(gl.getUniformLocation(p, 'ratio'), canvas.width / canvas.height);
        const all = Object.assign({}, t.defaultParams || {}, params); for (const k in all) setParam(p, k, all[k], (t.paramsTypes || {})[k]);
        const loc = gl.getAttribLocation(p, 'p'); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0); gl.drawArrays(gl.TRIANGLES, 0, 6);
      }
    };
  }
  G.GLTrans = { create };
})(window);

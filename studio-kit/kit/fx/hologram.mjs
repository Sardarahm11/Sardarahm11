// Hologram / 3D helpers for three.js (WebGL2 works in the renderer via SwiftShader).
// import map: {"imports":{"three":"/home/claude/toolkit/node/node_modules/three/build/three.module.js",
//              "three/addons/":"/home/claude/toolkit/node/node_modules/three/examples/jsm/"}}
import * as THREE from 'three';

export function hologramMaterial(color = 0x47f5ff, o = {}) {
  return new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
    uniforms: { uTime: { value: 0 }, uColor: { value: new THREE.Color(color) }, uLines: { value: o.lines || 120 }, uFlicker: { value: o.flicker ?? 1 }, uAlpha: { value: o.alpha ?? 1 } },
    vertexShader: `varying vec3 vN; varying vec3 vView; varying vec3 vW;
      void main(){ vec4 w = modelMatrix*vec4(position,1.); vW=w.xyz; vN=normalize(normalMatrix*normal); vec4 mv=viewMatrix*w; vView=normalize(-mv.xyz); gl_Position=projectionMatrix*mv; }`,
    fragmentShader: `uniform float uTime,uLines,uFlicker,uAlpha; uniform vec3 uColor; varying vec3 vN; varying vec3 vView; varying vec3 vW;
      float h(float n){return fract(sin(n)*43758.5453);}
      void main(){ float fres = pow(1.-abs(dot(normalize(vN),normalize(vView))), 2.2);
        float scan = smoothstep(.35,.5, fract(vW.y*uLines*.1 - uTime*1.5)) * .55 + .45;
        float band = smoothstep(.0,.02, abs(fract(vW.y*.35 - uTime*.4)-.5)-.47);
        float fl = mix(1., .82 + .18*h(floor(uTime*24.)), uFlicker);
        float a = (fres*1.25 + .12) * scan * fl + band*.5;
        gl_FragColor = vec4(uColor*(1.2+fres), a*uAlpha); }`
  });
}

// coin with a symbol drawn on canvas texture (gold PBR-ish or hologram)
export function makeCoin({ symbol = '₿', radius = 1, depth = .14, holo = false, color = 0xf5c542 } = {}) {
  const g = new THREE.CylinderGeometry(radius, radius, depth, 96, 1);
  const c = document.createElement('canvas'); c.width = c.height = 1024; const x = c.getContext('2d');
  const gr = x.createRadialGradient(512, 420, 60, 512, 512, 520); gr.addColorStop(0, '#fff3c4'); gr.addColorStop(.55, '#f5c542'); gr.addColorStop(1, '#8a6410');
  x.fillStyle = holo ? '#000' : gr; x.fillRect(0, 0, 1024, 1024);
  x.strokeStyle = holo ? '#47f5ff' : '#7a560c'; x.lineWidth = 26; x.beginPath(); x.arc(512, 512, 440, 0, 6.283); x.stroke();
  x.fillStyle = holo ? '#47f5ff' : '#6b4a08'; x.font = 'bold 560px Inter'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(symbol, 512, 545);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  const face = holo ? hologramMaterial() : new THREE.MeshStandardMaterial({ map: tex, metalness: .85, roughness: .28 });
  if (holo) { face.uniforms.uMap = { value: tex }; }
  const edge = holo ? hologramMaterial() : new THREE.MeshStandardMaterial({ color, metalness: 1, roughness: .25 });
  const m = new THREE.Mesh(g, [edge, face, face]); m.rotation.x = Math.PI / 2; const grp = new THREE.Group(); grp.add(m); return grp;
}

export function makeHoloGlobe(radius = 1.2, color = 0x47f5ff) {
  const grp = new THREE.Group();
  const shell = new THREE.Mesh(new THREE.SphereGeometry(radius, 64, 48), hologramMaterial(color, { lines: 160 })); grp.add(shell);
  const wire = new THREE.LineSegments(new THREE.WireframeGeometry(new THREE.SphereGeometry(radius * 1.002, 24, 16)), new THREE.LineBasicMaterial({ color, transparent: true, opacity: .25, blending: THREE.AdditiveBlending }));
  grp.add(wire);
  for (let i = 0; i < 3; i++) { const ring = new THREE.Mesh(new THREE.TorusGeometry(radius * (1.35 + i * .18), .006, 8, 160), new THREE.MeshBasicMaterial({ color, transparent: true, opacity: .55 - i * .12, blending: THREE.AdditiveBlending })); ring.rotation.x = Math.PI / 2 + (i - 1) * .35; ring.userData.spin = (i % 2 ? -1 : 1) * (.4 + i * .2); grp.add(ring); }
  return grp;
}

// projector cone + base disc under a hologram
export function makeProjector(color = 0x47f5ff) {
  const grp = new THREE.Group();
  const cone = new THREE.Mesh(new THREE.ConeGeometry(1.6, 3.2, 64, 1, true), new THREE.MeshBasicMaterial({ color, transparent: true, opacity: .08, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, depthWrite: false }));
  cone.position.y = -0.2; grp.add(cone);
  const disc = new THREE.Mesh(new THREE.RingGeometry(.2, 1.6, 64), new THREE.MeshBasicMaterial({ color, transparent: true, opacity: .35, side: THREE.DoubleSide, blending: THREE.AdditiveBlending }));
  disc.rotation.x = -Math.PI / 2; disc.position.y = -1.8; grp.add(disc); return grp;
}

export function basicStage(canvas, { w = 1080, h = 1920, fov = 35, z = 7 } = {}) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
  renderer.setSize(w, h, false); renderer.setPixelRatio(1); renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.ACESFilmicToneMapping;
  const scene = new THREE.Scene(); const cam = new THREE.PerspectiveCamera(fov, w / h, .1, 100); cam.position.set(0, 0, z);
  scene.add(new THREE.AmbientLight(0xffffff, .5)); const key = new THREE.DirectionalLight(0xfff1d0, 3); key.position.set(3, 4, 5); scene.add(key);
  const rim = new THREE.DirectionalLight(0x88ccff, 2); rim.position.set(-4, -2, -3); scene.add(rim);
  return { renderer, scene, cam, THREE };
}
export { THREE };

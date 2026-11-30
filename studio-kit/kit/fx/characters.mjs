// Animated characters for frame-seeked videos (three.js). Deterministic: everything is set from time t.
// import { loadCharacter, CHAR, talkingFace } from '/home/claude/toolkit/fx/characters.mjs'
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';

const G = '/home/claude/toolkit/src/three-assets/examples/models/gltf/';
const K = '/home/claude/toolkit/src/gltf-samples/Models/';
// name -> file. Clips listed are the ones inside each file.
export const CHAR = {
  robot: G + 'RobotExpressive/RobotExpressive.glb',   // Dance Death Idle Jump No Punch Running Sitting Standing ThumbsUp Walking WalkJump Wave Yes
  soldier: G + 'Soldier.glb',                         // Idle Run TPose Walk
  xbot: G + 'Xbot.glb',                               // idle walk run + additive poses (agree, headShake, sneak_pose, sad_pose)
  michelle: G + 'Michelle.glb',                       // SambaDance
  readyplayer: G + 'readyplayer.me.glb',              // static avatar (pose it or use with Xbot clips)
  kira: G + 'kira.glb', facecap: G + 'facecap.glb',   // facecap = 52 ARKit face blendshapes
  horse: G + 'Horse.glb', flamingo: G + 'Flamingo.glb', parrot: G + 'Parrot.glb', stork: G + 'Stork.glb',
  fox: K + 'Fox/glTF-Binary/Fox.glb', cesiumman: K + 'CesiumMan/glTF-Binary/CesiumMan.glb', brainstem: K + 'BrainStem/glTF-Binary/BrainStem.glb',
  tokyo: G + 'LittlestTokyo.glb', ferrari: G + 'ferrari.glb', rolex: G + 'rolex.glb', helmet: G + 'DamagedHelmet/glTF/DamagedHelmet.gltf',
};

let _loader;
export function loader(renderer) {
  if (_loader) return _loader;
  _loader = new GLTFLoader();
  const ktx2 = new KTX2Loader().setTranscoderPath('/home/claude/toolkit/node/node_modules/three/examples/jsm/libs/basis/');
  if (renderer) ktx2.detectSupport(renderer);
  _loader.setKTX2Loader(ktx2); _loader.setMeshoptDecoder(MeshoptDecoder); return _loader;
}

// returns { root, gltf, mixer, clips:{name:AnimationClip}, actions:{name:Action}, pose(list, t) }
export async function loadCharacter(nameOrPath, renderer) {
  const gltf = await loader(renderer).loadAsync(CHAR[nameOrPath] || nameOrPath);
  const root = SkeletonUtils.clone(gltf.scene); root.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.frustumCulled = false; } });
  const mixer = new THREE.AnimationMixer(root); const clips = {}, actions = {};
  for (const c of gltf.animations) { clips[c.name] = c; const a = mixer.clipAction(c); a.play(); a.setEffectiveWeight(0); actions[c.name] = a; }
  // pose([{clip:'Dance', time: lt, weight: 1}, ...]) — blend any clips at explicit times (crossfades = weights you animate)
  function pose(list) {
    for (const n in actions) actions[n].setEffectiveWeight(0);
    for (const p of list) { const a = actions[p.clip]; if (!a) continue; a.setEffectiveWeight(p.weight ?? 1); a.time = p.loop === false ? Math.min(p.time, clips[p.clip].duration - 1e-3) : p.time % clips[p.clip].duration; }
    mixer.update(0);
  }
  return { root, gltf, mixer, clips, actions, pose, names: Object.keys(clips) };
}

// crossfade helper: play clip A then B from time `at` over `fade` seconds
export const sequence = (steps, t) => { // steps: [{clip, start}] sorted; returns pose list with 0.35s crossfades
  const out = []; const F = .35;
  steps.forEach((s, i) => {
    const next = steps[i + 1]; if (t < s.start) return;
    let w = FXsmooth((t - s.start) / F); if (i === 0) w = 1;
    if (next && t >= next.start) w *= 1 - FXsmooth((t - next.start) / F);
    if (w > 0) out.push({ clip: s.clip, time: t - s.start + (s.offset || 0), weight: w, loop: s.loop });
  });
  return out;
};
const FXsmooth = x => { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); };

// Rhubarb mouth shapes -> ARKit blendshape weights
export const VISEME = {
  X: {}, A: { mouthClose: .45, mouthPressLeft: .4, mouthPressRight: .4 },
  B: { jawOpen: .14, mouthStretchLeft: .2, mouthStretchRight: .2 }, C: { jawOpen: .32, mouthSmileLeft: .2, mouthSmileRight: .2 },
  D: { jawOpen: .62, mouthLowerDownLeft: .3, mouthLowerDownRight: .3 }, E: { jawOpen: .28, mouthFunnel: .55 },
  F: { jawOpen: .08, mouthPucker: .85 }, G: { jawOpen: .1, mouthRollLower: .55, mouthUpperUpLeft: .3, mouthUpperUpRight: .3 },
  H: { jawOpen: .3, tongueOut: .15 },
};
// talking face: drive morph targets from rhubarb cues (json.mouthCues) at time t, plus blinks, brows and head sway
export function talkingFace(root, cues, opts = {}) {
  const meshes = []; root.traverse(o => { if (o.morphTargetDictionary) meshes.push(o); });
  const head = opts.head || root;
  const set = (name, v) => { for (const m of meshes) { const i = m.morphTargetDictionary[name]; if (i !== undefined) m.morphTargetInfluences[i] = v; } };
  const all = new Set(); meshes.forEach(m => Object.keys(m.morphTargetDictionary).forEach(k => all.add(k)));
  return function at(t) {
    for (const k of all) set(k, 0);
    // viseme with 60ms blend into the next cue
    let i = cues.findIndex(c => t >= c.start && t < c.end); if (i < 0) i = cues.length - 1;
    const c = cues[i] || { value: 'X', start: 0, end: 1 }, n = cues[i + 1], blend = n ? FXsmooth((t - (c.end - .06)) / .06) : 0;
    const w = {}; for (const [k, v] of Object.entries(VISEME[c.value] || {})) w[k] = (w[k] || 0) + v * (1 - blend);
    if (n) for (const [k, v] of Object.entries(VISEME[n.value] || {})) w[k] = (w[k] || 0) + v * blend;
    for (const k in w) set(k, w[k] * (opts.intensity || 1));
    // blinks every ~3.1s, 0.16s long
    const bt = (t + .7) % 3.1; const blink = bt < .16 ? Math.sin(bt / .16 * Math.PI) : 0; set('eyeBlink_L', blink); set('eyeBlink_R', blink); set('eyeBlinkLeft', blink); set('eyeBlinkRight', blink);
    set('mouthSmile_L', .15); set('mouthSmile_R', .15); set('mouthSmileLeft', .15); set('mouthSmileRight', .15);
    const talk = c.value !== 'X' ? 1 : 0; set('browInnerUp', .15 + .2 * talk * (.5 + .5 * Math.sin(t * 3)));
    head.rotation.y = (opts.baseYaw || 0) + Math.sin(t * .9) * .08; head.rotation.x = Math.sin(t * 1.3 + 1) * .04 + talk * .02 * Math.sin(t * 9);
  };
}
export { THREE };

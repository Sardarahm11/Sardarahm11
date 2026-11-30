# Video Studio Toolkit (freelance chat) — everything here is installed and tested

## Render engines
- render.js — HTML page -> MP4/stills/alpha. Pages are served over local http (ES modules + import maps work with
  absolute paths). renderAt(t) may return a Promise; other returns (GSAP timelines are thenables) are ignored.
  `node render.js page.html stills outdir 1.5 4.2` | `node render.js page.html 0 300 seg.mp4 30` | ALPHA=1 -> ProRes 4444 .mov
  Parallel: `printf "0 240\n240 480\n" | xargs -P3 -L1 sh -c 'node render.js page.html $0 $1 seg_$0.mp4 30'` then concat -c copy.
- HyperFrames CLI 0.9.41 (node/node_modules/.bin/hyperframes). Needs:
  `export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell`
  Replace the CDN gsap in init's index.html with a local copy in assets/. Skills: docs/hyperframes-skills/ (hyperframes, cli,
  registry, media-use, reverse-any-video, style-sampling, slideshow, figma, remotion-to-hyperframes).
  Registry offline: src/hyperframes/registry (210 blocks, 239 components, examples).
- Remotion (node/node_modules/.bin/remotion) + @remotion/transitions, shapes, paths, noise, motion-blur, three, lottie, google-fonts
- Manim 0.22 (math/explainer animations): `manim -qh file.py Scene`
- moviepy 2, OpenCV 5, scikit-image, mediapipe (face/hand/pose tracking)
- WebGL2 works in headless Chrome (SwiftShader, software) -> three.js, shaders, gl-transitions all render.

## FX pack (fx/)
- fx.css: .fx-gold .fx-chrome .fx-neon(.fx-neon-pink) .fx-shine .fx-sweep(boxes) .fx-glass(.gold) .fx-vignette .fx-scanlines
  .fx-grid .fx-noise .fx-glitch[data-text] .fx-phone>.screen>.island .fx-chip
- fx.js (window.FX): rng/hash, split (keeps gradient text), shine, counter, typewriter, glitch, shake, particles, burst, grain, scenes
- hologram.mjs (three.js): hologramMaterial, makeCoin, makeHoloGlobe, makeProjector, basicStage
- gltrans.js (window.GLTrans): 214 GLSL transitions (Hologram, GlitchDisplace, LightStreaks, Shatter, PageCurl, Cube ...)
- showcase.html: working 8-scene example of all of the above (kinetic gold + shine, 3D hologram, RGB glitch, counter + burst,
  glass cards + crypto icons, chart draw, phone mockup, GL transitions)

## JS libraries (js/ and node/node_modules)
GSAP + all plugins (SplitText, MorphSVG, DrawSVG, ScrambleText, MotionPath, Physics2D, CustomEase/Bounce/Wiggle, Flip),
anime.js, Lottie + dotlottie, three.js + postprocessing + cannon-es, pixi.js + pixi-filters, tsParticles, mo.js, Theatre.js,
Matter.js, d3, rough.js, zdog, ECharts, Chart.js, reveal.js, typed.js, splitting, vivus, countup.js, simplex-noise,
chroma-js, opentype.js (text to path), qrcode, animate.css, canvas-confetti, lygia shader library (src/lygia)

## Assets
- fonts/: 50 families system-wide (Urdu/Arabic: Noto Nastaliq Urdu, Gulzar, Lateef, Cairo, Amiri, Reem Kufi, Lalezar...;
  display: Bebas Neue, Anton, Unbounded, Syne, Monoton, Orbitron...; serif: Playfair, Cinzel, Cormorant, Fraunces; script: Caveat,
  Kalam; retro: Press Start 2P, VT323; mono: JetBrains Mono, Space Mono) + Inter
- icons/: Lucide (4.1k) + Tabler (6.5k) SVG; node_modules/cryptocurrency-icons (coin logos), flag-icons, @twemoji/svg (emoji)
- three-assets: src/three-assets/examples (glTF models, HDRI/cube maps, 3D fonts)
- luts/: teal_orange, warm_gold, film_fade, cool_night, vivid_pop, mono_gold (`-vf lut3d=file.cube`)
- sfx/ (27): whoosh x3, riser, reverse_cymbal, boom, ka_ching, pop, tick, tap, shimmer, bells, glitch, swipe, notification,
  oud x3, ney, darbuka doum/tek, 808, kick, clap, hats, pad
- music/ (7 beds, 48 s, -16 LUFS, royalty-free, made here): cinematic_gold, trap_hype, arabic_oud_groove, lofi_chill,
  corporate_upbeat, tech_pulse, luxury_ambient. Regenerate any length: `python3 make_music.py 90`

## Audio / voice
- transcribe.py: Whisper turbo/small -> phrase JSON + SRT (`--lang ur|en`)
- tts.py: free local scratch voice (Kokoro 54 voices + Piper Ryan) — placeholder VO only, never spends ElevenLabs credits
- librosa (beat detection -> cut on the beat), pedalboard (reverb/chorus/compressor/pitch), noisereduce, pydub, rnnoise model
- Voice polish: highpass=75,equalizer,deesser,acompressor,alimiter,loudnorm=I=-17 ; final mix loudnorm I=-14 TP=-1.5

## Cutouts / video tools
- rmbg.py: image/video background removal (isnet general, u2net human) -> PNG / ProRes 4444 alpha
- ffmpeg: xfade (50+ transitions), vidstab, chromakey, zoompan, minterpolate, frei0r, ass subtitles, lut3d, drawtext
- bin/yt-dlp (only useful for GitHub-hosted media; other sites are blocked)

## Delivery
Mobile copy: `-c:v libx264 -crf 21 -maxrate 5M -bufsize 10M` (~30-40 MB per minute)

## Wave 3 — pro apps, AI, characters (setup3_apt.sh, setup3_ai.sh)
Machine: 2 CPUs, 7 GB RAM, no GPU. Run heavy AI jobs one at a time.
### Pro apps (open-source equivalents)
- blender 4.0 (3D, characters, VFX; like Cinema 4D/AE 3D): `blender -b -P blender/render_glb.py -- model.glb out --frames 1-48 --samples 32 [--action Dance_RobotArmature] [--gold] [--alpha]`
  Cycles CPU ~4 s/frame at 540x960. No OpenImageDenoise in this build (more samples or ffmpeg hqdn3d). Its Python needs python3-numpy (apt).
- melt / MLT 7.22 (the engine behind Kdenlive/Shotcut — scripted timeline editing), frei0r (136 effect plugins, also in ffmpeg)
- synfig 1.5 (2D vector animation, like Adobe Animate), inkscape 1.2 (vector), gimp 2.10 (batch), imagemagick, potrace (bitmap->vector)
- fluidsynth + FluidR3_GM soundfont: real-instrument music -> `python3 midi_music.py out.wav --style cinematic|pop|oriental --bpm 90 --bars 8`
- sox, rubberband (pitch/time stretch)
### AI (ai.py, CPU, models in models/hf + models/ai)
- `ai.py image "prompt" out.png` SD-Turbo 512x896 in ~40 s (bf16, sliced) -> then `ai.py upscale` x4 (Real-ESRGAN photo/anime, ~30 s for 256x448)
- `ai.py depth` / `ai.py parallax in.jpg out.mp4` (Depth-Anything-V2 2.5D "3D photo" camera move)
- `ai.py tts_ur "اردو"` (Meta MMS Urdu, Urdu script) / `tts_en` — scratch voices; his real voice = ElevenLabs clone, only with permission
- `ai.py music "prompt" out.wav --dur 12` MusicGen-small (~70 s for 8 s audio)
- Not feasible here: AI text-to-video / image-to-video (needs a GPU) -> use connected services (ElevenLabs, HyperFrames cloud, Canva) with permission.
### Characters
- fx/characters.mjs: loadCharacter(name) -> pose([{clip,time,weight}]), sequence() crossfades, talkingFace(root, rhubarbCues) ARKit lip-sync + blinks
  CHAR: robot (Dance Death Idle Jump No Punch Running Sitting Standing ThumbsUp Walking WalkJump Wave Yes), soldier (Idle Walk Run),
  xbot, michelle (samba), readyplayer, kira, facecap (52 face blendshapes), horse, flamingo, parrot, stork, fox, cesiumman, brainstem,
  tokyo, ferrari, rolex, helmet. Demo: fx/characters_demo.html
- Lip-sync: `bin/Rhubarb-Lip-Sync-1.13.0-Linux/rhubarb -r phonetic -f json -o cues.json voice.wav` (phonetic works for Urdu)
- 2D avatars: characters/avatars (31 DiceBear styles x 4 seeds); `node characters/make_avatars.mjs Name1 Name2` for more (check style licence)

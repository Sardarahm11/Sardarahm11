#!/bin/bash
set -u
T=/home/claude/toolkit; cd $T/src
clone() { [ -d "$2" ] || git clone -q --depth 1 --filter=blob:none ${3:+--sparse} "https://github.com/$1.git" "$2"; }
echo "== npm"
mkdir -p $T/node && cd $T/node && [ -f package.json ] || npm init -y >/dev/null
npm i --no-audit --no-fund --loglevel=error \
  pixi.js pixi-filters postprocessing three @tsparticles/all @tsparticles/engine @mojs/core typed.js splitting vivus \
  @theatre/core echarts chart.js reveal.js cannon-es simplex-noise chroma-js opentype.js zdog countup.js qrcode \
  animate.css @lottiefiles/dotlottie-web gl-transitions gl-transition cryptocurrency-icons flag-icons @twemoji/svg \
  hyperframes remotion @remotion/cli @remotion/renderer @remotion/bundler @remotion/transitions @remotion/shapes @remotion/paths @remotion/noise @remotion/motion-blur @remotion/three @remotion/lottie @remotion/google-fonts react react-dom \
  && echo "NPM OK" || echo "NPM FAIL"
cd $T/src
echo "== github"
clone heygen-com/hyperframes hyperframes
clone gl-transitions/gl-transitions gl-transitions
clone patriciogonzalezvivo/lygia lygia
clone hakimel/reveal.js revealjs
clone spothq/cryptocurrency-icons crypto-icons
clone mrdoob/three.js three-assets sparse && (cd three-assets && git sparse-checkout set examples/models/gltf examples/textures/equirectangular examples/textures/cube examples/fonts -q)
echo "== pip"
pip install -q --break-system-packages moviepy librosa pedalboard noisereduce pydub pysrt webvtt-py mediapipe sherpa-onnx scikit-image soundfile 2>&1 | tail -2; echo "PIP CORE DONE"
apt-get update -qq >/dev/null 2>&1; apt-get install -y -qq libcairo2-dev libpango1.0-dev pkg-config >/dev/null 2>&1; pip install -q --break-system-packages manim 2>&1 | tail -2; python3 -c "import manim;print('MANIM OK')" 2>&1 | tail -1
echo "== tts"
mkdir -p $T/models/tts && cd $T/models/tts
for m in kokoro-multi-lang-v1_0 vits-piper-en_US-ryan-high; do [ -d $m ] || (curl -sSL -o $m.tbz https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/$m.tar.bz2 && tar xjf $m.tbz && rm $m.tbz); done
mkdir -p $T/models/mediapipe && cd $T/models/mediapipe
cd $T && python3 make_luts.py >/dev/null && python3 make_sfx.py >/dev/null && python3 make_music.py >/dev/null && mkdir -p docs/hyperframes-skills && cp -r src/hyperframes/skills/* docs/hyperframes-skills/
echo "SETUP2 DONE"

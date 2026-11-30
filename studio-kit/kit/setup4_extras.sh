#!/bin/bash
# Wave-4 extras: crypto charts, brand logos, maps, extra motion + audio helpers. Safe to re-run.
set -u
T=/home/claude/toolkit; cd $T/src
clone() { [ -d "$2" ] || git clone -q --depth 1 --filter=blob:none ${3:+--sparse} "https://github.com/$1.git" "$2"; }
echo "== npm extras"
cd $T/node && npm i --no-audit --no-fund --loglevel=error \
  lightweight-charts simple-icons world-atlas topojson-client d3-geo flubber @svgdotjs/svg.js \
  lottie-web kute.js leader-line-new roughjs canvas-confetti split-type \
  && echo "NPM3 OK" || echo "NPM3 FAIL"
cd $T/src
echo "== logos / icons"
clone simple-icons/simple-icons simpleicons sparse && (cd simpleicons && git sparse-checkout set icons -q) && mkdir -p $T/icons/brands && cp simpleicons/icons/*.svg $T/icons/brands/
clone ErikThiart/cryptocurrency-icons crypto-icons-512 2>/dev/null
mkdir -p $T/icons/crypto && cp -r $T/node/node_modules/cryptocurrency-icons/svg $T/icons/crypto/ 2>/dev/null
clone FortAwesome/Font-Awesome fontawesome sparse && (cd fontawesome && git sparse-checkout set svgs -q) && cp -r fontawesome/svgs $T/icons/fontawesome
echo "== emoji font + extra fonts"
clone googlefonts/noto-emoji notoemoji sparse && (cd notoemoji && git sparse-checkout set fonts -q) && mkdir -p /root/.fonts/toolkit/emoji && cp notoemoji/fonts/NotoColorEmoji.ttf /root/.fonts/toolkit/emoji/ 2>/dev/null
cd $T/src/gf && for f in notosansarabic notokufiarabic rubik inter tektur exo2 chakrapetch rajdhani teko barlowcondensed khand saira bigshoulders instrumentserif ibmplexsans ibmplexmono notoserif; do git sparse-checkout add ofl/$f >/dev/null 2>&1; [ -d ofl/$f ] && mkdir -p $T/fonts/$f /root/.fonts/toolkit/$f && cp ofl/$f/*.ttf $T/fonts/$f/ && cp ofl/$f/*.ttf /root/.fonts/toolkit/$f/; done
fc-cache -f >/dev/null 2>&1
echo "== pip extras"
pip install -q --break-system-packages pyrubberband audiomentations demucs-infer 2>&1 | tail -1
pip install -q --break-system-packages opencv-contrib-python-headless scenedetect rich 2>&1 | tail -1
python3 -c "import scenedetect,cv2;print('PIP3 OK')"
echo "SETUP4 DONE"

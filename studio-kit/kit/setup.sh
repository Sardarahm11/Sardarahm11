#!/bin/bash
set -u
T=/home/claude/toolkit; mkdir -p $T/{js,icons,fonts,models,bin,src,luts,sfx}; cd $T/src
clone() { [ -d "$2" ] || git clone -q --depth 1 --filter=blob:none ${3:+--sparse} "https://github.com/$1.git" "$2"; }
rel() { [ -s "$2" ] || curl -sSL -m 1200 -o "$2.part" "$1" && mv "$2.part" "$2" 2>/dev/null; }
clone greensock/GSAP gsap && cp gsap/dist/*.min.js $T/js/
clone juliangarnier/anime anime && cp -r anime/dist $T/js/anime
clone airbnb/lottie-web lottie && cp lottie/build/player/lottie.min.js $T/js/
clone liabru/matter-js matter && cp matter/build/matter.min.js $T/js/
clone mrdoob/three.js three sparse && (cd three && git sparse-checkout set build examples/jsm -q) && cp -r three $T/js/three
clone d3/d3 d3; clone rough-stuff/rough rough; clone catdad/canvas-confetti confetti
clone lucide-icons/lucide lucide sparse && (cd lucide && git sparse-checkout set icons -q) && cp -r lucide/icons $T/icons/lucide
clone tabler/tabler-icons tabler sparse && (cd tabler && git sparse-checkout set icons -q) && cp -r tabler/icons $T/icons/tabler
clone google/fonts gf sparse
FONTS="notonastaliqurdu gulzar lateef mirza cairo tajawal almarai changa elmessiri reemkufi amiri arefruqaa rakkas lalezar marhey montserrat poppins spacegrotesk sora outfit manrope dmsans plusjakartasans urbanist unbounded syne bebasneue anton oswald archivoblack bricolagegrotesque playfairdisplay cormorantgaramond cinzel marcellus dmserifdisplay fraunces caveat kalam pressstart2p vt323 silkscreen orbitron audiowide righteous bungee monoton jetbrainsmono spacemono"
(cd gf && for f in $FONTS; do git sparse-checkout add ofl/$f >/dev/null 2>&1; done)
for f in $FONTS; do [ -d gf/ofl/$f ] && mkdir -p $T/fonts/$f && cp gf/ofl/$f/*.ttf $T/fonts/$f/ 2>/dev/null; done
curl -sSL -o $T/fonts/Inter.zip https://github.com/rsms/inter/releases/download/v4.0/Inter-4.0.zip && (cd $T/fonts && unzip -q -o Inter.zip -d inter && rm Inter.zip)
mkdir -p /root/.fonts/toolkit && cp -r $T/fonts/* /root/.fonts/toolkit/ && fc-cache -f >/dev/null 2>&1
clone GregorR/rnnoise-models rnnoise && cp -r rnnoise $T/models/rnnoise
rel https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-general-use.onnx $T/models/isnet-general-use.onnx
rel https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net_human_seg.onnx $T/models/u2net_human_seg.onnx
mkdir -p /home/claude/asr && cd /home/claude/asr
[ -d sherpa-onnx-v1.12.15-linux-x64-static ] || (curl -sSL -o b.tbz https://github.com/k2-fsa/sherpa-onnx/releases/download/v1.12.15/sherpa-onnx-v1.12.15-linux-x64-static.tar.bz2 && tar xjf b.tbz && rm b.tbz)
[ -d sherpa-onnx-whisper-small ] || (curl -sSL -o s.tbz https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-small.tar.bz2 && tar xjf s.tbz && rm s.tbz)
[ -d sherpa-onnx-whisper-turbo ] || (curl -sSL -o t.tbz https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-turbo.tar.bz2 && tar xjf t.tbz && rm t.tbz)
cd $T/src
rel https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp_linux $T/bin/yt-dlp && chmod +x $T/bin/yt-dlp
clone csteinmetz1/pyloudnorm pyloudnorm && echo "$T/src/pyloudnorm" > "$(python3 -c 'import site;print(site.getsitepackages()[0])')/toolkit_pyloudnorm.pth"
echo "SETUP DONE"

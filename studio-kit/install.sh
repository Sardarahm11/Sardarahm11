#!/bin/bash
# Poiison Studio toolkit: installs everything into /home/claude/toolkit and /home/claude/asr.
# Safe to re-run: every step skips what is already there. Logs go to /home/claude/toolkit/*.log
set -u
K="$(cd "$(dirname "$0")" && pwd)"; T=/home/claude/toolkit
export HF_HOME=$T/models/hf HF_HUB_DISABLE_XET=1 PIP_BREAK_SYSTEM_PACKAGES=1 DEBIAN_FRONTEND=noninteractive
mkdir -p $T/characters/avatars && cp -r "$K"/kit/* $T/ && cd $T

# 1) fonts, JS libs, Whisper (sherpa), yt-dlp, BG removal  +  2) HyperFrames, Remotion, npm libs, TTS
bash setup.sh > setup.log 2>&1 &
bash setup2.sh > setup2.log 2>&1
wait

# Python packages one by one (setup2's single pip line fails as a whole if one package fails)
for p in numpy scipy soundfile moviepy librosa pedalboard noisereduce pydub webvtt-py mediapipe sherpa-onnx \
         scikit-image onnxruntime pillow pyloudnorm faster-whisper; do pip install -q "$p" > /dev/null 2>&1 || echo "PIP FAIL $p"; done

# LUTs, SFX, music beds, HyperFrames docs
python3 make_luts.py > /dev/null
[ -f sfx/ka_ching.wav ] || python3 make_sfx.py > /dev/null
[ -f music/luxury_ambient.wav ] || python3 make_music.py > /dev/null
mkdir -p docs/hyperframes-skills && cp -r src/hyperframes/skills/* docs/hyperframes-skills/ 2>/dev/null

# 3) extras  4) Blender/Inkscape/GIMP/ImageMagick  5) AI models
bash setup4_extras.sh > setup4.log 2>&1
bash setup3_apt.sh > apt3.log 2>&1
pip install -q midiutil > /dev/null 2>&1
bash setup3_ai.sh > ai3.log 2>&1

# Manim (needs cairo/pango headers) and the av version faster-whisper works with
apt-get install -y -qq libcairo2-dev libpango1.0-dev pkg-config > /dev/null 2>&1
pip install -q manim > /dev/null 2>&1 || echo "PIP FAIL manim"
pip install -q "av==15.1.0" > /dev/null 2>&1

# faster-whisper models for word-level captions
python3 -c "
from faster_whisper import WhisperModel
for n in ['small', 'large-v3-turbo']: WhisperModel(n, device='cpu', compute_type='int8'); print('WHISPER OK', n)
" 2>&1 | grep WHISPER

# commands on PATH
ln -sf $T/bin/yt-dlp /usr/local/bin/yt-dlp
ln -sf $T/node/node_modules/.bin/hyperframes /usr/local/bin/hyperframes
ln -sf $T/node/node_modules/.bin/remotion /usr/local/bin/remotion
ln -sf $T/bin/Rhubarb-Lip-Sync-1.13.0-Linux/rhubarb /usr/local/bin/rhubarb
echo "STUDIO KIT DONE"

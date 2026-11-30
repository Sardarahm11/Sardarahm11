#!/bin/bash
set -u
T=/home/claude/toolkit; mkdir -p $T/models/ai $T/bin $T/characters; cd $T/src
clone() { [ -d "$2" ] || git clone -q --depth 1 --filter=blob:none ${3:+--sparse} "https://github.com/$1.git" "$2"; }
rel() { [ -s "$2" ] || (curl -sSL -m 1800 -o "$2.part" "$1" && mv "$2.part" "$2"); }
echo "== binaries (GitHub releases)"
cd $T/bin
rel https://github.com/DanielSWolf/rhubarb-lip-sync/releases/download/v1.13.0/Rhubarb-Lip-Sync-1.13.0-Linux.zip rhubarb.zip && unzip -q -o rhubarb.zip && rm -f rhubarb.zip
cd $T/models/ai
rel https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth RealESRGAN_x4plus.pth
rel https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-animevideov3.pth realesr-animevideov3.pth
echo "== characters"
cd $T/src
clone KhronosGroup/glTF-Sample-Assets gltf-samples sparse && (cd gltf-samples && git sparse-checkout set Models/Fox Models/CesiumMan Models/BrainStem Models/RiggedFigure Models/RiggedSimple Models/DamagedHelmet Models/Duck Models/Avocado Models/FlightHelmet -q)
cd $T/node && npm i --no-audit --no-fund --loglevel=error @dicebear/core @dicebear/collection && echo "DICEBEAR OK"
echo "== python AI"
pip install -q --break-system-packages torch torchvision 2>&1 | grep -vi warning | tail -2
pip install -q --break-system-packages transformers diffusers accelerate safetensors spandrel scipy sentencepiece 2>&1 | grep -vi warning | tail -2
python3 -c "import torch,transformers,diffusers,spandrel;print('TORCH',torch.__version__,'TF',transformers.__version__,'DIFF',diffusers.__version__)"
echo "== HF models"
export HF_HOME=$T/models/hf
python3 - <<'PY'
from huggingface_hub import snapshot_download
jobs = [
 ("facebook/mms-tts-urd-script_arabic", None),
 ("facebook/mms-tts-eng", None),
 ("depth-anything/Depth-Anything-V2-Small-hf", None),
 ("facebook/musicgen-small", ["*.json","*.safetensors","*.model","*.txt"]),
 ("stabilityai/sd-turbo", ["model_index.json","scheduler/*","text_encoder/config.json","text_encoder/model.fp16.safetensors","tokenizer/*","unet/config.json","unet/diffusion_pytorch_model.fp16.safetensors","vae/config.json","vae/diffusion_pytorch_model.fp16.safetensors"]),
]
for rid, pats in jobs:
    try:
        p = snapshot_download(rid, allow_patterns=pats); print("HF OK", rid)
    except Exception as e: print("HF FAIL", rid, str(e)[:200])
PY
pip cache purge >/dev/null 2>&1; cd $T/characters 2>/dev/null && node make_avatars.mjs
echo "AI3 DONE"

#!/usr/bin/env python3
"""Local AI tools (CPU). Models live in /home/claude/toolkit/models (HF_HOME=models/hf).
  python3 ai.py image  "prompt" out.png [--w 576 --h 1024 --steps 2 --seed 7]      SD-Turbo text->image
  python3 ai.py upscale in.png out.png [--model photo|anime] [--tile 256]            Real-ESRGAN x4
  python3 ai.py depth  in.jpg depth.png                                               Depth-Anything-V2 depth map
  python3 ai.py parallax in.jpg out.mp4 [--dur 5 --zoom 0.08 --w 1080 --h 1920]       2.5D "3D photo" camera move
  python3 ai.py tts_ur "اردو متن" out.wav | tts_en "text" out.wav                     MMS VITS voices (scratch VO)
  python3 ai.py music  "prompt" out.wav [--dur 12]                                    MusicGen-small
"""
import os, sys, math
os.environ.setdefault('HF_HOME', '/home/claude/toolkit/models/hf'); os.environ.setdefault('HF_HUB_OFFLINE', '1')
os.environ.setdefault('TOKENIZERS_PARALLELISM', 'false')
import numpy as np
M = '/home/claude/toolkit/models/ai'
a = sys.argv[1:]
def opt(k, d, T=str): return T(a[a.index(k) + 1]) if k in a else d

def image(prompt, out):
    import torch; from diffusers import AutoPipelineForText2Image
    torch.set_num_threads(os.cpu_count())
    # 7 GB RAM box: fp16 weights on disk, bf16 compute, sliced attention and tiled VAE keep a 512x896 image under ~4 GB
    dt = torch.bfloat16 if '--fp32' not in a else torch.float32
    p = AutoPipelineForText2Image.from_pretrained('stabilityai/sd-turbo', variant='fp16', torch_dtype=dt, low_cpu_mem_usage=True)
    p.enable_attention_slicing('max'); p.vae.enable_tiling(); p.vae.enable_slicing(); p.set_progress_bar_config(disable=True)
    W, H = opt('--w', 512, int) // 64 * 64, opt('--h', 896, int) // 64 * 64
    g = torch.Generator().manual_seed(opt('--seed', 7, int))
    with torch.inference_mode():
        im = p(prompt, negative_prompt=None, width=W, height=H, num_inference_steps=opt('--steps', 2, int), guidance_scale=0.0, generator=g).images[0]
    im.save(out); print('saved', out, im.size, '(upscale x2/x4 with: ai.py upscale)')

def upscale(src, out):
    import torch, spandrel; from PIL import Image
    torch.set_num_threads(os.cpu_count())
    w = f"{M}/{'realesr-animevideov3' if opt('--model', 'photo') == 'anime' else 'RealESRGAN_x4plus'}.pth"
    m = spandrel.ModelLoader().load_from_file(w).eval(); s = m.scale
    x = torch.from_numpy(np.asarray(Image.open(src).convert('RGB'))).float().permute(2, 0, 1)[None] / 255
    T = opt('--tile', 256, int); _, _, H, W = x.shape; y = torch.zeros(1, 3, H * s, W * s); pad = 16
    with torch.no_grad():
        for i in range(0, H, T):
            for j in range(0, W, T):
                i0, j0, i1, j1 = max(0, i - pad), max(0, j - pad), min(H, i + T + pad), min(W, j + T + pad)
                o = m(x[:, :, i0:i1, j0:j1])
                y[:, :, i * s:min(H, i + T) * s, j * s:min(W, j + T) * s] = o[:, :, (i - i0) * s:(i - i0 + min(T, H - i)) * s, (j - j0) * s:(j - j0 + min(T, W - j)) * s]
    Image.fromarray((y[0].clamp(0, 1).permute(1, 2, 0).numpy() * 255).round().astype(np.uint8)).save(out); print('saved', out, (W * s, H * s))

def _depth(src):
    from transformers import pipeline; from PIL import Image
    pipe = pipeline('depth-estimation', model='depth-anything/Depth-Anything-V2-Small-hf', device='cpu')
    im = Image.open(src).convert('RGB'); d = np.asarray(pipe(im)['depth'].resize(im.size)).astype(np.float32)
    return im, (d - d.min()) / (d.max() - d.min() + 1e-6)

def depth(src, out):
    from PIL import Image; _, d = _depth(src); Image.fromarray((d * 255).astype(np.uint8)).save(out); print('saved', out)

def parallax(src, out):
    import cv2, subprocess
    im, d = _depth(src); img = np.asarray(im)[:, :, ::-1]
    W, H = opt('--w', 1080, int), opt('--h', 1920, int); dur, fps, zoom = opt('--dur', 5.0, float), 30, opt('--zoom', .08, float)
    # cover-fit into WxH with margin for movement
    sc = max(W / img.shape[1], H / img.shape[0]) * 1.15
    img = cv2.resize(img, None, fx=sc, fy=sc, interpolation=cv2.INTER_LANCZOS4); d = cv2.resize(d, (img.shape[1], img.shape[0]))
    d = cv2.GaussianBlur(d, (0, 0), 3); h, w = d.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); cx, cy = w / 2, h / 2
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                           '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    N = int(dur * fps)
    for f in range(N):
        p = f / max(1, N - 1); e = p * p * (3 - 2 * p)
        z = 1 + zoom * e * (0.4 + d)          # near pixels zoom more than far ones
        dx = (e - .5) * 40 * d; dy = -(e - .5) * 18 * d
        mx = (cx + (xx - cx) / z - dx).astype(np.float32); my = (cy + (yy - cy) / z - dy).astype(np.float32)
        fr = cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        y0, x0 = (h - H) // 2, (w - W) // 2; ff.stdin.write(np.ascontiguousarray(fr[y0:y0 + H, x0:x0 + W]).tobytes())
    ff.stdin.close(); ff.wait(); print('saved', out)

def tts(text, out, rid):
    import torch, soundfile as sf; from transformers import VitsModel, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(rid); m = VitsModel.from_pretrained(rid).eval(); m.speaking_rate = opt('--speed', 1.0, float)
    torch.manual_seed(opt('--seed', 1, int))
    with torch.no_grad(): w = m(**tok(text, return_tensors='pt')).waveform[0].numpy()
    sf.write(out, w, m.config.sampling_rate); print('saved', out, f'{len(w) / m.config.sampling_rate:.2f}s')

def music(prompt, out):
    import torch, soundfile as sf; from transformers import AutoProcessor, MusicgenForConditionalGeneration
    torch.set_num_threads(os.cpu_count())
    pr = AutoProcessor.from_pretrained('facebook/musicgen-small'); m = MusicgenForConditionalGeneration.from_pretrained('facebook/musicgen-small').eval()
    n = int(opt('--dur', 12.0, float) * 50)
    with torch.no_grad(): w = m.generate(**pr(text=[prompt], padding=True, return_tensors='pt'), max_new_tokens=n, do_sample=True)[0, 0].numpy()
    sf.write(out, w, m.config.audio_encoder.sampling_rate); print('saved', out, f'{len(w) / m.config.audio_encoder.sampling_rate:.1f}s')

cmd = a[0]
if cmd == 'image': image(a[1], a[2])
elif cmd == 'upscale': upscale(a[1], a[2])
elif cmd == 'depth': depth(a[1], a[2])
elif cmd == 'parallax': parallax(a[1], a[2])
elif cmd == 'tts_ur': tts(a[1], a[2], 'facebook/mms-tts-urd-script_arabic')
elif cmd == 'tts_en': tts(a[1], a[2], 'facebook/mms-tts-eng')
elif cmd == 'music': music(a[1], a[2])
else: print(__doc__)

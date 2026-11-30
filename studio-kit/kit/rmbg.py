#!/usr/bin/env python3
"""Background removal.
Image: python3 rmbg.py in.jpg out.png [--human]
Video: python3 rmbg.py in.mp4 out.mov [--human]   (ProRes 4444 with alpha)"""
import sys, os, subprocess, tempfile, glob
import numpy as np, onnxruntime as ort
from PIL import Image

M = "/home/claude/toolkit/models"

class Cutter:
    def __init__(self, human=False):
        self.human = human
        path = f"{M}/u2net_human_seg.onnx" if human else f"{M}/isnet-general-use.onnx"
        self.sess = ort.InferenceSession(path, providers=["CPUExecutionProvider"])
        self.inp = self.sess.get_inputs()[0].name
        self.size = 320 if human else 1024

    def mask(self, img):
        im = img.convert("RGB").resize((self.size, self.size), Image.LANCZOS)
        x = np.asarray(im).astype(np.float32) / 255.0
        if self.human:
            x = (x - np.array([0.485, 0.456, 0.406])) / np.array([0.229, 0.224, 0.225])
        else:
            x = (x - 0.5) / 1.0
        x = x.transpose(2, 0, 1)[None].astype(np.float32)
        y = self.sess.run(None, {self.inp: x})[0][0, 0]
        y = (y - y.min()) / (y.max() - y.min() + 1e-8)
        return Image.fromarray((y * 255).astype(np.uint8)).resize(img.size, Image.LANCZOS)

    def cut(self, img):
        out = img.convert("RGBA"); out.putalpha(self.mask(img)); return out

def main():
    a = sys.argv[1:]; src, dst = a[0], a[1]; human = "--human" in a
    c = Cutter(human)
    if src.lower().endswith((".mp4", ".mov", ".webm", ".mkv")):
        tmp = tempfile.mkdtemp()
        fps = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                              "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip() or "30"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, f"{tmp}/f%05d.png"], check=True)
        for f in sorted(glob.glob(f"{tmp}/f*.png")):
            c.cut(Image.open(f)).save(f.replace("/f", "/a"))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", fps, "-i", f"{tmp}/a%05d.png",
                        "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", dst], check=True)
    else:
        c.cut(Image.open(src)).save(dst)
    print("saved", dst)

if __name__ == "__main__":
    main()

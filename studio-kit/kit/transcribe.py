#!/usr/bin/env python3
"""Phrase timings from a voiceover.
Usage: python3 transcribe.py voice.mp3 out_prefix [--fast] [--lang ur|en|hi|ar]
Writes out_prefix.json and out_prefix.srt with start/end of each spoken phrase."""
import sys, os, re, json, subprocess, tempfile, glob

ASR = "/home/claude/asr"
BIN = f"{ASR}/sherpa-onnx-v1.12.15-linux-x64-static/bin/sherpa-onnx-offline"

def model(fast):
    name = "small" if fast else "turbo"
    d = f"{ASR}/sherpa-onnx-whisper-{name}"
    enc = glob.glob(f"{d}/*-encoder.int8.onnx")[0]
    dec = glob.glob(f"{d}/*-decoder.int8.onnx")[0]
    tok = glob.glob(f"{d}/*-tokens.txt")[0]
    return enc, dec, tok

def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    return float(out)

def speech_chunks(path, total):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "silencedetect=noise=-38dB:d=0.18", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]
    chunks, cur = [], 0.0
    for s, e in zip(starts, ends + [total] * (len(starts) - len(ends))):
        if s - cur > 0.15:
            chunks.append((max(0, cur - 0.05), s + 0.05))
        cur = e
    if total - cur > 0.15:
        chunks.append((max(0, cur - 0.05), total))
    # merge very long chunks? split if > 28s (whisper limit 30s)
    out = []
    for s, e in chunks:
        while e - s > 28:
            out.append((s, s + 28)); s += 28
        out.append((s, e))
    return out

def srt_time(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"

def main():
    a = sys.argv[1:]
    src, prefix = a[0], a[1]
    fast = "--fast" in a
    lang = a[a.index("--lang") + 1] if "--lang" in a else "ur"
    total = duration(src)
    chunks = speech_chunks(src, total)
    tmp = tempfile.mkdtemp()
    wavs = []
    for i, (s, e) in enumerate(chunks):
        w = f"{tmp}/c{i:04d}.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{s:.3f}", "-to", f"{e:.3f}", "-i", src,
                        "-ar", "16000", "-ac", "1", w], check=True)
        wavs.append(w)
    enc, dec, tok = model(fast)
    r = subprocess.run([BIN, f"--whisper-encoder={enc}", f"--whisper-decoder={dec}", f"--tokens={tok}",
                        f"--whisper-language={lang}", "--num-threads=4"] + wavs, capture_output=True, text=True)
    log = r.stdout + r.stderr
    texts = {}
    # sherpa prints the wav path then a JSON line with "text"
    cur = None
    for line in log.splitlines():
        m = re.search(r"(c\d{4})\.wav", line)
        if m: cur = m.group(1)
        t = re.search(r'"text"\s*:\s*"((?:[^"\\]|\\.)*)"', line)
        if t and cur is not None:
            texts[cur] = json.loads('"' + t.group(1) + '"').strip(); cur = None
    phrases = []
    for i, (s, e) in enumerate(chunks):
        txt = texts.get(f"c{i:04d}", "")
        if txt:
            phrases.append({"i": len(phrases), "start": round(s, 3), "end": round(e, 3), "text": txt})
    json.dump({"duration": total, "phrases": phrases}, open(prefix + ".json", "w"), ensure_ascii=False, indent=1)
    with open(prefix + ".srt", "w") as f:
        for k, p in enumerate(phrases, 1):
            f.write(f"{k}\n{srt_time(p['start'])} --> {srt_time(p['end'])}\n{p['text']}\n\n")
    for p in phrases:
        print(f"{p['start']:7.2f}-{p['end']:7.2f}  {p['text']}")

if __name__ == "__main__":
    main()

# Poiison Studio

Poiison's video and content workspace (Health, Crypto, Binance, Lifestyle, Tech, Funny, 18+ Awareness channels and the Poiison series).

## Language
Reply in Roman Urdu. Never Hindi or Devanagari.

## Video toolkit
Installed by `studio-kit/install.sh` (the cloud environment's setup script runs it). Everything lives in `/home/claude/toolkit`; Whisper (sherpa) in `/home/claude/asr`.
If `/home/claude/toolkit/README.md` is missing, run `bash studio-kit/install.sh` (takes about 40 minutes).

| Need | Command |
|---|---|
| HTML page -> MP4 / stills | `node /home/claude/toolkit/render.js page.html 0 300 out.mp4 30` / `... stills outdir 1.5 3` |
| Phrase timings + SRT from a voiceover | `python3 /home/claude/toolkit/transcribe.py vo.mp3 out --lang ur` |
| Word-level timings | faster-whisper `large-v3-turbo` (`HF_HOME=/home/claude/toolkit/models/hf`) |
| Background removal | `python3 /home/claude/toolkit/rmbg.py in.jpg out.png [--human]` |
| Scratch voice (free) | `python3 /home/claude/toolkit/tts.py "text" out.wav` or `ai.py tts_ur "..." out.wav` |
| AI image / upscale / depth parallax / music | `python3 /home/claude/toolkit/ai.py image|upscale|parallax|music ...` |
| Lip-sync | `rhubarb vo.wav -o lips.tsv` |
| HyperFrames, Remotion, yt-dlp | on PATH |

Also installed: ffmpeg, Blender, Inkscape, GIMP, ImageMagick, Synfig, Manim, Demucs, 500+ fonts (Urdu/Arabic/English), icons, 27 SFX, 7 music beds, 6 LUTs, FX pack (`toolkit/fx`). Full notes: `/home/claude/toolkit/README.md`.

## House rules
- Never use ElevenLabs without Poiison's explicit permission (it spends his credits). Use free TTS for scratch timing.
- Every video and every scene gets its own look: template, theme, typography, transition. Don't reuse a look.
- Fixed zones (1080x1920): text about 150–720 px, visuals 720–1420, subtitles about 1490. Nothing overlaps.
- Transcribe the VO first; put cuts on pauses and reveals on the spoken word; every animation gets an SFX; one continuous music bed.
- Voice loud and clear, music about 13 dB under it with ducking, final loudnorm I=-14 TP=-1.5.
- Premium look: gold accents, glass cards, light sweeps, particles. Not flat or cartoony.
- Check stills at every reveal before the full render. With every final video also deliver a mobile copy of about 30–40 MB.
- Binance: accurate figures, "eligibility and rewards vary", risk line. No burned-in paid-partnership label unless asked.
- No GPU: AI image/upscale run on CPU (fine for stills and short clips). YouTube/Instagram downloads don't work here; ask for the file on Google Drive.

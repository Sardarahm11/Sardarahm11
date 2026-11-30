#!/usr/bin/env python3
"""Free local TTS for scratch/placeholder voiceovers (never spends ElevenLabs credits).
python3 tts.py "text" out.wav [--voice am_michael|af_heart|bf_emma|bm_george|hf_alpha|hm_omega|ryan] [--speed 1.0]
Kokoro voices (sid): af_heart=3, am_michael=16, bf_emma=21, bm_george=26, hf_alpha=? (see --list)."""
import sys, sherpa_onnx, soundfile as sf
M = "/home/claude/toolkit/models/tts"
KOKORO = ['af_alloy','af_aoede','af_bella','af_heart','af_jessica','af_kore','af_nicole','af_nova','af_river','af_sarah','af_sky',
          'am_adam','am_echo','am_eric','am_fenrir','am_liam','am_michael','am_onyx','am_puck','am_santa','bf_alice','bf_emma',
          'bf_isabella','bf_lily','bm_daniel','bm_fable','bm_george','bm_lewis','ef_dora','em_alex','em_santa','ff_siwis',
          'hf_alpha','hf_beta','hm_omega','hm_psi','if_sara','im_nicola','jf_alpha','jf_gongitsune','jf_nezumi','jf_tebukuro',
          'jm_kumo','pf_dora','pm_alex','pm_santa','zf_xiaobei','zf_xiaoni','zf_xiaoxiao','zf_xiaoyi','zm_yunjian','zm_yunxi','zm_yunxia','zm_yunyang']
def main():
    a = sys.argv[1:]
    if '--list' in a: print(' '.join(KOKORO), 'ryan'); return
    text, out = a[0], a[1]; voice = a[a.index('--voice') + 1] if '--voice' in a else 'am_michael'; speed = float(a[a.index('--speed') + 1]) if '--speed' in a else 1.0
    if voice == 'ryan':
        d = f"{M}/vits-piper-en_US-ryan-high"
        cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(
            model=f"{d}/en_US-ryan-high.onnx", tokens=f"{d}/tokens.txt", data_dir=f"{d}/espeak-ng-data"), num_threads=4))
        sid = 0
    else:
        d = f"{M}/kokoro-multi-lang-v1_0"
        cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(
            model=f"{d}/model.onnx", voices=f"{d}/voices.bin", tokens=f"{d}/tokens.txt", data_dir=f"{d}/espeak-ng-data",
            lexicon=f"{d}/lexicon-us-en.txt,{d}/lexicon-zh.txt", dict_dir=f"{d}/dict"), num_threads=4))
        sid = KOKORO.index(voice)
    tts = sherpa_onnx.OfflineTts(cfg); r = tts.generate(text, sid=sid, speed=speed)
    sf.write(out, r.samples, r.sample_rate); print('saved', out, f'{len(r.samples) / r.sample_rate:.2f}s')
if __name__ == '__main__': main()

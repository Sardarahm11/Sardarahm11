#!/usr/bin/env python3
"""Real-instrument music via General MIDI soundfont (FluidR3_GM, 128 instruments + drums).
python3 midi_music.py out.wav [--bpm 90] [--bars 8] [--style cinematic|pop|oriental]
Edit PARTS below or import write_midi() to compose your own. GM programs: 0 piano, 48 strings, 61 brass, 73 flute, 104 sitar, 105 banjo, 33 bass..."""
import sys, subprocess, tempfile
from midiutil import MIDIFile
a = sys.argv[1:]; out = a[0]
def opt(k, d, T=str): return T(a[a.index(k) + 1]) if k in a else d
bpm, bars, style = opt('--bpm', 90, int), opt('--bars', 8, int), opt('--style', 'cinematic')
SF = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
prog = {'cinematic': [(48, 0), (0, 1), (60, 2)], 'pop': [(0, 0), (33, 1), (81, 2)], 'oriental': [(104, 0), (73, 1), (48, 2)]}[style]
chords = {'cinematic': [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]], 'pop': [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]],
          'oriental': [[50, 54, 57], [51, 55, 58], [50, 54, 57], [48, 51, 55]]}[style]
m = MIDIFile(4); m.addTempo(0, 0, bpm)
for tr, (p, ch) in enumerate(prog): m.addProgramChange(tr, ch, 0, p)
for b in range(bars):
    c = chords[b % 4]; t0 = b * 4
    for n in c: m.addNote(0, prog[0][1], n, t0, 4, 70)                         # pad / strings
    for k in range(8): m.addNote(1, prog[1][1], c[k % 3] + 12, t0 + k * .5, .5, 80 if k % 2 == 0 else 62)  # arp / melody
    m.addNote(2, prog[2][1], c[0] - 12, t0, 2, 75); m.addNote(2, prog[2][1], c[0] - 12, t0 + 2, 2, 70)
    if b >= 2:
        for k in range(4): m.addNote(3, 9, 36, t0 + k, .5, 95 if k % 2 == 0 else 70)   # kick
        for k in (1, 3): m.addNote(3, 9, 38, t0 + k, .5, 85)                         # snare
        for k in range(8): m.addNote(3, 9, 42, t0 + k * .5, .25, 55)                 # hat
mid = tempfile.mktemp(suffix='.mid'); m.writeFile(open(mid, 'wb'))
subprocess.run(['fluidsynth', '-ni', '-g', '0.8', '-r', '48000', '-F', out, SF, mid], check=True, capture_output=True)
print('saved', out)

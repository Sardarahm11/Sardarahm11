#!/bin/bash
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq >/dev/null 2>&1
apt-get install -y -qq --no-install-recommends blender synfig inkscape gimp imagemagick melt frei0r-plugins fluidsynth fluid-soundfont-gm \
  rubberband-cli sox potrace python3-numpy libgomp1 >/dev/null 2>&1 && echo "APT OK" || echo "APT FAIL"
for b in blender synfig inkscape gimp convert melt fluidsynth rubberband sox potrace; do printf "%s: " $b; which $b >/dev/null && echo ok || echo MISSING; done
echo "APT3 DONE"

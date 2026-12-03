#!/bin/sh
# Build Round Pegs from the UFO source.  Needs: pip install -r requirements.txt  (fontmake, brotli)
# Output goes to build-out/.  To release, copy build-out/*.ttf, *.otf and the webfonts into fonts/.
set -e
cd "$(dirname "$0")/.."
mkdir -p build-out
fontmake -u sources/RoundPegs-Regular.ufo -o ttf --conversion-error 0.5 --output-dir build-out
fontmake -u sources/RoundPegs-Regular.ufo -o otf --output-dir build-out
python3 -I sources/tools/postprocess.py build-out/RoundPegs-Regular.ttf   # gasp + smart-dropout prep
python3 -I -c "
from fontTools.ttLib import TTFont
for flavor in ('woff2', 'woff'):
    f = TTFont('build-out/RoundPegs-Regular.ttf'); f.flavor = flavor
    f.save('build-out/RoundPegs-Regular.' + flavor)
"
echo "built build-out/RoundPegs-Regular.ttf, .otf, .woff and .woff2"

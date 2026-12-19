#!/bin/sh
# Renders svg/*.svg to images/*.png with headless Chrome.
CHROME="/c/Program Files/Google/Chrome/Application/chrome.exe"
mkdir -p images
for f in svg/*.svg; do
  n=$(basename "$f" .svg)
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --window-size=1200,1600 \
    --screenshot="$(cygpath -w "$PWD/images/$n.png")" "file:///$(cygpath -m "$PWD/$f")" >/dev/null 2>&1
done
ls images | wc -l

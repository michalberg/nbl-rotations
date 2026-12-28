#!/bin/bash
# karty jako PNG 1200×630: navrh/sdileni.sh
cd "$(dirname "$0")"; C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
for j in $(../.venv/bin/python sdileni.py); do rm -f sdileni/$j.png; P=$(mktemp -d)
"$C" --headless=new --user-data-dir="$P" --allow-file-access-from-files --hide-scrollbars --window-size=1200,630 --virtual-time-budget=3000 --screenshot="$PWD/sdileni/$j.png" "file://$PWD/sdileni/$j.html" >/dev/null 2>&1 &
p=$!; for i in $(seq 30); do [ -s sdileni/$j.png ] && break; sleep .4; done; sleep .4; kill $p 2>/dev/null; wait $p 2>/dev/null; rm -rf "$P"; done; ls -la sdileni/*.png

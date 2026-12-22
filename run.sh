#!/bin/sh
# Serves the repo and opens the jsnes player on nes3d.nes.
cd "$(dirname "$0")"
open http://localhost:8000/web/
python3 -m http.server 8000

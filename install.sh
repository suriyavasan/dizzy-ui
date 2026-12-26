#!/bin/sh
# Downloads the model into Ollama (6.6 GB). Afterwards: python3 -m dizzy design "your brief"
set -e
command -v ollama >/dev/null || { echo "Install Ollama first: https://ollama.com/download"; exit 1; }
ollama pull suriyanarayananrs/dizzy-ui:alpha
echo 'Ready. Try: python3 -m dizzy design "iOS app Fern, a plant care app. Design the home screen."'

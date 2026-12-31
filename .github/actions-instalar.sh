#!/usr/bin/env bash
# Instala lo necesario en la máquina de GitHub
set -euo pipefail
sudo rm -rf /usr/share/dotnet /usr/local/lib/android /opt/ghc /opt/hostedtoolcache/CodeQL || true
sudo apt-get update -qq
sudo apt-get install -y -qq ffmpeg sox libsndfile1 libegl1 libgl1 libfontconfig1 python3-venv zstd
python3 -m venv ~/venv
~/venv/bin/pip install -q torch torchaudio --index-url https://download.pytorch.org/whl/cpu
~/venv/bin/pip install -q -r requirements.txt
df -h / | tail -1

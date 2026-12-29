#!/bin/bash
# Nepali AI Studio one-click training-stack installer.
# Developed by ::Balram.Com.Np:: - An OS for all Nepali.
# Downloads: Debian build tools + PyTorch (CPU default) + HF training libs.
# Size warning: ~2-4 GB download (CPU) / more with CUDA. Asks first.
set -eu
STUDIO=/usr/share/novaos/nepali-ai-studio
VENV="$HOME/.local/share/nova-nepali-ai/venv"
CUDA=0; [ "${1:-}" = "--cuda" ] && CUDA=1
echo "नेपाली AI Studio setup / सेटअप"
echo "This downloads the training stack (PyTorch, transformers, peft, trl,"
echo "datasets, accelerate) into $VENV"
if [ "$CUDA" = 1 ]; then echo "CUDA mode: larger download, needs NVIDIA GPU + driver."
else echo "CPU mode (default): works on any laptop, training is slower."; fi
printf "Continue? [y/N] "; read -r ans
case "$ans" in y|Y|yes|YES) ;; *) echo "Cancelled."; exit 0 ;; esac
# System build tools from official Debian repositories only
if ! command -v python3 >/dev/null || ! python3 -m venv --help >/dev/null 2>&1 \
   || ! command -v cmake >/dev/null || ! command -v g++ >/dev/null; then
  echo "Installing Debian packages: python3-venv python3-pip cmake build-essential git curl"
  sudo apt-get update
  sudo apt-get install -y python3-venv python3-pip cmake build-essential git curl
fi
mkdir -p "$(dirname "$VENV")"
[ -x "$VENV/bin/python" ] || python3 -m venv "$VENV"
"$VENV/bin/pip" install --upgrade pip
if [ "$CUDA" = 1 ]; then
  "$VENV/bin/pip" install -r "$STUDIO/requirements.txt"
else
  "$VENV/bin/pip" install --extra-index-url https://download.pytorch.org/whl/cpu \
    -r "$STUDIO/requirements.txt"
fi
echo "Setup done. Next: nova-nepali-ai-studio doctor"
echo "Then: nova-nepali-ai-studio new my-tutor tutor"

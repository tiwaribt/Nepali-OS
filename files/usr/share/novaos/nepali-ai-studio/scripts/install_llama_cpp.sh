#!/bin/bash
# Build official llama.cpp GGUF tools (convert + quantize + llama-cli).
# Developed by ::Balram.Com.Np:: - An OS for all Nepali.
# Source: https://github.com/ggml-org/llama.cpp (MIT). Asks first.
set -eu
DIR="$HOME/.local/share/nova-nepali-ai/llama.cpp"
CUDA=0; [ "${1:-}" = "--cuda" ] && CUDA=1
echo "llama.cpp GGUF tools installer"
echo "Clones official ggml-org/llama.cpp and builds convert/quantize/llama-cli."
echo "Needs: git, cmake, C++ compiler (setup installs them). ~1 GB with build."
printf "Continue? [y/N] "; read -r ans
case "$ans" in y|Y|yes|YES) ;; *) echo "Cancelled."; exit 0 ;; esac
command -v git >/dev/null && command -v cmake >/dev/null && command -v g++ >/dev/null || {
  echo "Missing build tools. Run first: nova-nepali-ai-studio setup"; exit 1; }
mkdir -p "$(dirname "$DIR")"
if [ -d "$DIR/.git" ]; then git -C "$DIR" pull --ff-only || true
else git clone --depth 1 https://github.com/ggml-org/llama.cpp "$DIR"; fi
echo "llama.cpp commit: $(git -C "$DIR" rev-parse HEAD)"
CMAKE_ARGS="-DCMAKE_BUILD_TYPE=Release"
[ "$CUDA" = 1 ] && CMAKE_ARGS="$CMAKE_ARGS -DGGML_CUDA=ON"
cmake -S "$DIR" -B "$DIR/build" $CMAKE_ARGS
cmake --build "$DIR/build" -j"$(nproc)" --target llama-quantize llama-cli
# Python deps for convert_hf_to_gguf.py inside the Studio venv if present
VENV="$HOME/.local/share/nova-nepali-ai/venv"
if [ -x "$VENV/bin/pip" ] && [ -f "$DIR/requirements.txt" ]; then
  "$VENV/bin/pip" install -r "$DIR/requirements.txt" || true
fi
echo "Done: $DIR/build/bin/llama-quantize, llama-cli, convert_hf_to_gguf.py"
echo "One-click GGUF: nova-nepali-ai-studio gguf <project> Q4_K_M"

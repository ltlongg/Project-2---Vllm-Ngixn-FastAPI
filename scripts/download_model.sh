#!/bin/bash
# ─── Download Model Script ───────────────────────────────────
# Chạy 1 lần để pre-download model về cache (nếu dùng local GPU).
# Trên Colab thì KHÔNG cần chạy script này — vLLM sẽ tự download.
#
# Cách dùng:
#   chmod +x scripts/download_model.sh
#   ./scripts/download_model.sh

set -e

MODEL_NAME="Qwen/Qwen2.5-1.5B-Instruct-AWQ"

echo "=========================================="
echo "Downloading model: ${MODEL_NAME}"
echo "=========================================="

# Cần cài huggingface-cli trước:
#   pip install huggingface_hub[cli]

if ! command -v huggingface-cli &> /dev/null; then
    echo "Installing huggingface_hub CLI..."
    pip install huggingface_hub[cli]
fi

huggingface-cli download "${MODEL_NAME}" --local-dir ./models/$(basename ${MODEL_NAME})

echo "=========================================="
echo "✅ Download complete!"
echo "Model saved to: ./models/$(basename ${MODEL_NAME})"
echo "=========================================="

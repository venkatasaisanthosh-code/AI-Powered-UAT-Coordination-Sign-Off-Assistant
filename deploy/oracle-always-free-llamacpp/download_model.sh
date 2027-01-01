#!/usr/bin/env bash
# ==============================================================================
# Model Download Script for Oracle Cloud Always Free ARM64
# Model: Qwen2.5-3B-Instruct (Q4_K_M GGUF, ~2.2 GB) / Qwen3-4B-Instruct GGUF
# ==============================================================================
set -euo pipefail

MODEL_DIR="${1:-./models}"
mkdir -p "${MODEL_DIR}"

# Default model: Qwen2.5-3B-Instruct-Q4_K_M (optimal balance for 4 OCPUs ARM64)
# High accuracy for business logic extraction and strict JSON schema adherence
MODEL_URL="https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF/resolve/main/qwen2.5-3b-instruct-q4_k_m.gguf"
DEST_FILE="${MODEL_DIR}/model.gguf"

if [ -f "${DEST_FILE}" ] && [ -s "${DEST_FILE}" ]; then
    echo "[INFO] Model file already exists at ${DEST_FILE} ($(du -h "${DEST_FILE}" | cut -f1))"
    exit 0
fi

echo "[INFO] Downloading quantized model from Hugging Face..."
echo "[INFO] Target: ${DEST_FILE}"

curl -L --retry 5 --retry-delay 3 --progress-bar -o "${DEST_FILE}.tmp" "${MODEL_URL}"
mv "${DEST_FILE}.tmp" "${DEST_FILE}"

echo "[SUCCESS] Model downloaded successfully to ${DEST_FILE}"
ls -lh "${DEST_FILE}"

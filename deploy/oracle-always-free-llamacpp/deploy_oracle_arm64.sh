#!/usr/bin/env bash
# ==============================================================================
# AcceptIQ - One-Click Oracle Cloud Always Free ARM64 Deployment Script
# Target: Oracle Linux 8/9 or Ubuntu 22.04/24.04 on Ampere A1 (2 OCPU, 12GB RAM)
# Cost: $0.00 / month (Oracle Cloud Always Free Tier)
# ==============================================================================
set -euo pipefail

echo "======================================================================"
echo " AcceptIQ Secondary AI Provider - Oracle Cloud Always Free ARM64 setup"
echo "======================================================================"

# Verify architecture is aarch64
ARCH=$(uname -m)
if [ "${ARCH}" != "aarch64" ]; then
    echo "[WARNING] Detected architecture is ${ARCH}, not aarch64 (ARM64)."
    echo "[WARNING] Oracle Cloud Always Free Ampere A1 runs on aarch64."
fi

# Generate API key if not provided
if [ -z "${LLAMACPP_API_KEY:-}" ]; then
    GENERATED_KEY=$(openssl rand -hex 24)
    echo "[INFO] Generated new secure API key: ${GENERATED_KEY}"
    export LLAMACPP_API_KEY="${GENERATED_KEY}"
    echo "LLAMACPP_API_KEY=${GENERATED_KEY}" > .env
else
    echo "LLAMACPP_API_KEY=${LLAMACPP_API_KEY}" > .env
fi

# Ensure Docker is installed
if ! command -v docker &> /dev/null; then
    echo "[INFO] Installing Docker..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sh get-docker.sh
    rm -f get-docker.sh
    sudo usermod -aG docker "$USER" || true
fi

# Download quantized model (~2.2 GB)
chmod +x download_model.sh
./download_model.sh ./models

# Build and start services via Docker Compose
echo "[INFO] Building and starting llama.cpp server and secure proxy..."
docker compose build --pull
docker compose up -d

# Wait for healthy service
echo "[INFO] Waiting for service health check..."
for i in {1..30}; do
    if curl -s http://localhost:8080/health | grep -q "ok"; then
        echo "[SUCCESS] llama.cpp server is healthy and operational!"
        break
    fi
    echo "Waiting for model load... ($i/30)"
    sleep 3
done

PUBLIC_IP=$(curl -s https://ifconfig.me || echo "<YOUR_VM_PUBLIC_IP>")

echo ""
echo "======================================================================"
echo " DEPLOYMENT COMPLETE!"
echo "======================================================================"
echo "Health Endpoint: http://${PUBLIC_IP}:8080/health"
echo "Inference URL:   http://${PUBLIC_IP}:8080/v1/chat/completions"
echo "API Key:         ${LLAMACPP_API_KEY}"
echo ""
echo "To connect AcceptIQ to this private instance, add to your backend .env:"
echo "LLAMACPP_BASE_URL=http://${PUBLIC_IP}:8080/v1"
echo "LLAMACPP_API_KEY=${LLAMACPP_API_KEY}"
echo "LLAMACPP_MODEL=qwen3-4b"
echo "======================================================================"

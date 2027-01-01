# Oracle Cloud Always Free ARM64 Deployment Kit (Secondary AI Provider)

This directory provides the complete deployment kit for running a self-hosted, OpenAI-compatible `llama.cpp` inference server on Oracle Cloud Always Free ARM64 infrastructure at **$0.00/month forever**.

---

## 1. Architecture & Free Tier Specs

| Component | Oracle Cloud Always Free Tier Specification |
| :--- | :--- |
| **Compute Shape** | `VM.Standard.A1.Flex` (Ampere Altra ARM64) |
| **vCPUs / Memory** | **2 OCPU (2 cores), 12 GB RAM** (Oracle Cloud Always Free allocation) |
| **Storage** | 50 GB - 200 GB NVMe Boot Volume (Free) |
| **Model** | `Qwen2.5-3B-Instruct` / `Qwen3-4B-Instruct` (Q4_K_M GGUF, ~2.2 GB) |
| **Inference Engine** | `llama-server` compiled with ARM NEON SIMD acceleration |
| **Throughput** | ~25 - 35 tokens/second (easily handles long BRDs in seconds) |
| **Monthly Cost** | **$0.00 / month** (Guaranteed zero charges) |

---

## 2. Quick Setup Instructions

### Step 1: Create Oracle Cloud Always Free Instance
1. Log into your free Oracle Cloud console ([cloud.oracle.com](https://cloud.oracle.com)).
2. Navigate to **Compute > Instances > Create Instance**.
3. Under **Placement and Shape**:
   - Change shape to **Ampere (Arm-based Processor)**: `VM.Standard.A1.Flex`.
   - Allocate **2 OCPU** and **12 GB Memory** (Sliders within the green "Always Free Eligible" zone).
4. Image: **Ubuntu 24.04 Minimal (aarch64)** or **Oracle Linux 9 (aarch64)**.
5. Paste or download your SSH Key pair.
6. Click **Create**.

### Step 2: Open Ingress Port in OCI VCN
1. On the Instance page, click your **Virtual Cloud Network (VCN)** subnet.
2. Under **Security Lists**, select the Default Security List.
3. Click **Add Ingress Rules**:
   - Source CIDR: `<YOUR_ACCEPTIQ_BACKEND_IP>/32` (or `0.0.0.0/0` if secured with API key).
   - Destination Port Range: `8080`.
   - Protocol: `TCP`.

### Step 3: Run Deployment Script on Instance
SSH into the Oracle Cloud instance:
```bash
ssh -i your-ssh-key.key ubuntu@<YOUR_INSTANCE_PUBLIC_IP>
```

Clone or copy the `deploy/oracle-always-free-llamacpp/` directory to the server:
```bash
mkdir -p ~/acceptiq-ai && cd ~/acceptiq-ai
# Copy Dockerfile.arm64, docker-compose.yml, nginx.conf, download_model.sh, deploy_oracle_arm64.sh
chmod +x deploy_oracle_arm64.sh download_model.sh
./deploy_oracle_arm64.sh
```

The script will automatically:
- Install Docker and Docker Compose.
- Download the quantized Qwen GGUF model (~2.2 GB).
- Build the ARM64 NEON-optimized `llama-server`.
- Generate a secure API token.
- Start the services with resource limits and health checks.

---

## 3. Connecting AcceptIQ Backend

In your AcceptIQ backend configuration (`.env.production` or environment variables):

```ini
LLAMACPP_BASE_URL=http://<YOUR_ORACLE_VM_IP>:8080/v1
LLAMACPP_API_KEY=<GENERATED_API_KEY>
LLAMACPP_MODEL=qwen3-4b
```

Restart the AcceptIQ backend to begin routing or selecting `llama.cpp` directly in Requirement Studio.

---

## 4. Verification & Health Monitoring

Verify the instance from your local machine:
```bash
# Check health
curl http://<YOUR_ORACLE_VM_IP>:8080/health

# Test chat completions
curl -X POST http://<YOUR_ORACLE_VM_IP>:8080/v1/chat/completions \
  -H "Authorization: Bearer <GENERATED_API_KEY>" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen3-4b",
    "messages": [{"role": "user", "content": "Extract acceptance criteria for student login"}],
    "max_tokens": 256
  }'
```

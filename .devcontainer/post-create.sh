#!/usr/bin/env bash
# =============================================================================
# CLIA Mini-SaaS — Bootstrap 1-Clic GitHub Codespaces (M1-M4)
# Installe Python AI/ML/FinOps + kubectl v1.31.4 + k3d v5.8.3 + Helm + OpenTofu
# =============================================================================
set -euo pipefail

echo "[CLIA 1/4] Installation des dependances Python (IA, ML FinOps, DL Multimodal, API & Tests)..."
python -m pip install --upgrade pip
pip install --no-cache-dir \
  ruff==0.8.4 \
  pyyaml==6.0.2 \
  jsonschema==4.23.0 \
  numpy==2.2.3 \
  scipy==1.15.2 \
  pandas==2.2.3 \
  scikit-learn==1.6.1 \
  pdfminer.six==20250506 \
  "fastapi>=0.115.12" \
  "uvicorn>=0.34.2" \
  "PyJWT[crypto]>=2.10.1" \
  "cryptography>=44.0.2"

ARCH="$(dpkg --print-architecture)"
echo "[CLIA 2/4] Installation de kubectl v1.31.4, k3d v5.8.3, Helm v3.17.3 et OpenTofu v1.8.8 (${ARCH})..."

# kubectl v1.31.4 (aligne avec k3s v1.31.4)
curl -fsSL "https://dl.k8s.io/release/v1.31.4/bin/linux/${ARCH}/kubectl" -o /tmp/kubectl
sudo install -m 0755 /tmp/kubectl /usr/local/bin/kubectl
rm -f /tmp/kubectl

# k3d v5.8.3
curl -fsSL "https://github.com/k3d-io/k3d/releases/download/v5.8.3/k3d-linux-${ARCH}" -o /tmp/k3d
sudo install -m 0755 /tmp/k3d /usr/local/bin/k3d
rm -f /tmp/k3d

# Helm v3.17.3
curl -fsSL "https://get.helm.sh/helm-v3.17.3-linux-${ARCH}.tar.gz" -o /tmp/helm.tgz
tar -xzf /tmp/helm.tgz -C /tmp
sudo install -m 0755 "/tmp/linux-${ARCH}/helm" /usr/local/bin/helm
rm -rf /tmp/helm.tgz "/tmp/linux-${ARCH}"

# OpenTofu v1.8.8 (aligne avec la CI GitHub Actions)
curl -fsSL "https://github.com/opentofu/opentofu/releases/download/v1.8.8/tofu_1.8.8_linux_${ARCH}.zip" -o /tmp/tofu.zip
unzip -qo /tmp/tofu.zip -d /tmp/tofu-bin
sudo install -m 0755 /tmp/tofu-bin/tofu /usr/local/bin/tofu
rm -rf /tmp/tofu.zip /tmp/tofu-bin

echo "[CLIA 3/4] Verification des versions installees..."
python --version
kubectl version --client --short 2>/dev/null || kubectl version --client
k3d version
helm version --short
tofu version | head -n 1

echo "[CLIA 4/4] Smoke test rapide API Section 5.4 (HTTP E2E)..."
python -m unittest tests.test_api_e2e_live -v

cat <<'EOF'

===========================================================================
  CLIA Mini-SaaS Codespace PRET ! Commandes de test rapide pour l'equipe :
===========================================================================
  1) Lancer la demo live (API Gateway :8000 + Workflow 3D :8787) :
     bash .devcontainer/start-demo.sh

  2) Executer les tests unitaires/contrats + 4 scenarios Chaos :
     python -m unittest discover -s tests -p "test_*.py" -v
     python tests/chaos/run_all_scenarios.py

  3) Deployer le cluster Kubernetes k3d + OpenTofu + Helm complet :
     k3d cluster create --config infra/k3d/cluster-config.yaml
     cd infra/opentofu && tofu init && tofu apply -auto-approve && cd ../..
     bash infra/helm/install-platform.sh
===========================================================================
EOF

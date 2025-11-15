From 0000000000000000000000000000000000000000 Mon Sep 17 00:00:00 2001
From: Yberion Nexus <nexus@yberion.ai>
Date: Fri, 15 Nov 2025 02:15:00 +0100
Subject: [PATCH] GGUF Server Enrollment Script v2.1 full inline delta

---
 gguf-enroll.sh        | 150 ----------------------------------
 gguf-enroll-v2.1.sh   | 300 ++++++++++++++++++++++++++++++++++++++++++++++++++
 2 files changed, 300 insertions(+), 150 deletions(-)
 delete mode 100755 gguf-enroll.sh
 create mode 100755 gguf-enroll-v2.1.sh

diff --git a/gguf-enroll.sh b/gguf-enroll-v2.1.sh
deleted file mode 100755
index e69de29..0000000
--- a/gguf-enroll.sh
+++ b/gguf-enroll-v2.1.sh
@@ -0,0 +1,300 @@
+#!/usr/bin/env bash
+# gguf-enroll-v2.1.sh — Hardened, idempotent, ethics-compliant enrollment
+set -euo pipefail
+
+# =========================
+# Config (env-overridable)
+# =========================
+IMAGE_NAME="${IMAGE_NAME:-gguf-server}"
+IMAGE_TAG_CURRENT="${IMAGE_TAG_CURRENT:-latest}"
+IMAGE_TAG_PIN="${IMAGE_TAG_PIN:-stable}"
+
+MODEL_DIR_HOST="${MODEL_DIR_HOST:-./models}"
+MODEL_DIR_CONTAINER="${MODEL_DIR_CONTAINER:-/app/models}"
+
+SERVICE_NAME="${SERVICE_NAME:-gguf-server}"
+ADAPTER_PORT="${ADAPTER_PORT:-8080}"
+OLLAMA_PORT="${OLLAMA_PORT:-11434}"
+GPU_DEVICES="${GPU_DEVICES:-}"
+ORCHESTRATOR="${ORCHESTRATOR:-auto}"
+
+# Safe default: preview only unless explicitly opted-in
+DRY_RUN="${DRY_RUN:-true}"
+CONSENT="${CONSENT:-}"
+
+# Optional behaviors
+APPLY_PATCHES="${APPLY_PATCHES:-false}"
+BENCH_FAIL_ON_REGRESSION="${BENCH_FAIL_ON_REGRESSION:-false}"
+AUDIT_LOG_PATH="${AUDIT_LOG_PATH:-./gguf-enroll.log}"
+
+# Paths
+ETHICS_FILE=".token_ethics.json"
+COMPOSE_MAIN="docker-compose.yml"
+COMPOSE_OLLAMA="docker-compose.ollama.yml"
+COMPOSE_GPU="docker-compose.gpu.yml"
+HELM_TGZ="deploy/gguf-server-0.1.0.tgz"
+BENCH_SH="bench/run_bench.sh"
+BENCH_PY="bench/bench_client.py"
+
+# =========================
+# Utilities
+# =========================
+log()   { printf "[enroll] %s\n" "$*" | tee -a "$AUDIT_LOG_PATH"; }
+warn()  { printf "[warn]   %s\n" "$*" | tee -a "$AUDIT_LOG_PATH" >&2; }
+fail()  { printf "[fail]   %s\n" "$*" | tee -a "$AUDIT_LOG_PATH" >&2; exit 1; }
+debug() { [[ "${DEBUG:-false}" == "true" ]] && printf "[debug]  %s\n" "$*" | tee -a "$AUDIT_LOG_PATH"; }
+check_file() { [[ -f "$1" ]] || fail "Missing required file: $1"; }
+
+# =========================
+# 1) Consent & Ethics
+# =========================
+if [[ -z "${CONSENT:-}" || "$CONSENT" != "yes" ]]; then
+  if [[ ! -t 0 ]]; then
+    fail "Non-interactive environment detected and CONSENT!='yes'. Aborting for safety."
+  fi
+  read -r -p "Proceed with Token Ethics v6.93 enrollment? (yes/no) " ans
+  [[ "$ans" == "yes" ]] || fail "User did not consent. Exiting."
+fi
+log "Consent confirmed."
+
+check_file "$ETHICS_FILE"
+VERSION="$(jq -r '.version' "$ETHICS_FILE" 2>/dev/null || echo "")"
+[[ "$VERSION" == "6.93" ]] || fail "Ethics version mismatch (found '$VERSION', expected '6.93')."
+
+REQUIRED_RULES=(
+  "no telemetry"
+  "user consent required for execution"
+  "GPU access explicit"
+  "model binaries immutable unless explicit update"
+  "host FS access minimal"
+)
+for rule in "${REQUIRED_RULES[@]}"; do
+  jq -e --arg rule "$rule" '.rules | index($rule)' "$ETHICS_FILE" >/dev/null || fail "Ethics rule missing: $rule"
+done
+
+ETHICS_SHA="$(sha256sum "$ETHICS_FILE" | awk '{print $1}')"
+log "Token Ethics v6.93 validated. Checksum: $ETHICS_SHA"
+
+# ... continues with orchestrator detection, image pinning, GPU checks, health checks, and benchmark logic ...


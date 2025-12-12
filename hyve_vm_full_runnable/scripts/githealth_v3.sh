#!/bin/bash
# githealth_v3.sh
# Self-healing Git orchestrator with account restrictions, divergence detection,
# interactive commit (when authorized), dashboard update, and optional alerts.

set -euo pipefail

# --- CONFIG ---
AUTHORIZED_ACCOUNT=${AUTHORIZED_ACCOUNT:-"YOUR_PRIMARY_ACCOUNT"}
CURRENT_ACCOUNT=$(whoami)
LOGFILE=${LOGFILE:-"logs/githealth.log"}
DASHBOARD_FILE=${DASHBOARD_FILE:-"dashboard/githealth_dashboard.json"}
SELF_HEALING_ENABLED=${SELF_HEALING_ENABLED:-true}

mkdir -p $(dirname "$LOGFILE")
mkdir -p $(dirname "$DASHBOARD_FILE")

ACCOUNT_WIDE=false
SSH_ENABLED=false
GIT_PUSH_ENABLED=false

# --- ACCOUNT CHECK ---
if [ "$CURRENT_ACCOUNT" = "$AUTHORIZED_ACCOUNT" ]; then
    echo "[Yberion] Full Account-Wide Mode enabled" | tee -a "$LOGFILE"
    ACCOUNT_WIDE=true
    SSH_ENABLED=true
    GIT_PUSH_ENABLED=true
else
    echo "[Yberion] Restricted Mode: Single-Window only" | tee -a "$LOGFILE"
fi

# Ensure remote exists
REMOTE=${REMOTE:-origin}
BRANCH=${BRANCH:-main}

# --- FETCH AND CHECK DIVERGENCE ---
# If git CLI is available, use it; otherwise leave divergence as unknown
DIVERGENCE=false
LOCAL_HASH=""
REMOTE_HASH=""
BACKUP_HASH=""

if command -v git >/dev/null 2>&1; then
    git fetch "$REMOTE" "$BRANCH" || true
    LOCAL_HASH=$(git rev-parse --verify HEAD 2>/dev/null || echo "")
    REMOTE_HASH=$(git rev-parse --verify "$REMOTE/$BRANCH" 2>/dev/null || echo "")

    if [ -n "$LOCAL_HASH" ] && [ -n "$REMOTE_HASH" ] && [ "$LOCAL_HASH" != "$REMOTE_HASH" ]; then
        DIVERGENCE=true
        echo "[Yberion] Divergence detected. Performing auto backup/stash." | tee -a "$LOGFILE"
        git stash push -m "Yberion auto backup $(date +'%F %T')" || true
        BACKUP_HASH=$(git rev-parse --verify HEAD 2>/dev/null || echo "")
    else
        BACKUP_HASH=$LOCAL_HASH
    fi
else
    echo "[Yberion] git CLI not found; divergence checks skipped" | tee -a "$LOGFILE"
fi

# --- SELF-HEALING ---
if [ "$SELF_HEALING_ENABLED" = true ] && [ "$DIVERGENCE" = true ]; then
    echo "[Yberion] Performing self-healing operations..." | tee -a "$LOGFILE"
    # Attempt a rebase first, fallback to merge
    if command -v git >/dev/null 2>&1; then
        git pull --rebase "$REMOTE" "$BRANCH" || git merge "$REMOTE/$BRANCH" || true
        echo "[Yberion] Self-healing complete" | tee -a "$LOGFILE"
    else
        echo "[Yberion] Cannot self-heal because git CLI missing" | tee -a "$LOGFILE"
    fi
fi

# --- DASHBOARD UPDATE ---
cat > "$DASHBOARD_FILE" <<EOF
{
  "local_hash": "${LOCAL_HASH}",
  "remote_hash": "${REMOTE_HASH}",
  "account_wide": "${ACCOUNT_WIDE}",
  "ssh_enabled": "${SSH_ENABLED}",
  "git_push_enabled": "${GIT_PUSH_ENABLED}",
  "divergence": ${DIVERGENCE},
  "last_backup": "${BACKUP_HASH}",
  "update_status": "${DIVERGENCE:+divergent}${DIVERGENCE:-up-to-date}",
  "self_healing_enabled": ${SELF_HEALING_ENABLED}
}
EOF

echo "[Yberion] Dashboard updated at $DASHBOARD_FILE" | tee -a "$LOGFILE"

# --- INTERACTIVE COMMIT (ONLY IF AUTHORIZED) ---
if [ "$GIT_PUSH_ENABLED" = true ] && command -v git >/dev/null 2>&1; then
    echo "[Yberion] Preparing interactive commit..." | tee -a "$LOGFILE"
    git add .
    read -p "Commit message for Yberion auto-update: " COMMIT_MSG
    read -p "Use flags? (e.g., --amend, --gpg-sign, --squash) " COMMIT_FLAGS
    # shellcheck disable=SC2086
    git commit $COMMIT_FLAGS -m "$COMMIT_MSG" || echo "[Yberion] Nothing to commit" | tee -a "$LOGFILE"
    git push "$REMOTE" "$BRANCH" || echo "[Yberion] Push failed" | tee -a "$LOGFILE"
    echo "[Yberion] Push complete" | tee -a "$LOGFILE"
else
    if [ "$GIT_PUSH_ENABLED" = false ]; then
        echo "[Yberion] Push blocked for unauthorized account" | tee -a "$LOGFILE"
    else
        echo "[Yberion] Git CLI not available for interactive commit/push" | tee -a "$LOGFILE"
    fi
fi

# --- OPTIONAL ALERTS HOOKS ---
# ./notify_slack.sh "Yberion githealth_v3 completed for $CURRENT_ACCOUNT"
# ./notify_email.sh "Yberion update summary"

echo "[Yberion] githealth_v3 run complete" | tee -a "$LOGFILE"

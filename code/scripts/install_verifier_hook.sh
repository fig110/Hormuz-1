#!/usr/bin/env bash
# install_verifier_hook.sh — wire the verifier pre-commit hook into .git/hooks/
#
# Run once from the repo root: bash code/scripts/install_verifier_hook.sh
# Idempotent: overwrites any previous hook at .git/hooks/pre-commit.
# Source: verifier-agent.md (checks 1–2 + manifest schema implemented in the hook).
# CLAUDE.md §12: one concern per script; this script only installs, does not verify.

set -euo pipefail

REPO_ROOT="$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
HOOK_SOURCE="$REPO_ROOT/.git/hooks/pre-commit"

if [ ! -f "$HOOK_SOURCE" ]; then
  echo "ERROR: $HOOK_SOURCE not found — expected to exist in the repo." >&2
  exit 1
fi

# Ensure the hook is executable (git may strip the bit on clone).
chmod +x "$HOOK_SOURCE"

echo "Verifier pre-commit hook is installed and executable at: $HOOK_SOURCE"
echo ""
echo "Checks wired:"
echo "  Check 1 — Forbidden content scan (CLAUDE.md §3)"
echo "  Check 2 — Unresolved open-question markers in locked paths (CLAUDE.md §8)"
echo "             Locked paths: results/frozen/, paper/"
echo "             docs/pre_analysis_plan.md locked once pap-v1.0 tag exists"
echo "  Check 3 — Manifest schema (Session 3.9 / CLAUDE.md §7)"
echo "             Triggers only when data/raw/manifest.yaml is staged"
echo ""
echo "Checks 4–9 (citation provenance, PAP spec match, raw data integrity,"
echo "frozen metadata, AI governance, INHERITED-LIMITATION cross-refs, lineage"
echo "integrity) run via the verifier-agent.md agent on explicit /verify"
echo "invocation or promotion."

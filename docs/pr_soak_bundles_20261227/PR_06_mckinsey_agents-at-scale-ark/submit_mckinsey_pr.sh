#!/usr/bin/env bash
set -euo pipefail
BUNDLE_DIR="$(cd "$(dirname "$0")" && pwd)"
WORK_DIR="$(mktemp -d)"
trap 'rm -rf "$WORK_DIR"' EXIT
gh repo fork mckinsey/agents-at-scale-ark --clone -- "$WORK_DIR/ark"
cd "$WORK_DIR/ark"
git checkout -b docs/compact-ark-build-manager-prompt
git apply --check "$BUNDLE_DIR/proposed.patch"
git apply "$BUNDLE_DIR/proposed.patch"
git add .claude/agents/ark-build-manager.md .claude/agents/references/ark-build-manager-playbook.md
git commit -s -m "docs(agents): compact ark-build-manager prompt and extract reference playbook"
git push -u origin docs/compact-ark-build-manager-prompt
gh pr create \
  --repo mckinsey/agents-at-scale-ark \
  --base main \
  --title "docs(agents): compact ark-build-manager prompt and extract reference playbook" \
  --body-file "$BUNDLE_DIR/PR_BODY_MCKINSEY.md"

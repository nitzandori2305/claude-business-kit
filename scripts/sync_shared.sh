#!/usr/bin/env bash
# Copy shared/*.md into every skill's references/_shared/ (skills are uploaded one by one
# on claude.ai and cannot read each other's folders). Edit shared/ only.
set -euo pipefail
cd "$(dirname "$0")/.."
for skill in plugins/business-kit/skills/*/; do
  dest="${skill}references/_shared"
  rm -rf "$dest"
  mkdir -p "$dest"
  cp shared/*.md "$dest/"
done
echo "synced shared/ into $(ls -d plugins/business-kit/skills/*/ | wc -l | tr -d ' ') skills"

#!/usr/bin/env bash
# Build dist/: one zip per skill (claude.ai "Upload a skill": folder named after the
# skill with SKILL.md inside) and one plugin zip (claude.ai / Cowork "Upload plugin").
set -euo pipefail
cd "$(dirname "$0")/.."
./scripts/sync_shared.sh
rm -rf dist && mkdir -p dist
cd plugins/business-kit/skills
for s in */; do
  s="${s%/}"
  zip -qr -X "../../../dist/${s}.zip" "$s" -x '*.DS_Store' '*__pycache__*'
done
cd ..
zip -qr -X ../../dist/business-kit-plugin.zip .claude-plugin skills -x '*.DS_Store' '*__pycache__*'
cd ../..
zip -qj -X dist/business-kit-all-skills.zip dist/onboarding.zip dist/design-interview.zip dist/website-builder.zip dist/app-builder.zip dist/publish-site.zip dist/content-creator.zip dist/personal-brand.zip dist/video-editor.zip
ls -la dist

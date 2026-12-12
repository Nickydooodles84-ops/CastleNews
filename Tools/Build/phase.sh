#!/bin/bash
# phase.sh N "Name" : tick phase N in BUILD_PLAN.md and commit. Skips ticking lines marked [~].
cd "D:/UnrealProjects/CastleNews/CastleNews"
sed -i "/^## Phase $1 /,/^## /s/- \[ \]/- [x]/; s/^- Current phase:.*/- Current phase: **$(($1+1))**/; s/^- Last commit:.*/- Last commit: Phase $1/" Docs/BUILD_PLAN.md
git add -A 2>/dev/null; git commit -q -m "Phase $1: $2

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; git log --oneline | head -3; git status --short | head -3

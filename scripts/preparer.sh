#!/usr/bin/env bash
# Prépare une session Claude Code dans le cloud : dépendances du jeu et Blender.
set -e
cd "$(dirname "$0")/.."
npm ci --no-audit --no-fund
pip install --break-system-packages --quiet bpy==5.3.1 || echo "Blender non installé : vérifie la version de Python (3.13 attendue)"
npm run -s build

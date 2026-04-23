#!/usr/bin/env bash
set -euo pipefail

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install pyinstaller==6.10.0

pyinstaller --clean --noconfirm ai_seo_writer.spec

echo "Build complete. Output: dist/ai_seo_writer"

#!/usr/bin/env bash
set -euo pipefail

if [ ! -f .env ]; then
  cp .env.example .env
  echo "[deploy] 已创建 .env，请先填写 LLM_API_KEY 后重新执行。"
  exit 1
fi

docker compose up -d --build
echo "[deploy] 部署完成: http://localhost:8000/health"

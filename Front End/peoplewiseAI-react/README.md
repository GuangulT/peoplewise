Quick Start (Local Dev)

# 1 – clone repo
$ git clone https://github.com/alixhypher/Endless-Moments-HR.git && cd Front\ End/peoplewiseAI-react

# 2 – install deps (host‑native option)
$ npm ci

# 3 – start dev server (host‑native)
$ npm run dev
# visit http://localhost:5173

Hot reload is powered by Vite + React Fast Refresh.

# Docker Workflows

## 1. Dev container (hot‑reload)

$ docker compose up ui-dev          # binds port 5173

Mounts source via bind‑mount.

Sets WATCHPACK_POLLING=true so changes under src/ trigger instant reload.

## 2. Production image

$ docker compose up --build ui      # builds multi‑stage image, serves dist/ on 3000

Multi‑stage Dockerfile installs prod deps only.

Static bundle served by serve (small Node HTTP server).
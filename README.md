# Project Hatchling

Project Hatchling is a local-first, Tamagotchi-style AI pet prototype. The pet is powered by a local LLM through Ollama, but the game engine owns all canonical state so progression stays deterministic and testable.

This workspace is an early playable prototype. The current layout is organized around the PRD bundle:

- `frontend/` - React + TypeScript + Vite client
- `backend/` - FastAPI backend with deterministic pet simulation
- `prompts/` - runtime prompt templates for the pet model
- `schemas/` - JSON schemas for runtime validation and persistence
- `ollama/` - custom Ollama `Modelfile`
- `docs/` - architecture and test notes extracted from the PRD bundle
- `data/` - local save and backup output

## Current status

The repo contains a working FastAPI simulation backend, a React nursery UI, chat actions with submenus, local save/load with session snapshots, onboarding/profile customization, Ollama model discovery, proactive care events, and a strict speech cap of `level * 3` words per pet response.

## Quick start

The project is split into two apps:

1. Backend
   - `cd backend`
   - create a virtual environment if one is not present
   - install dependencies from `pyproject.toml`
   - run `.venv\Scripts\python -m uvicorn app.main:app --host 127.0.0.1 --port 8000`
2. Frontend
   - `cd frontend`
   - run `npm install`
   - run `npm run dev -- --host 127.0.0.1 --port 5173`

Open `http://127.0.0.1:5173`.

The frontend model picker loads models from Ollama at `http://localhost:11434/api/tags`. It supports local tags such as `qwen3.5:4b` and cloud tags such as `gpt-oss:120b-cloud` when they are available in Ollama.

Action sounds use Kenney UI Audio assets under Creative Commons CC0. The vendored license is in `frontend/public/audio/kenney-ui-audio/License.txt`.

For local lifecycle testing, `POST /api/debug/time-jump` with `{"minutes_without_care": 31}` triggers a proactive attention request, and `{"minutes_without_care": 1441}` tests the 24-hour egg loss rule.

## Design rule

The engine owns the simulation. The LLM owns personality, reaction, and structured output.

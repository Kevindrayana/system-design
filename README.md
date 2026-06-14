# DDIA System Design — Learn & Quiz

An interactive, [boot.dev](https://www.boot.dev/)-style learning app for
*Designing Data-Intensive Applications* (DDIA) by Martin Kleppmann.

Instead of being a plain quiz, each chapter is a linear sequence of short
**lessons**: you read a concise, intuitive explanation of one concept, then
answer a few questions about it. You have to answer each question correctly to
move on, and finishing every lesson completes the chapter.

- **12 chapters** across DDIA's 3 parts → **60 lessons / 123 questions**
- Read-then-quiz lessons with a two-column layout (context left, quiz right)
- Retry-until-correct questions; per-lesson and per-chapter progress tracking
- Light/dark theme; progress is saved per browser (no login)

## Project layout

```
backend/        Flask + SQLite API (no ORM)
  app.py            routes + serves the built frontend
  models.py         SQLite schema
  sd_service.py     chapter/lesson/answer/progress logic
  scripts/seed_sd.py  seeds topics, lessons, and questions
frontend/       React + TypeScript + Vite (vanilla CSS)
  src/pages/        Roadmap, Chapter, Lesson
  src/api.ts        typed API client
requirements.txt  Python dependencies
run.sh          one-command dev startup
```

## Prerequisites

- Python 3.10+
- Node.js 18+ and npm

## Quick start (one command)

```bash
./run.sh
```

This installs dependencies (first run), seeds the database, starts the Flask
API on port 5000, and starts the Vite dev server on port 5173. Open
**http://localhost:5173**. Press `Ctrl-C` to stop both.

## Manual setup

### 1. Backend (Flask API, port 5000)

```bash
pip install -r requirements.txt          # first time only
python backend/scripts/seed_sd.py        # seed: 12 topics / 60 lessons / 123 questions
python backend/app.py
```

> Re-running the seed performs a clean rebuild of the lesson/question tables, so
> it's safe to run again after content changes.

### 2. Frontend (Vite dev server, port 5173)

```bash
cd frontend
npm install                              # first time only
npm run dev
```

Open **http://localhost:5173**. The dev server proxies `/api` requests to the
backend, so both run on the same origin in the browser.

## Single-server mode (build + serve from Flask)

Build the frontend and let Flask serve it from `frontend/dist` on one port:

```bash
cd frontend && npm install && npm run build && cd ..
python backend/scripts/seed_sd.py
python backend/app.py        # serves the SPA + API at http://127.0.0.1:5000
```

## Configuration

| Variable | Where | Default | Purpose |
| --- | --- | --- | --- |
| `PORT` | backend | `5000` | Flask listen port |
| `CORS_ORIGINS` | backend | `http://localhost:5173,http://127.0.0.1:5173` | Comma-separated allowed origins for `/api/*` |
| `VITE_API_BASE_URL` | frontend | _(same origin)_ | Override the API base URL at build/dev time |

## How it works

- The frontend identifies each visitor with a random id stored in `localStorage`
  (sent as the `X-User-Id` header); progress is keyed to it.
- Answers are checked server-side — the correct choice is never sent to the
  client until you've answered correctly.
- Progress is stored in SQLite at `backend/instance/app.db` (gitignored).

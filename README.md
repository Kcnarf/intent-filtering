# intent-filtering

Single Page App experimenting NLP-based intent filtering on IMDB

The goal of this project is to replace traditional filters (checkbox, dropdowns, ...) by a text area where the user defines its filters in natural language, in order to ease User experience.

![ui guide](./img/ui_guide.png)

# Stages of the project

This project follows 5 stages :
  - ✅ **STAGE 0 - Prerequisites**: build infrastructure, make documentation (README.md), make the project AI-ready (AGENTS.md, TESTING.md)
  - ✅ **STAGE 1 - Backend**: build the backend (IMDb data, SQLite, Python/FastAPI, endpoints accepting filters as structured objects)
  - ✅ **STAGE 2 - Frontend**: build the frontend (React/Next.js, Tailwind CSS, a dashboard with Big Numbers dataviz and traditional filters, requests to backend with filters sent as structured objects)
  - ✅ **STAGE 3 - Intent filtering**: add NLP intent filtering — a `/intent` endpoint transforms raw natural language text into the same structured filter objects used by Stage 2
  - 🚧 **STAGE 4 - Deployment**: deploy the MVP as a live demo (Fly.io for the backend, Vercel for the frontend)
  - **STAGE 5 - Scaling**: add many filters to evaluate scalability of the approach

Currently working on **STAGE 4 - Deployment**.

## AI-assisted development methodology

Built with Claude Code following a structured human-in-the-loop approach where the human retains all architecture and quality decisions.
  - **Two explicit modes per task.** Standard (agent autonomy) for trivial tasks; Strict for non-trivial features, with three human-gated phases: REASON (collaborative alignment on objectives → system-level path → detailed plan, each approved before proceeding), PERSIST (plan written to a timestamped file before any edit, cf. next point), and ACT (implement → verify → fix, with escalation after 2 failed passes). Full workflow in `AGENTS.md`.
  - **Plan before code.** In Strict mode, a timestamped plan file is approved before any file is edited — creating an auditable decision trail across sessions.
  - **Code and tests are never mixed in one agent step.** Either TDD or code-first, but always sequentially with a human checkpoint between.
  - **Soft QA gates.** `/skill-verifying-code` and `/skill-verifying-test` produce a rule-by-rule binary verdict (✅/❌) before any task is marked done. Hard enforcement via hooks and CI is the identified next step.
  - **Hard limits on agent autonomy.** The agent never commits code, touches at most 3 source files per task without re-scoping, and escalates to the human after 2 failed verification passes rather than looping indefinitely.
  - **Agent-agnostic rules, tool-specific extensions.** `AGENTS.md` for any agent; `CLAUDE.md` for Claude Code specifics; `.claude/commands/` for reusable skills invoked at each work phase.

# Stack

| Layer | Technology |
|---|---|
| Backend language | Python 3.12 |
| Dependency manager | uv |
| API framework | FastAPI + uvicorn |
| Database | SQLite |
| SQL middleware | SQLAlchemy 2.0 async + aiosqlite |
| Data validation | Pydantic v2 (bundled with FastAPI) |
| Frontend framework | Next.js 16 (App Router) + React 19 |
| Frontend language | TypeScript |
| Frontend package manager | pnpm |
| Component library | shadcn/ui |
| Styling | Tailwind CSS v4 |
| NLP | LLM API call from FastAPI backend (Stage 3) |
| Backend hosting | Fly.io (Stage 4) |
| Frontend hosting | Vercel (Stage 4) |

# Repository structure

```
./api/                  backend
  scripts/              ETL and utility scripts
    etl.py              downloads IMDb TSVs, builds the SQLite database
    eval_intent.py      golden-dataset regression script evaluating LLM intent-extraction behavior (real API calls)
  data/                 gitignored — generated locally by running etl.py
    imdb.db             SQLite database
./frontend/             frontend SPA (Next.js, App Router)
  src/
    app/
      layout.tsx        root layout, metadata, fonts
      page.tsx          main dashboard page (state + layout)
      globals.css       Tailwind base styles
    components/
      ui/               shadcn/ui generated components
      BigNumber.tsx     reusable stat card with gold gradient (type, value, optional children)
      MovieList.tsx     movie list with sortable columns (rating, votes, year) — sorted server-side
      SortableColumnHeader.tsx  clickable column header with sort direction indicator
      FilterChip.tsx    reusable filter chip component (active and pending states)
      FilterChips.tsx   active filter chips layout (main area on mobile, sheet on all screens)
      FilterRecap.tsx   sticky recap block (active/pending pairs + Apply/Discard/Clear buttons)
      FilterPanel.tsx   filter controls (genre, year, rating, votes) with sticky recap at top
      IntentInput.tsx   natural-language filter input (textarea, loading state, LLM message display)
      GenreMultiSelect.tsx  multi-select dropdown for genre filtering
      MiniScoreBars.tsx rating distribution visualization (mini bar chart)
    lib/
      types.ts          TypeScript interfaces matching API schemas
      api.ts            fetchMoviesStat(), fetchMovies(), fetchIntent()
      filterSlots.ts    buildFilterSlots() helper for active/pending chip diffing
  .env.local            gitignored — set NEXT_PUBLIC_API_URL
```

# Prerequisites

**Backend** — uses `uv` as Python installer and dependency manager.

If not yet installed, install `uv` via the standalone installer (works on all macOS versions — do not use Homebrew for uv):
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Then install Python 3.12 via uv (no separate Python installation needed):
```bash
uv python install 3.12
```

**Frontend** — uses `pnpm` as package manager. Requires Node.js ≥ 18.

If not yet installed, install `pnpm` via:
```bash
npm install -g pnpm
```

# Quick start

Install dependencies:
```bash
cd api
uv sync
```

Run the ETL script once to build the local database (requires an internet connection, ~5 min):
```bash
uv run python scripts/etl.py
```

Launch the backend API:
```bash
uv run uvicorn app.main:app --reload
```

Run the test suite:
```bash
uv run pytest
```

Evaluate the intent-extraction LLM behavior against the golden dataset (makes real Anthropic API calls — run whenever the model, provider, or system prompt changes):
```bash
uv run python scripts/eval_intent.py
```

Install frontend dependencies and launch the frontend:
```bash
cd frontend
pnpm install
pnpm dev
```

Create `.env.local` and set:
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

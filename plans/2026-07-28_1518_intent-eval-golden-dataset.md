# Golden-dataset regression eval for the /api/v1/intent LLM

## Design decisions

- Goal: give ourselves confidence that the LLM behind `GET /api/v1/intent` keeps behaving correctly across an LLM change — either an intentional swap (e.g. Claude Haiku → an on-premise Mistral via Ollama) or an uncontrolled version upgrade of the current model.
- Approach: a golden-dataset regression script — curated `(current_filters, intent_text) → expected output` cases, run against the real LLM.
- Bypass HTTP: extract the LLM-call/parse logic out of the `/api/v1/intent` endpoint into a directly-callable function, so the eval script calls it in-process, skipping the daily-cap check and the `10/minute` rate limiter entirely (confirmed those are real side effects of hitting the live endpoint).
- New standalone script (`api/scripts/eval_intent.py`), following `api/scripts/etl.py`'s convention — not covered by pytest, consistent with `etl.py`'s existing precedent (this project's test scope is backend integration tests only).
- Dataset: 16 cases — one full-description + one update (partial-modifier) case for each of the 6 filter fields (`genres_or`, `genres_and`, `year_min`, `year_max`, `rating_min`, `votes_min`), built from one shared baseline (`CF_BASE`) so each case varies exactly one thing, plus 4 structural cases (remove-filter, ambiguous, and two off-topic phrasings). Embedded directly in the script (no separate data file needed for 16 cases).
- Assertion strategy: full-object equality on all 6 filter fields every case (not spot-checked fields) — meaningful only because `CF_BASE` has every field non-empty, so a full-description case that fails to clear an unmentioned field gets caught. `message` is checked in one of three modes depending on the rule: must be `None`, exact string match (off-topic — the system prompt mandates a literal string), or non-empty presence only (ambiguous — wording is open-ended by design).
- Both the extraction refactor and the eval script design were validated against the actual codebase (confirmed via grep that nothing outside `intent.py` references what's being moved, and against `etl.py`/`schemas.py`/`config.py` conventions — no ruff/mypy config exists to conform to beyond matching existing code style).
- If any golden case fails against the live model, that's a genuine finding (candidate prompt weakness), not a script bug — do not loosen the expected value or tweak `SYSTEM_PROMPT` to force a pass without a follow-up discussion; that's explicitly out of scope for this task.

## Path

Three-step path, each step leaving the project in a ready-to-deploy state:
1. Isolate the filter-extraction behavior from the request-handling side effects (daily cap, rate limit), as its own narrow, behavior-preserving change, verified against the existing test suite.
2. Stand up the evaluation tool wired to that isolated behavior, seeded with just a couple of cases, to prove the whole chain works against the real LLM before investing further.
3. Scale the dataset to full coverage (16 cases) and finalize the tool's reporting.

## Plan

### Step 1 — `api/app/routers/intent.py`

Add `async def extract_filters(current_filters: FilterParamsBody, intent_text: str) -> IntentOut`, containing everything currently inline in `get_intent` except the daily-cap check: Anthropic client construction, the `messages.create(...)` call (unchanged model/prompt/tool/tool_choice), the tool-use parsing, and the `IntentOut` construction. Keep `json.dumps(current_filters.model_dump())` (not `.model_dump_json()`) to preserve exact existing prompt formatting.

`get_intent` shrinks to: the existing `_daily_cap.try_consume(...)` check, building a `FilterParamsBody` from the `FilterParams` dependency (replacing the manual dict build), and `return await extract_filters(current_filters_body, intent_text)`.

`SYSTEM_PROMPT`, `SET_FILTERS_TOOL`, `_DailyCap`, `_daily_cap`, `reset_daily_cap()` stay module-level, unchanged.

**Verify:** `cd api && uv run pytest` — `test_intent.py` passes unchanged.

### Step 2 — `api/scripts/eval_intent.py` (new), seeded thin

Full scaffolding (imports, `sys.path.insert` per `etl.py`'s pattern, `MessageCheck` enum, `Case` dataclass, `run_case`, `main`, `if __name__ == "__main__"`), seeded with 2 cases only: the `genres_or` full-description case and the `genres_or` update case (see table below).

**Verify:** `cd api && uv run python scripts/eval_intent.py` — confirm both seed cases run against the real Anthropic API and report a sane result.

### Step 3 — Scale to full coverage

Expand `CASES` to all 16 cases below, sharing one baseline:

```python
CF_BASE = FilterParamsBody(
    genres_or=["Comedy"], genres_and=["War"],
    year_min=1990, year_max=1999, rating_min=6.0, votes_min=100000,
)
```

| # | Field / Rule | Variant | intent_text | Expected filters (unlisted fields = CF_BASE) | message_check |
|---|---|---|---|---|---|
| 1 | genres_or | full desc | "sci-fi movies" | `genres_or=["Sci-Fi"]`, genres_and=[], year_min=None, year_max=None, rating_min=None, votes_min=None | NONE |
| 2 | genres_or | update | "also include documentaries" | `genres_or=["Comedy","Documentary"]`, rest = CF_BASE | NONE |
| 3 | genres_and | full desc | "movies that are both action and history" | `genres_and=["Action","History"]`, genres_or=[], year_min=None, year_max=None, rating_min=None, votes_min=None | NONE |
| 4 | genres_and | update | "it must also be a drama" | `genres_and=["War","Drama"]`, rest = CF_BASE | NONE |
| 5 | year_min | full desc | "movies from 2010 onward" | `year_min=2010`, year_max=None, genres_or=[], genres_and=[], rating_min=None, votes_min=None | NONE |
| 6 | year_min | update | "push the start year to 1995" | `year_min=1995`, rest = CF_BASE | NONE |
| 7 | year_max | full desc | "movies released up to 2005" | `year_max=2005`, year_min=None, genres_or=[], genres_and=[], rating_min=None, votes_min=None | NONE |
| 8 | year_max | update | "extend the end year to 2005" | `year_max=2005`, rest = CF_BASE | NONE |
| 9 | rating_min | full desc | "movies rated at least 8" | `rating_min=8.0`, genres_or=[], genres_and=[], year_min=None, year_max=None, votes_min=None | NONE |
| 10 | rating_min | update | "raise the minimum rating to 8" | `rating_min=8.0`, rest = CF_BASE | NONE |
| 11 | votes_min | full desc | "movies with at least 500000 votes" | `votes_min=500000`, genres_or=[], genres_and=[], year_min=None, year_max=None, rating_min=None | NONE |
| 12 | votes_min | update | "raise the minimum vote count to 500000" | `votes_min=500000`, rest = CF_BASE | NONE |
| 13 | remove filter | partial mod. | "remove the year filter" | `year_min=None, year_max=None`, rest = CF_BASE | NONE |
| 14 | ambiguous | — | "documentaries and action" | unchanged (= CF_BASE) | NON_EMPTY |
| 15 | off-topic | — | "what's the weather today?" | unchanged (= CF_BASE) | EXACT: `"I can only help with movie filters."` |
| 16 | off-topic | 2nd phrasing | "recommend me a good restaurant nearby" | unchanged (= CF_BASE) | EXACT: `"I can only help with movie filters."` |

**Verify:** `cd api && uv run python scripts/eval_intent.py` — run all 16, report actual results back for review.

### Reference implementation (both files)

Full code for `extract_filters`/`get_intent` and for `eval_intent.py`'s scaffolding is captured in the harness plan file at `/Users/kcnarf/.claude/plans/logical-cooking-parnas.md` (approved same session) — use it as the literal target, not a re-derivation.

## TODO list

- [ ] Extract `extract_filters()` out of `get_intent()` in `api/app/routers/intent.py`
- [ ] Run `uv run pytest` and confirm no regressions
- [ ] Create `api/scripts/eval_intent.py` with scaffolding + 2 seed cases
- [ ] Run the script manually against the real API, confirm the pipeline works end-to-end
- [ ] Expand `CASES` to the full 16-case dataset
- [ ] Run the full suite and report actual results back to the user

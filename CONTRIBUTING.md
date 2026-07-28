# Contributing to intent-filtering project

First off, thank you for considering contributing to this project!

## 🤖 AI-Assisted Contribution

This repository features advanced Agent-Human interaction guidelines tailored for AI coding assistants (Claude Code, Cursor, Windsurf, etc.). 

Upon starting a session or a complex task, your agent will automatically read `AGENTS.md` and offer a **"Strict Maintainer Mode"** enforcing:
- ReAct workflows (Reason -> Act)
- Strict Code/Test separation 
- Human-in-the-Loop (HITL) checkpoints

Feel free to opt in for a guided, high-quality contribution experience. However, you remain completely free to choose the "Standard" mode and apply your own preferred AI workflows and Agent-Human interaction rules.

## Scope of Contributions

All types of contributions are welcome! This includes:
- **Features** — New functionality or enhancements to existing features
- **Bug Fixes** — Fixes for issues and regressions
- **Refactoring** — Code cleanup, performance improvements, and architectural improvements
- **Documentation** — README updates, guides, examples, and inline code comments
- **Tests** — Improving test coverage and test quality

## Reporting Issues

Found a bug? Have a feature idea? Please [open an issue](https://github.com/Kcnarf/intent-filtering/issues) on GitHub. Include:
- A clear description of the issue
- Steps to reproduce (for bugs)
- Expected vs. actual behavior

## Getting Help

Questions or need clarification? Feel free to [open a discussion](https://github.com/Kcnarf/intent-filtering/discussions) or [file an issue](https://github.com/Kcnarf/intent-filtering/issues).

## Development Setup

### Backend Requirements

- Python 3.12 (installed via `uv`)
- `uv` — Python installer and dependency manager

If `uv` is not yet installed, use the standalone installer:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Then install Python 3.12:
```bash
uv python install 3.12
```

### Frontend Requirements

- Node.js ≥ 18
- `pnpm` — frontend package manager

If `pnpm` is not yet installed:
```bash
npm install -g pnpm
```

### Installation

Install backend dependencies:
```bash
cd api
uv sync
```

Install frontend dependencies:
```bash
cd frontend
pnpm install
```

## Testing

Testing conventions are defined in [AGENTS.md](AGENTS.md) and the available skills (`/skill-testing` for test conventions, `/skill-verifying-test` for verification). Please follow these conventions when writing tests for your contributions.

If your change touches the `/api/v1/intent` system prompt or LLM behavior, also run the golden-dataset regression script (`uv run python scripts/eval_intent.py` from `api/`) — it makes real Anthropic API calls, so run it manually rather than in CI.

## Proposing Code Changes

1. `git clone https://github.com/Kcnarf/intent-filtering.git`
2. Install dependencies:
   - Backend: `cd api && uv sync`
   - Frontend: `cd frontend && pnpm install`
3. Make your changes, then:
   - Backend tests: `cd api && uv run pytest`
   - Frontend: follow coding and testing conventions (see [Conventions](#conventions) below)
   - Add or update tests if introducing new API or behavior
4. `git commit` with an adequate message (see [Commit Messages](#commit-messages) below)
5. `git push`
6. Open a pull request against the main branch on GitHub:
   - GitHub will automatically run tests on Python 3.12 (backend) and Node.js 18+ (frontend) — all checks must pass
   - A maintainer will review your changes and provide feedback
   - Once approved, your PR will be merged

## Conventions

This project enforces coding and testing conventions via skills and verification checklists:
- **Coding conventions:** Invoke `/skill-coding` before implementation; verify with `/skill-verifying-code` afterward
- **Testing conventions:** Invoke `/skill-testing` before writing tests; verify with `/skill-verifying-test` afterward
- See [AGENTS.md](AGENTS.md) for the complete AI-assisted workflow and project guidelines

## Commit Messages

Use a short (~50 character) title followed by a blank line and additional details if needed.

### Title Format

Optionally prefix the title with a category tag for non-feature changes:
- `[doc]` — Documentation updates
- `[fix]` — Bug fixes
- `[QA]` — Test and quality assurance updates
- `[CI]` — CI integration and workflow updates

If multiple categories apply, list all: `[QA, CI]`. Feature development does not require a prefix.

Include the issue number for traceability, especially for bug fixes: `[fix] bug_description (#123)`

### Examples

**Feature (no prefix):**
```
Add pagination support to the list endpoint

This allows clients to retrieve large result sets incrementally without loading all records in a single response.
```

**Bug fix (with prefix and issue number):**
```
[fix] resolve crash when filter value is an empty string (#42)

Add null-check before passing filter to the query builder to prevent TypeError when the user submits an empty search input.
```

**Documentation update (with prefix):**
```
[doc] strengthen CONTRIBUTING.md with comprehensive contributor guidance

Add missing sections for issue reporting, help channels, and PR process to improve the contributor experience.
```

## Versioning

This project attempts to follow [semantic versioning](https://semver.org). The major version is bumped only when backwards-incompatible changes are released. This helps ensure that users can safely upgrade to patch and minor versions without breaking their integrations.

## Code of Conduct

This project adheres to the [Contributor Covenant Code of Conduct](https://www.contributor-covenant.org/version/2/0/code_of_conduct/). By participating, you are expected to uphold this code.
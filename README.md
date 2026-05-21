# RepoMemory

**Give your AI coding assistant architectural memory for any repository.**

RepoMemory continuously analyzes your codebase and writes structured project memory that tools like [Cursor](https://cursor.com) can use automatically. It is not a vector database or a generic RAG wrapper — it builds a **living, evolving map** of how your project is actually organized: stack, patterns, domains, risks, and conventions.

Works with **Laravel, React, Next.js, Vue, Django, Go, Rust**, and polyglot layouts. You tested one stack; the same pipeline applies to all supported projects.

---

## The problem

AI coding assistants have strong short-term context but weak **long-term architectural memory**. They forget:

- Why the codebase is structured the way it is
- Team conventions (thin controllers, service layer, no repositories, etc.)
- Domain boundaries and where new code should live
- Drift between documented assumptions and reality

RepoMemory scans the repository itself and materializes that knowledge into `.memory/` — so the assistant reasons about **your** project, not a generic tutorial.

---

## What RepoMemory does

| Capability | Description |
|------------|-------------|
| **Filesystem scan** | Indexes the repo with sensible ignore rules (`node_modules`, `vendor`, `.git`, …) |
| **Framework detection** | Detects Laravel, React, Next.js, Vue, Django, Go, Docker, and more from manifests |
| **Pattern heuristics** | Surfaces conventions: service layer, FormRequests, events, components, migrations, etc. |
| **Domain / module map** | Laravel domains or generic module layout → `domains.md` |
| **Codebase structure** | Entry points, large files, modules — **every** stack → `codebase.md` |
| **Architecture graph** | Mermaid diagram → `graph.md` |
| **Contradiction detection** | Flags mismatches (e.g. “thin controllers” vs 36KB controller) → `contradictions.md` |
| **Ranked insights** | Prioritized bullets in `project.md` for the assistant |
| **Git history** | Recent commits, hot paths, active directories → `history.md` |
| **Scan drift** | Compares with previous scan → “Changes Since Last Scan” |
| **Temporal timeline** | Append-only scan history → `timeline.jsonl` |
| **Cursor integration** | Installs `.cursor/rules/repomemory.mdc` to point the agent at memory |
| **Optional LLM summary** | LiteLLM enriches detector output → `insights.md` |
| **Laravel deep dive** | Controller sizes, refactor priorities → `laravel.md` (PHP monolith only) |
| **Git post-commit hook** | Auto-refresh memory after each commit (optional) |

---

## How it works

```
┌─────────────────┐     scan      ┌──────────────────┐
│  Your repo      │ ────────────► │  RepoMemory CLI  │
│  (any stack)    │               │  (Docker/Python) │
└─────────────────┘               └────────┬─────────┘
                                           │
                                           ▼
                                  ┌──────────────────┐
                                  │  .memory/        │
                                  │  project.md      │
                                  │  codebase.md     │
                                  │  domains.md      │
                                  │  …               │
                                  └────────┬─────────┘
                                           │
                                           ▼
                                  ┌──────────────────┐
                                  │  Cursor (or IDE) │
                                  │  reads via rule  │
                                  └──────────────────┘
```

1. You run `repomemory scan` **on your project** (not inside RepoMemory’s own repo for daily use).
2. RepoMemory writes `.memory/` and a Cursor rule into **your** project root.
3. You open **your project** in Cursor.
4. The agent follows the rule and reads memory for architectural questions.
5. Optionally, a **git hook** re-runs scan after each commit.

Memory is a **snapshot**. It does not update on every save — only on `scan`, or on commit if the hook is installed.

---

## Quick start

### Prerequisites

- **Docker** (recommended): [OrbStack](https://orbstack.dev/) or Docker Desktop with Compose v2  
- **Or** Python 3.11+

### 1. Clone and build

```bash
git clone https://github.com/ersoytasci/repomemory.git
cd repomemory
docker compose build
chmod +x scripts/scan.sh
```

### 2. Scan your project

```bash
./scripts/scan.sh /path/to/your-app --fix-gitignore
```

Example:

```bash
./scripts/scan.sh ~/projects/my-laravel-app
```

### 3. Open your project in Cursor

Open **`my-laravel-app`** in Cursor — not the `repomemory` tool repo.

Ask the agent:

> According to `.memory/project.md`, where should new business logic live?

For guaranteed context, attach:

```
@.memory/project.md
```

---

## Installation

### Docker (recommended)

No local Python required. The container mounts your target repo and writes `.memory/` on the host.

```bash
docker compose build
./scripts/scan.sh /path/to/your-project
```

Equivalent:

```bash
REPO_PATH=/path/to/your-project docker compose run --rm repomemory scan /workspace
make scan REPO=/path/to/your-project
```

### Local Python

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[llm]"       # optional LLM: litellm included
repomemory scan /path/to/your-project
```

---

## CLI usage

```bash
# Scan current directory
repomemory scan

# Scan another repo
repomemory scan /path/to/your-app

# Skip Cursor rule install
repomemory scan --no-cursor

# Add .memory/ to .gitignore if missing
repomemory scan --fix-gitignore

# Git history window (default 90 days)
repomemory scan --git-days 90 --no-git

# LLM summary (requires API key)
export OPENAI_API_KEY=sk-...
repomemory scan --llm
repomemory scan --llm --model gpt-4o

# Minimal output (for git hooks)
repomemory scan --quiet
```

### Auto-refresh on commit (git hook)

Install a `post-commit` hook on **your application repo**:

```bash
./scripts/install-hook.sh /path/to/your-app
```

After each `git commit`, memory is regenerated in the background (`--no-cursor` so the rule file is not rewritten every time).

Remove:

```bash
REPO_PATH=/path/to/your-app docker compose run --rm repomemory uninstall-hook /workspace
```

---

## Generated files

All output lives in **your project** under `.memory/`:

| File | Always? | Purpose |
|------|---------|---------|
| `project.md` | Yes | Main memory: ranked insights, architecture, patterns, contradictions, drift |
| `codebase.md` | Yes | Universal structure: stack, modules, large files, entry points |
| `domains.md` | Yes | Domain map (Laravel) or module map (other stacks) |
| `graph.md` | Yes | Mermaid architecture overview |
| `meta.json` | Yes | Machine-readable metadata for tooling |
| `timeline.jsonl` | Yes | One JSON line per scan (temporal history) |
| `history.md` | If git repo | Branch, commits, hot paths |
| `contradictions.md` | If issues found | Memory vs on-disk mismatches |
| `laravel.md` | Laravel only | Controller sizes and refactor priorities |
| `insights.md` | With `--llm` | AI-generated architectural summary |

Cursor rule (recommended to commit for the team):

| File | Purpose |
|------|---------|
| `.cursor/rules/repomemory.mdc` | Tells the agent to read `.memory/` before cross-cutting changes |

### What to commit

| Commit | Do not commit |
|--------|----------------|
| `.cursor/rules/repomemory.mdc` | `.memory/` (local, regenerated; use `--fix-gitignore`) |

---

## Supported stacks

Auto-detected from manifests and layout:

- **PHP:** Laravel, Symfony  
- **JavaScript / TypeScript:** React, Next.js, Vue, Nuxt, Svelte, Express, Vite, Tailwind  
- **Python:** Django, generic Python (`pyproject.toml`, `requirements.txt`)  
- **Go:** modules with `internal/`, `cmd/`  
- **Rust:** Cargo  
- **Ruby:** Bundler  
- **Ops:** Docker Compose  
- **Fallback:** Generic polyglot (module roots under `src/`, `lib/`, `app/`, `packages/`, …)

Stack-specific analyzers run automatically:

- **Laravel** → rich `domains.md` + `laravel.md`  
- **Everything else** → `codebase.md` + generic `domains.md` (module map)

---

## Cursor integration

RepoMemory does **not** watch your editor. Integration works via:

1. **Project rule** (`alwaysApply: true`) — instructs the agent to read `.memory/` for architectural work.  
2. **On-demand reads** — the agent opens files when relevant.  
3. **Explicit `@` mentions** — e.g. `@.memory/project.md` for guaranteed context.

The rule is loaded when you open the **scanned project** in Cursor. Memory stays on disk until the next `scan` or hook run — if you change code for two days without scanning, memory may be stale.

---

## Environment variables (Docker / LLM)

Pass through via shell or `docker-compose.yml`:

| Variable | Purpose |
|----------|---------|
| `OPENAI_API_KEY` | LiteLLM → OpenAI models |
| `ANTHROPIC_API_KEY` | LiteLLM → Claude |
| `REPOMEMORY_MODEL` | Default model (default: `gpt-4o-mini`) |
| `REPOMEMORY_HOME` | Path to this repo when installing hooks |

Example:

```bash
OPENAI_API_KEY=sk-... ./scripts/scan.sh ~/projects/my-app --llm
```

---

## Example: Laravel project

After scanning a service-oriented Laravel app, memory might report:

- **Architecture:** PHP monolith, service-oriented structure  
- **Patterns:** Thin controllers (heuristic), business logic in Services  
- **Contradiction:** `VehicleController.php` is 36KB — extract to Services  
- **Domains:** Vehicles, Firms, Finance, Support, …  

The agent can then answer: *“Put new vehicle logic in `app/Services`, not in the fat controller.”*

---

## Project structure

```
repomemory/
├── repomemory/
│   ├── cli/              # Typer CLI (scan, install-hook, version)
│   ├── core/             # Scanner, git, diff, enrich pipeline
│   ├── detectors/        # Framework, patterns, Laravel, generic structure
│   ├── memory/           # Markdown / JSON writers
│   ├── integrations/     # Cursor rule, git hook, gitignore policy
│   └── providers/        # LiteLLM summarizer
├── scripts/
│   ├── scan.sh           # Scan any repo via Docker
│   └── install-hook.sh   # Install post-commit hook on a target repo
├── docker-compose.yml
├── Dockerfile
└── pyproject.toml
```

---

## Development

```bash
pip install -e ".[llm]"
pytest
docker compose build && ./scripts/scan-here
```

---

## Roadmap

- [x] Phase 1 — Scan, frameworks, patterns, `project.md`, Cursor rule, Docker  
- [x] Phase 2 — Git history, scan drift  
- [x] Phase 3 — Domains, graph, contradictions, ranking, timeline, optional LLM  
- [x] Phase 4 — Git hook, gitignore policy, hot paths, Laravel deep dive, polyglot `codebase.md`  
- [ ] Tree-sitter / AST analysis  
- [ ] `repomemory watch` (refresh on file changes)  
- [ ] Local LLM via Ollama  
- [ ] Deeper reasoning graph (service → model edges)  
- [ ] PyPI package publish  

---

## Philosophy

- **Invisible to the developer** — no manual wiki; the repo is the source of truth.  
- **Local-first** — scans run on your machine; `.memory/` stays local.  
- **Cursor-first, not Cursor-only** — memory is markdown; any tool can read it.  
- **Honest memory** — contradictions are surfaced, not hidden.

---

## License

MIT — see [LICENSE](LICENSE) (add a LICENSE file when publishing).

---

## What to push to GitHub (this repo)

### Include

- `repomemory/` — application source  
- `tests/`  
- `scripts/` (`scan.sh`, `install-hook.sh`)  
- `README.md`, `LICENSE`, `pyproject.toml`  
- `Dockerfile`, `docker-compose.yml`, `Makefile`, `.dockerignore`  

### Do **not** commit

| Path | Why |
|------|-----|
| `.venv/`, `venv/` | Local Python environment |
| `.env`, API keys | Secrets (`OPENAI_API_KEY`, etc.) |
| `.memory/` | Generated scan output (even if you ran `make scan-here` on this repo) |
| `.cursor/` | Generated when scanning this repo; users get the rule from **their** project scan |
| `__pycache__/`, `.pytest_cache/`, `dist/`, `build/` | Build / cache artifacts |
| `.DS_Store`, `.idea/`, `.vscode/` | Machine-specific |

Before the first push:

```bash
cd repomemory
git init
git add .
git status   # confirm no .venv, .memory, .env
git commit -m "Initial release: RepoMemory v0.4"
git remote add origin https://github.com/ersoytasci/repomemory.git
git push -u origin main
```

> **Note:** In **user application repos**, they *should* commit `.cursor/rules/repomemory.mdc` but usually **not** `.memory/` (see `--fix-gitignore`).

---

## Contributing

Issues and PRs welcome: https://github.com/ersoytasci/repomemory/issues  

Scan a real repo, open `.memory/project.md`, and tell us what the assistant still gets wrong — that’s the best feedback.

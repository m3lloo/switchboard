# Skills

Reusable instructions for AI-assisted development. Copy the files you need into a project's `docs/` folder and point
the project's `CLAUDE.md` at them so they are applied automatically.

| File | When it applies | Scope |
|------|-----------------|-------|
| [developer-mode.md](developer-mode.md) | Every reply: open with "Greetings, Developer!", the current version and branch, and act like a developer teammate | General |
| [plan-first.md](plan-first.md) | Every prompt: plan in phases, wait for approval, build one phase at a time | General |
| [git-workflow.md](git-workflow.md) | Branching, commits, pushes, versioning, automatic releases | General |
| [ci-cd.md](ci-cd.md) | Tests, GitHub Actions CI, automatic release job | General (example YAML is Python + Node) |
| [code-quality.md](code-quality.md) | Writing or changing any code | General |
| [stack-flask-react.md](stack-flask-react.md) | Only in Flask + React/TypeScript projects | Stack-specific |

## New project
Copy the five general files. Add a stack file if one matches, or ask the AI to write one (`stack-<name>.md`).
Then tell the AI to set the project up: it will plan the git repo, `VERSION`, `CHANGELOG.md`, tests, CI, and the
branch map first, and build them after you approve.

Add a new `.md` file per topic and list it in this table.

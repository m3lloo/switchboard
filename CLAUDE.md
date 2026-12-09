# Switchboard: project instructions

Flask backend + React/TypeScript frontend (Vite). Read and follow these skill files in `docs/` on every prompt:

- @docs/developer-mode.md (greeting, version and branch status line)
- @docs/plan-first.md (plan in phases, wait for approval, build one phase at a time)
- @docs/git-workflow.md (single `dev` branch, one PR into `main`, commits, versioning)
- @docs/ci-cd.md (tests and GitHub Actions)
- @docs/code-quality.md (clean code)
- @docs/stack-flask-react.md (Flask + React rules)

Project notes:
- Run: `dev.bat` (or `python backend/app.py --dev`) starts the API and the frontend together.
- Checks before finishing frontend work: `npx tsc --noEmit` and `npm run build` in `frontend/`.
- Version source of truth is the root `VERSION` file (`frontend/package.json` mirrors it).
- No `Co-Authored-By` or "Generated with" attribution lines in commits or PRs, from anyone including the AI.

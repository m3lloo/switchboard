# Stack rules: Flask backend + React/TypeScript frontend

**Applies when:** the project uses Flask (Python) and React with TypeScript. Adds to `code-quality.md`; don't copy it into other stacks.

## Backend (Flask)
- Keep layers separate: **routes** (HTTP in/out only) -> **services** (business rules) -> **models** (database).
  A route holds no business logic; a model knows nothing about HTTP.
- Business rules (stock changes, posting income/expense) live in one place and are reused, never copy-pasted.
- Validate input in the routes and return clear JSON errors with the right status (400/404/409).
- Config comes from `backend/.env`, never hard-coded. Keep `backend/.env.example` current.
- Every schema change ships with a migration (Alembic/Flask-Migrate), and a test enforces that models and migrations agree.
- Money is `Decimal`/`DECIMAL`, never float.
- One file per feature area in `backend/modules/` (blueprints); shared rules in `services.py`. Keep `app.py` a thin entry point.
- Split any file past ~300 lines by responsibility (e.g. `services.py` into `services/<module>.py`).
- Tests: `pytest` in `backend/tests/`, test database name ends in `_test`.
- Naming: `snake_case.py`, `snake_case` functions, `PascalCase` classes.

## Frontend (React + TypeScript)
- One component per file, small and focused. Pull repeated UI into shared components.
- API calls only through `src/api.ts`, never `fetch` inside components.
- No `any` unless unavoidable; type API rows and props.
- Styles in shared CSS files using classes and variables (design tokens), not scattered inline styles.
- Keep state as local as possible; no global state unless several distant components need it.
- Handle every state: loading, empty, error, and long text or large numbers.
- Accessible by default: labels on inputs, visible focus, sufficient contrast, keyboard operable, responsive to mobile width.
- Naming: `camelCase` variables, `PascalCase` components, types and component files.
- Checks before finishing: `npx tsc --noEmit` and `npm run build` pass.

## Suggested layout
```
backend/   app.py  models.py  services.py  modules/  migrations/  tests/  requirements.txt  .env.example
frontend/  src/    package.json
docs/      branches.md
.github/workflows/ci.yml
VERSION  CHANGELOG.md  README.md  .gitignore
```

# Tests and CI/CD: GitHub Actions

**Applies when:** setting up a project, or when a dependency, env var, service, or test/build command changes.
Part of the first phase of every new project (see `git-workflow.md`, "Project setup").

If tests or `.github/workflows/` are missing, **propose them in the plan** (see `plan-first.md`) and create them only
after approval, on a `chore/ci` branch.

## Detect the stack first
Look at the project (`requirements.txt`, `pyproject.toml`, `package.json`, `go.mod`, `pom.xml`, `Dockerfile`, ...) and
use its real language, versions, package manager, test runner, and database. The YAML below is an **example for a
Python backend plus a Node frontend**. Replace what doesn't match; delete jobs the project doesn't have.

## Tests
- Use the stack's standard runner (`pytest`, `vitest`/`jest`, `go test`, `mvn test`, ...), in the project's `tests/` folder.
- Start with a **smoke test** (app boots, health endpoint returns 200) so CI is green from day one. Add tests with every feature.
- New feature: tests for the happy path and the main failure cases. Bug fix: a regression test that fails without the fix.
- Deterministic only: no real network, no uncontrolled clock or randomness, no order dependence.
- Tests use a separate test database (name ends in `_test`), never the dev one.
- Frontend minimum: type check and build. Add unit/component tests when logic exists.
- Never skip, weaken or delete a test to get green.

## `.github/workflows/ci.yml`
Runs on every push and every pull request. It runs the **same commands** as the pre-push checklist.
Cancel superseded runs, pin action versions, cache dependencies, read-only token permissions by default.
```yaml
name: CI
on:
  push:
    branches: [main, "feature/**", "fix/**", "chore/**"]
  pull_request:
    branches: [main]
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
permissions:
  contents: read

jobs:
  backend:
    runs-on: ubuntu-latest
    # Delete `services:` if the project has no database. Swap the image for Postgres etc. as needed.
    services:
      mysql:
        image: mysql:8
        env:
          MYSQL_ROOT_PASSWORD: root
          MYSQL_DATABASE: app_test
        ports: ["3306:3306"]
        options: >-
          --health-cmd="mysqladmin ping" --health-interval=10s
          --health-timeout=5s --health-retries=5
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
      - run: pip install -r backend/requirements.txt
      - run: python -m pytest backend
        env:
          DB_HOST: 127.0.0.1
          DB_USER: root
          DB_PASSWORD: root
          DB_NAME: app_test

  frontend:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: frontend
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 20
          cache: npm
          cache-dependency-path: frontend/package-lock.json
      - run: npm ci
      - run: npx tsc --noEmit
      - run: npm run build
```
Folder names, versions, env var names and commands must match the real project. Fake values are fine only for
throwaway CI services, never real secrets.

## Automatic release (CD): a `release` job at the end of `ci.yml`
Stack independent. It needs the test jobs, so it only runs after they pass, and only on a push to `main`.
Add it under `jobs:` in the same `ci.yml` (list every test job in `needs`). It has its own `contents: write`
permission; the workflow default stays read-only.
```yaml
  release:
    needs: [backend, frontend]
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    permissions:
      contents: write
    steps:
      - uses: actions/checkout@v4
      - name: Release if VERSION is new
        env:
          GH_TOKEN: ${{ github.token }}
        run: |
          version="v$(cat VERSION)"
          if gh release view "$version" >/dev/null 2>&1; then
            echo "$version already released, nothing to do"
            exit 0
          fi
          awk -v h="## [${version#v}]" 'index($0, h) == 1 {f=1; next} substr($0, 1, 4) == "## [" {f=0} f' CHANGELOG.md > notes.md
          test -s notes.md || { echo "CHANGELOG has no entry for $version"; exit 1; }
          gh release create "$version" --target "$GITHUB_SHA" --title "$version" --notes-file notes.md
```
- Reads `VERSION`. If `vX.Y.Z` has no release yet, it creates the tag and the GitHub release with the notes from
  that version's `CHANGELOG.md` section. If it exists, nothing happens, so ordinary merges are safe.
- A failing test means no release (`needs`). An empty changelog section fails the job.
- Keep it in the same workflow. Tags created by `GITHUB_TOKEN` don't start other workflows.
- If the project ships build artifacts (a zip, a binary, a Docker image), add a build step and attach them
  (`gh release create ... dist/*`).

## Deploying (optional, project specific)
- Add a `deploy` job with `needs: release` that uses a GitHub **environment** (e.g. `production`) with required reviewers.
- Credentials come only from GitHub Secrets. Don't invent hosts or secrets: ask the user where it deploys and list the
  secrets they must add.

## Rules
- Workflows go in their own `chore/ci` branch and PR, before feature work starts.
- Never put secrets, tokens or real credentials in a workflow file. Use GitHub Secrets and name them in the README.
- Keep CI fast: cache dependencies, no needless jobs. Flaky tests get fixed, not retried.
- When a dependency, env var, service, or test/build command changes, update `ci.yml` in the same change.
- Recommend to the user (only they can set it): branch protection on `main` that requires the CI jobs and a pull request.
- Dependabot (`.github/dependabot.yml`) for the project's package managers and `github-actions` is a good addition once CI is green.
- This YAML is a template and has not been proven on your project. The first real run is the test; fix what fails.

# Git workflow: branch per feature, versioned, always checked

**Applies when:** starting, continuing, committing, pushing or releasing in any git project.
Works with `plan-first.md` (plan before editing), `code-quality.md` and `ci-cd.md`.

## Project setup (first phase of every new project)
Propose these in the first plan, create them only after approval:
1. `git init -b main`, a `.gitignore` for the stack, and a `README.md` with setup and run commands.
2. `VERSION` and `CHANGELOG.md` (see Versioning).
3. A smoke test and `.github/workflows/ci.yml` (see `ci-cd.md`), on its own `chore/ci` branch and PR.
4. A `docs/branches.md` listing the project's branches (see "Branch map").
5. Recommend to the user: branch protection on `main` requiring a pull request and passing CI (only they can set it in GitHub).

## Core rule
Each feature, module or area is developed on its **own branch**. Never develop directly on `main`.
`main` is always runnable.

### Branch names
| Prefix | Use |
|--------|-----|
| `feature/<name>` | A feature or module, e.g. `feature/purchasing` |
| `fix/<area>-<short-desc>` | A bug fix, e.g. `fix/sales-oversell` |
| `chore/<short-desc>` | Tooling, docs, dependencies, CI, releases, shared styles |

- Lowercase, dashes between words.
- Git can't hold both `feature/x` and `feature/x/anything`. Use a dash: `feature/purchasing-bulk-receive`.

### Branch map
Keep a table in the project's `docs/branches.md` mapping each module/area to its branch and its code paths:

| Module / area | Branch | Code paths |
|---------------|--------|------------|
| _example: Purchasing_ | `feature/purchasing` | `<backend path>`, `<frontend path>` |

The AI fills this in for a new project from its structure, and updates it when a module is added.

## Branch lifecycle
1. Start: `git switch main && git pull && git switch -c feature/<name>`
2. Commit small and often, using the commit format below.
3. Run the pre-push checklist, then bring the branch up to date: `git merge main` (or rebase) before the PR.
4. Merge into `main` through a pull request, only when the change works end to end and CI is green.
5. Delete the branch after merging, or keep a long-lived `feature/<name>` and merge `main` into it often. Pick one and stay consistent.

## Commit and push
When the user asks to commit and/or push:
1. `git branch --show-current`: confirm you are on the right branch (never `main`).
2. **Run the pre-push checklist. If any item fails, stop and report it. Do not push.**
3. `git status` and `git diff --stat`: check what will be committed. Stage specific paths (`git add <paths>`), not blindly `git add .`. Never stage secrets (`.env`, keys, credentials).
4. Commit with the message format below.
5. Push to the same-named branch: `git push -u origin <branch>` (plain `git push` afterwards).
6. Report the branch, commit hash, what was pushed, and the checklist results.

### Pre-push checklist (every push)
Update these as part of the same change, then verify. "Nothing needed" is valid, but it must be a deliberate check.

| # | Item | Update it when... | Verify |
|---|------|-------------------|--------|
| 1 | **README.md** | setup, commands, env vars, endpoints, modules or prerequisites changed | Every command in it still works |
| 2 | **.gitignore** | new generated files, build output, caches, logs, local config or secrets appeared | `git status` shows no junk or secrets |
| 3 | **Tests** | behavior changed: new/changed endpoint, model, validation, business rule | Tests added or adjusted; the full test command passes |
| 4 | **Build / type checks** | any code that has a build or type check changed | Build and type check pass |
| 5 | **CI workflow** | new dependency, env var, service, script, or changed test/build command | `ci.yml` runs the same commands as items 3-4 |
| 6 | **Env example** | a new setting was added to the local env file | `.env.example` lists it with a safe placeholder |
| 7 | **Schema / migrations** | a data model changed | Migration exists, schema docs/files match, migration tests pass |
| 8 | **Clean code & folder** | always | Follows `code-quality.md`: no dead code, debug prints, unused deps, leftover files |
| 9 | **docs/** | workflow, rules or conventions changed | Relevant docs and `CLAUDE.md` updated |
| 10 | **CHANGELOG** | any user-visible change | Entry under `[Unreleased]`; `VERSION` bumped only in a release PR |

Skip items that don't exist in the project (no database means no items 6-7). Don't invent them.

Notes:
- A bug fix needs a regression test that fails without the fix.
- Never weaken or delete a test to pass the checklist. If a test is wrong, say why and fix it.
- Tests never touch the dev database. Use a separate test database whose name ends in `_test`.
- After pushing, CI runs on GitHub. If it fails, fix it on the same branch with a new commit. Don't force-push.

### Commit message format
```
<scope>: <short imperative summary, max ~60 chars>

- What changed (one bullet per meaningful change)
- Why, if it is not obvious
- Watch out for: DB changes, new env vars, breaking API changes

Tested: <what was run/checked>
```
Example:
```
purchasing: add supplier filter and validate PO quantity

- Add supplier dropdown filter to the purchase orders table
- Reject quantity <= 0 on POST /api/purchases (returns 400)

Tested: created, received and deleted a PO in the UI; test suite and build pass
```
Rules:
- `<scope>` is the module or area (`purchasing`, `ci`, `docs`, `release`).
- Imperative mood ("add", "fix"), no trailing period.
- Be specific. No "update code", "fixes", "wip".
- One logical change per commit. If the diff mixes topics, split it.
- **Attribution lines:** follow the project's own rule. If none is stated, don't add `Co-Authored-By:` or "Generated with ..." lines.

### Push rules
- Push only when the user asks. Don't push on your own.
- Push only the current branch. Never push to `main`, never force-push, never delete remote branches.
- If the push is rejected (remote has newer commits), stop and tell the user.
- If no remote exists (`git remote -v` is empty), tell the user to add one: `git remote add origin <repo-url>`.

## Versioning
Part of setup, not an afterthought.
1. Root `VERSION` file containing `0.1.0`. It is the single source of truth. Other files that carry a version
   (e.g. `package.json`) are kept equal to it. Never hard-code the version in several places.
2. `CHANGELOG.md` in [Keep a Changelog](https://keepachangelog.com) style, with `## [Unreleased]` on top.
3. Never tag by hand. The first push to `main` with green CI releases `v0.1.0` automatically.

### Scheme: Semantic Versioning `MAJOR.MINOR.PATCH`
| Bump | When | Example |
|------|------|---------|
| PATCH | Bug fixes only, no behavior or API change | `0.1.0` -> `0.1.1` |
| MINOR | New feature or module, backwards compatible | `0.1.1` -> `0.2.0` |
| MAJOR | Breaking change (API shape, manual migration steps, removed feature) | `0.9.0` -> `1.0.0` |

- Stay on `0.x` until the first real production release, then `1.0.0`.
- Pre-releases use a suffix: `0.3.0-rc.1`.

### Changelog
- Add a line under `[Unreleased]` in the same commit as the change, grouped as `Added`, `Changed`, `Fixed`, `Removed`.
- One short line per change, written for the user, not a copy of the commit message.
- State breaking changes and required steps (new env var, migration) explicitly.

### Releases are automatic
When a commit lands on `main`, CI passes, and `VERSION` has no matching release yet, the pipeline creates the tag and
the GitHub release itself (the job is in `ci-cd.md`). Only when the user asks to release:
1. Branch `chore/release-x.y.z` from an up-to-date `main`.
2. Pick the bump, update `VERSION` (and any file that mirrors it).
3. Move `[Unreleased]` entries under `## [x.y.z] - YYYY-MM-DD` and leave an empty `[Unreleased]`.
4. Commit `chore: release vX.Y.Z`, push the branch, open a pull request.
5. When it is merged and CI is green on `main`, `vX.Y.Z` and its release appear automatically.

Rules:
- Merging without bumping `VERSION` releases nothing.
- Tags are `v`-prefixed and never moved or deleted. A bad release gets a new PATCH version.
- Feature branches never bump `VERSION`; only the release PR does. This avoids conflicts on the file.
- If unsure which bump applies, ask.

## Rules for Claude
- **Before touching code, run `git branch --show-current`.** If the task belongs to a module and the branch doesn't
  match, say so and switch to (or create) the right branch first. Don't silently work on the wrong one.
- If on `main`, never commit there. Create the branch.
- Keep a branch's changes inside its module. If a change must touch another module or a shared file, tell the user,
  and prefer a separate `chore/` branch.
- Never commit secrets, virtual environments or dependency folders (`.env`, `.venv/`, `node_modules/`).
- Never merge, force-push or delete branches without the user asking.
- When unsure which module a task belongs to, ask.
- No git repo yet? Propose the setup above in the plan. Don't run `git init` before approval.

## Conflict hotspots
Files that many branches touch: shared models/schema, shared services, the module registry or router, migration
folders (two branches adding a migration create two heads), shared stylesheets, lock files and `CHANGELOG.md`.
Keep edits inside your module's own block, keep changelog lines to one line, and merge `main` often.
List the project's actual hotspots in `docs/branches.md`.

## Database gotcha (projects with a database)
Branches usually share one dev database. Switching to a branch with a newer migration upgrades it, and switching back
leaves it upgraded.
- Prefer a separate database per long-lived branch in the local env file.
- Every model change needs a migration, and a test should fail when they disagree.
- Back up the dev database before running a branch with new migrations if its data matters.

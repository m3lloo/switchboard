# Code quality: clean, organized, no spaghetti

**Applies when:** writing, changing or reviewing any code, in any language or project.
Stack-specific structure rules live in separate files (e.g. `stack-flask-react.md`). Use the one that matches the project.

## Principles
- **Simple over clever.** Write the most obvious code that works. If it needs a long explanation, simplify it.
- **One job per function/component.** If you need "and" to describe it, split it. Aim for functions under ~30 lines
  and files under ~300 lines; past that, split by responsibility.
- **No duplication.** Third time you write the same thing, extract it. Don't extract earlier than that.
- **Flat, readable flow.** Use early returns instead of deep nesting (max ~3 levels). No tangled conditionals.
- **No dead code.** Delete unused functions, imports, variables, commented-out code and old experiments.
  Git keeps history, so don't leave it in the file.
- **No speculative features.** Build what was asked, nothing "we might need later".
- **Change only what the task needs.** Don't reformat or rewrite unrelated code in the same commit.
- **Follow the project's existing conventions** (structure, naming, formatter, linter) before applying your own taste.

## Comments: few and simple
- Default is **no comment**. Good names make most comments unnecessary.
- Comment only the *why* when it is not obvious (a business rule, a workaround, a library quirk). Never the *what*.
- One short line. No banners, no section dividers, no changelog comments, no author tags.
- Don't leave `TODO`/`FIXME` without a reason. Prefer fixing it now.
- Docstrings only on public modules/functions where the purpose isn't clear from the name, one line.

```python
# Bad: explains what the code already says
# loop through products and add stock
for p in products: ...

# Good: explains a non-obvious reason
# The database enforces foreign keys, so deleting a used product must return 409, not 500
```

## Naming
- Descriptive and consistent: `receive_purchase_order`, not `doit` or `handle2`.
- Use the language's convention (Python `snake_case`, TypeScript/Java `camelCase`, types and classes `PascalCase`,
  Go exported names capitalized). Match the file-naming convention already in the project.
- Booleans read as questions: `is_received`, `hasError`.
- No single-letter names except trivial loop indexes. No abbreviations nobody would guess.

## Architecture basics (any stack)
- **Separate layers.** Entry points (HTTP routes, CLI, UI handlers) only handle input and output. Business rules live
  in one place and are reused. Data access sits behind that. Lower layers never know about the layers above.
- **Validate at the edge** and return clear errors with the right status or exit code.
- **Config from the environment**, never hard-coded. No secrets in code. Keep `.env.example` current.
- **Money is a decimal type**, never float.
- **Every schema change ships with a migration**, and a test checks they agree.
- Don't swallow exceptions. Handle what you can, let the rest surface with context.

## Project folder stays clean
- Every file has a purpose and lives in the right folder.
- **Delete files that are no longer needed**: dead code, old copies (`app_old.py`, `*.bak`), scratch scripts,
  unused assets, and unused dependencies (remove them from the manifest too).
- Never commit generated or local files: caches, build output, virtual environments, `node_modules/`, logs, `.env`.
  They belong in `.gitignore`.
- Temporary or experimental files go in a scratch location outside the repo, not the project root.
- No duplicate docs. Update the existing doc instead of adding a near-copy.

## Review yourself before finishing
1. Could a new developer follow this code without asking you? If not, simplify the code (not by adding comments).
2. Any leftover debug print/log, unused import, or commented-out block? Remove it.
3. Any function or file that grew too big or does two jobs? Split it.
4. Any file that shouldn't exist anymore? Delete it.
5. Do tests and the linter/formatter (if the project has them) pass?

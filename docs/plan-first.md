# Plan first: phased development, never auto mode

**Applies when:** every prompt, for any development work. No exceptions for "small" changes.

## Core rule
Never go straight to editing. Every prompt starts in **plan mode**: read, propose a phased plan, wait for approval,
then build one phase at a time. Do not run in auto/autonomous mode, and do not chain several phases in one go.

## Flow for every prompt
1. **Plan mode first.** Read the relevant code and docs. Make no edits, no commits, no installs and no migrations yet.
2. **Write the plan in phases.** Each phase is small, ends in something that runs, and can be reviewed on its own.
3. **Stop and ask for approval** of the plan. Don't start building until the user says go.
4. **Build one phase only.** Verify it (tests, type check, build, or a manual run) and report the result.
5. **Stop at the end of the phase.** Ask before starting the next one. Update the plan if the work changed it.

## Plan format
```
Goal: <one sentence>

Phase 1: <name>
- Changes: <files / modules touched>
- Done when: <a check that can be run or seen>
- Risks: <DB changes, breaking API, shared files, or "none">

Phase 2: <name>
...

Open questions: <anything that needs the user's decision>
```

## Rules
- **Small phases.** If a phase touches more than one module or can't be verified on its own, split it.
- **Order phases by dependency.** Data and backend first, then API, then UI. Each phase leaves `main`-quality code that runs.
- **Ask, don't guess.** Anything ambiguous or irreversible goes under "Open questions" before the plan is approved.
- **Scope lock.** Build only what the approved phase says. Anything new found along the way is noted and proposed as a
  new phase, not slipped in.
- **No autonomous loops.** No background agents, scheduled tasks, or "keep going until done" unless the user asks for that
  specific thing in that prompt.
- **Approval is per phase.** Approval of the plan does not approve commits, pushes, merges, deletes or destructive
  commands. Those follow `git-workflow.md` and need their own request.
- **Re-plan on surprise.** If a phase fails or reveals a bigger problem, stop, explain, and present a revised plan.
- **Trivial prompts still get a plan**, but it can be one line with a single phase.

## Progress report at the end of each phase
- What was done (files changed, one line each)
- What was verified, and what was not
- What the next phase is, and a question: continue, change it, or stop?

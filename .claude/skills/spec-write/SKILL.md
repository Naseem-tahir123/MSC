---
name: spec-write
description: Write a new spec (requirements.md, design.md, tasks.md) in .claude/specs from the SRS (docs/SRS.pdf) and the existing codebase, and register it in the spec index. Use when the user asks to spec, plan or write requirements for a new module or feature (e.g. later-phase volunteers, counselling requests, resources, feedback, alumni).
argument-hint: "[feature or module name]"
---

# spec-write: author a new spec

## 1. Gather context
1. Read `.claude/CLAUDE.md`, `.claude/specs/README.md` and the three files in `.claude/specs/_template/`.
2. Extract the SRS text: `pdftotext -layout docs/SRS.pdf <scratchpad>/srs.txt` (keep it out of the
   repo). Find every section, requirement ID and acceptance criterion relevant to `$ARGUMENTS`
   (§5 BR, §6 roles, §7 FR, §8 workflows, §11 data, §12 API, §13 UI, §14 security, §15 tests,
   §16 priority, §19.4 open questions).
3. Read at least one existing spec (e.g. `05-dues-ledger`) to match depth and style, and the code
   of the modules this feature touches (models, `services.py`) so the design reuses what exists.

## 2. Write the spec
Create `.claude/specs/<nn>-<kebab-name>/` with the next free number:
- **requirements.md**: purpose (link BR-ids), SRS refs, user stories, an FR table with
  priorities (Must/Should/Phase n), numbered acceptance criteria (Given/When/Then, testable,
  with status codes), permissions (codes, not role names), privacy/security, out of scope,
  open questions marked **⚠ TO CONFIRM**.
- **design.md**: models (fields, types, constraints, indexes), service functions (the only
  cross-module API), endpoints with permissions, Celery jobs with schedule and idempotency,
  frontend routes/screens, cross-module calls, testing strategy.
- **tasks.md**: ordered `- [ ]` tasks, each one coherent commit and each naming its test or
  check; backend first, then frontend, then wrap-up.

Rules:
- Keep SRS IDs verbatim; invent new IDs only as `<AREA>-nn` continuing the sequence.
- Never contradict an existing spec silently. If you must change one, list it under Open
  questions and tell the user.
- Where the SRS is silent, choose the simplest option consistent with `.claude/CLAUDE.md`
  and mark it ⚠ TO CONFIRM.

## 3. Register and commit
1. Add a row to the table in `.claude/specs/README.md` (refs, dependencies, status `todo`,
   branch `spec/<nn>-<name>`).
2. Commit on the current branch (normally `development`) with one concise commit:
   `Add spec <nn>: <name>`. **No Co-Authored-By or any AI attribution.**
3. Summarize to the user: scope, key decisions, and the ⚠ items that need answers.

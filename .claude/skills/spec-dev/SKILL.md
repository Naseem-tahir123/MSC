---
name: spec-dev
description: Implement one spec from .claude/specs on its own branch cut from development, task by task, with one concise commit per task and no AI attribution, then open a PR into development. Use when the user asks to build, implement, start or continue a spec (e.g. "/spec-dev 03", "continue the membership spec").
argument-hint: "[spec number or name, e.g. 03 or org-rbac]"
---

# spec-dev: implement a spec

You are implementing **one** spec from `.claude/specs/`. Follow these steps in order. The spec
is the contract: build exactly what it says.

## 1. Pick the spec
1. Read `.claude/specs/README.md`.
2. If `$ARGUMENTS` names a spec (number or name), use it. Otherwise pick the lowest-numbered spec
   with status `todo` or `in-progress` whose dependencies are all `done`/`in-review`.
3. If its dependencies are not `done` or `in-review`, stop and tell the user which ones block it.
4. Read the spec's `requirements.md`, `design.md` and `tasks.md` in full, and `.claude/CLAUDE.md`.
5. Items marked **⚠ TO CONFIRM**: build the stated default and keep it in seed data or
   settings. Do not ask about them unless a task cannot proceed.

## 2. Set up the branch
```bash
git status --porcelain            # must be empty; if not, stop and ask
git fetch origin 2>/dev/null || true
git show-ref --verify --quiet refs/heads/development || git branch development main
git checkout development
git pull --ff-only origin development 2>/dev/null || true
```
- Branch name: `spec/<nn>-<name>` (exactly as in the README table).
- If that branch already exists (resuming), `git checkout` it and `git merge --ff-only` is
  **not** attempted; just continue from the first unchecked task.
- Otherwise `git checkout -b spec/<nn>-<name>`, set the spec's status to `in-progress` in the
  README, and commit: `Start spec <nn>-<name>`.

## 3. Work through tasks.md, one task = one commit
For each unchecked `- [ ]` task, in order:
1. Implement it, following `design.md` and the rules in `.claude/CLAUDE.md` (services
   boundary, permission codes, paisa, append-only tables, envelope/problem details).
2. Write the test(s) the task names. Cover the acceptance criteria it references.
3. Run the checks for what you touched (Postgres/Redis must be up: `docker compose up -d db redis`):
   - Backend (from `backend/`): `uv run ruff check . && uv run ruff format --check . && uv run mypy . && uv run python manage.py makemigrations --check --dry-run && uv run pytest`
   - Frontend (from `frontend/`): `npm run lint && npm run typecheck && npm run build` (+ `npm test` once it exists)
4. Fix failures. Never skip, xfail or delete a test to get green.
5. Tick the task (`- [x]`) in `tasks.md`.
6. Commit **only that task's changes plus the tick**:
   ```bash
   git add <specific paths>
   git commit -m "<Imperative summary, ≤ 72 chars>"
   ```
   Commit message rules:
   - Imperative mood, capitalized, no trailing period, ≤ 72 chars: `Add payment claim verification`.
   - Optional body after a blank line: 1–3 short lines on *why*, only if non-obvious.
   - **Never** add `Co-Authored-By:`, `Generated with Claude Code`, emoji signatures or any AI
     attribution. Not in commits, not in PR titles or bodies.
   - No spec/task numbers in the subject unless they help; the branch already carries them.
   - Never commit `.env`, secrets, `node_modules`, `.venv` or build output.
   - Never use `--no-verify`, `--amend` on pushed commits, or force-push.

If a task is too big for one coherent commit, split it into sub-tasks in `tasks.md` first (its
own commit: `Split task N in spec <nn>`), then continue.

## 4. When the spec is wrong
If you hit a contradiction, a missing decision or an impossible requirement:
- Stop and explain it to the user with a recommended fix.
- After they agree, update the spec files in a separate commit `Update spec <nn>: <what>`,
  then continue.
- Do not silently diverge from the spec, and do not expand scope.

## 5. Finish
1. Run the full backend and frontend check suites. All must pass.
2. Set the spec's status to `in-review` in `.claude/specs/README.md`; commit `Finish spec <nn>-<name>`.
3. Push: `git push -u origin spec/<nn>-<name>`.
4. Open a PR **into `development`**:
   - If `gh` is available: `gh pr create --base development --head spec/<nn>-<name> --title "<Spec nn: Name>" --body-file -`
     with a body listing: summary (2–4 bullets), requirements covered (IDs), how it was tested,
     and open ⚠ items. **No AI attribution line.**
   - If `gh` is not installed, print the compare URL
     `https://github.com/<owner>/<repo>/compare/development...spec/<nn>-<name>?expand=1`
     (owner/repo from `git remote get-url origin`) and the PR body text for the user to paste.
5. Never merge the PR yourself. After the user merges it, the status becomes `done` (done on
   `development` in a commit `Mark spec <nn> done`, when asked).
6. Report to the user: tasks completed, commits made, test results, PR link, and any ⚠ items
   still open.

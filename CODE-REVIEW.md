---
type: quality-gate
title: Code Review
description: Structured post-phase code review prompt for motion-video-skills.
timestamp: 2026-12-02T13:39:29Z
---

# Code Review: motion-video-skills

Use this prompt for a structured review after each development phase. Give the reviewer the files the phase changed, and this document guides the review.

---

## How to Use

1. Finish a phase (or a meaningful piece of work) from [CORE-INSTRUCTIONS.md](CORE-INSTRUCTIONS.md) section 4.
2. Give the reviewer:
   - This file (`CODE-REVIEW.md`)
   - The list of files created or changed
   - The phase number and scope
3. The reviewer runs every section below in order and writes one structured report.

**Reviewer input format:**

```text
Phase: [number], [name]
Files: [list of file paths created or changed]
```

**To make the file list:**

- `git diff --name-only main` (on a feature branch)
- `git diff --name-only HEAD~N` (N = the number of commits in the phase)
- `git diff --stat` for a summary with line counts

---

## 1. Standards Compliance

Review every file against [CONVENTIONS.md](CONVENTIONS.md). Check each item. Do not skip one.

### Python

- [ ] Standard library only; no new third-party import
- [ ] Works on Python 3.9; starts with `from __future__ import annotations`
- [ ] New and changed function signatures have type hints
- [ ] The script docstring says what it does and gives examples
- [ ] Options are parsed with `argparse` using the docstring; a fixed-path script that reads `sys.argv` prints its docstring when the paths are missing
- [ ] `subprocess.run` gets a list of arguments; no `shell=True`
- [ ] ffmpeg and ffprobe calls use `-v error`; new ffmpeg calls also use `-nostdin`
- [ ] Shared helpers sit in a `_`-prefixed file, and existing helpers are reused
- [ ] `_audio.require(tool)` runs before a required tool is called
- [ ] Paths use `pathlib.Path`
- [ ] `ruff check .` passes

### Bash

- [ ] `#!/usr/bin/env bash` and `set -uo pipefail` at the top
- [ ] Shared paths come from `_env.sh`, sourced with a shellcheck `source=` comment
- [ ] `shellcheck -x` passes
- [ ] No `sudo`; user tools go into `~/.motion-video`

### Naming

- [ ] Scripts: `snake_case.py` or `snake_case.sh`, with the feature prefix where one exists
- [ ] Shared helpers start with `_`
- [ ] Skill folders are kebab-case, and each front matter `name` matches its folder
- [ ] Commands are `kebab-case.md`
- [ ] Template folders are kebab-case
- [ ] Python: `snake_case` functions and variables, `UPPER_SNAKE_CASE` constants, `PascalCase` classes
- [ ] Env vars use the `MV_` or `MOTION_VIDEO_` prefix, unless another tool reads them

### Errors and Output

- [ ] Expected failures stop with `sys.exit("...")` that names the problem and the fix
- [ ] No traceback for a missing file, a missing tool or bad input
- [ ] Output is plain text and says what was written and where
- [ ] Scripts that run in the background print with `flush=True`
- [ ] No logging library

### Data and Files

- [ ] No database; state lives in files in the project folder
- [ ] JSON is written with `indent=2` and a trailing newline
- [ ] Files that another process reads are written to a temp file and renamed; shared writers lock with `fcntl`
- [ ] Renders go to `renders/`, sources to `assets/incoming/`, used media to `assets/`
- [ ] No render the person is watching is overwritten

### Git

- [ ] The branch is `feat/`, `fix/` or `docs/` plus a short name
- [ ] The pull request title is a Conventional Commit, with the right type for the release it should cause
- [ ] The pull request holds one idea
- [ ] Nothing was pushed to `main`; no shared branch was force-pushed
- [ ] No render output, scratch file or env file is committed

---

## 2. Architecture Alignment

Compare the files against the architecture in [PROJECT.md](PROJECT.md).

- [ ] Files sit in the right folder per the architecture tree
- [ ] No new folder or pattern without a stated reason
- [ ] Only `motion-video/` holds files that ship to users
- [ ] Skills reach scripts through `<base dir>/../../scripts`; commands through `${CLAUDE_PLUGIN_ROOT}/scripts`
- [ ] No script copies logic that a `_` helper or another script already has
- [ ] A new skill, command or script appears in the README tables
- [ ] `PROJECT.md` is updated if the architecture changed

---

## 3. Security Audit

Check against the security rules in [CONVENTIONS.md](CONVENTIONS.md).

- [ ] No API key, token or credential is logged or committed
- [ ] A local server binds to `127.0.0.1` only, rejects writes without the page header, and serves nothing outside the project folder
- [ ] Downloads come only from npm, PyPI, jsDelivr, Google Fonts, GitHub releases, the Internet Archive, the NASA Image and Video Library, or files linked from Openverse results for the approved libraries after the license check, and each new one records its source and license
- [ ] No script downloads from Envato or another paid stock site
- [ ] Every path from a person or a page is validated before it is read or written
- [ ] No absolute or home-folder path appears in a shipped file

---

## 4. Domain Review: Skills and Commands

Skip this section if the phase changed no skill or command.

- [ ] Front matter has `name` and `description`; the description says when to use the skill, in 1024 characters or fewer
- [ ] Instructions are plain, numbered steps; long material sits in `references/`
- [ ] Every script, file and skill the text names exists
- [ ] Examples are fictional; no client names, logos, photos, footage or audio
- [ ] Prose is plain; `no-ai-slop` was run on new text when installed
- [ ] `python3 scripts/validate.py` passes
- [ ] `npx --yes markdownlint-cli2@0.17.2 "**/*.md"` passes

---

## 5. Domain Review: Compositions and Templates

Skip this section if the phase changed no composition, template or composition generator.

- [ ] The composition follows the HyperFrames rules and step 7 of `motion-video/skills/motion-video/SKILL.md`
- [ ] `npx hyperframes lint` reports 0 errors, and each remaining warning has a stated reason
- [ ] Each template renders without edits and has `index.html`, `meta.json` and `TEMPLATE.md`
- [ ] Template audio is generated or rights-free
- [ ] Third-party media comes only from the project's files, Envato items licensed to the project, or the approved public-domain sources, and each file has a credit line in `NOTES.md`
- [ ] A draft render was made, and its contact sheet was read

---

## 5b. Domain Review: House Style

Skip this section if the phase changed no template, composition generator or on-screen text.

- [ ] The design follows `house-style.md`, or a brand kit or rebuilt product UI explains the difference
- [ ] Templates use the bundled Allo copy, and `scripts/validate.py` confirms it matches `motion-video/fonts/`
- [ ] Templates and generators use weights 400 and 700 only; a brand-controlled weight sits in a theme key
- [ ] No em dash appears in on-screen text, script defaults or examples
- [ ] `style_check.py` passes on both templates

---

## 6. Infrastructure Review: Dependencies, Releases and CI

Skip this section if no manifest, workflow, config or bundled third-party file changed.

- [ ] No hand edit to `version.txt`, a `plugin.json` version or `CHANGELOG.md`
- [ ] CI tool versions are pinned
- [ ] Runtime dependencies install through `setup.sh` and are checked by `doctor.sh`
- [ ] A bundled third-party file allows redistribution, and its license is committed next to it
- [ ] `marketplace.json` and `plugin.json` still pass `scripts/validate.py`

---

## 7. Test Coverage Review

Skip this section if no tests were written or changed.

- [ ] Tests use stdlib `unittest` in `tests/test_<script>.py`
- [ ] `python3 -m unittest discover -s tests` passes
- [ ] Tests cover pure functions with small inline data; no committed test media over 1 MB
- [ ] CI runs the tests

---

## 8. Code Quality

General checks beyond the project rules.

### Completeness

- [ ] No placeholder code (`TODO`, `pass`, `...`)
- [ ] Every function is complete
- [ ] Edge cases are handled, or written down as out of scope
- [ ] Every script has a working `--help`
- [ ] `PROJECT-LOG.md` says how each change a person can see was verified, or logs it as unverified

### Readability

- [ ] Functions do one job
- [ ] Nesting stays at 3 levels or fewer where possible
- [ ] Names are clear and have one meaning
- [ ] No dead code, commented-out code or unused imports

### Performance

- [ ] Long media is not read fully into memory when a stream or a seek works
- [ ] ffmpeg is called once per job where one call can do it, not once per frame
- [ ] Renders are draft quality during iteration; delivery quality is for the final render only

### Consistency

- [ ] Patterns match the existing scripts and skills
- [ ] Error messages and output lines match the existing style

---

## 9. Report Format

After you finish all sections that apply, write the review in this exact format:

```text
# Code Review: Phase [N], [Name]

**Date:** YYYY-MM-DD
**Files reviewed:** [count]

## Verdict: [PASS | PASS WITH NOTES | NEEDS CHANGES]

## Summary
[2–3 sentences on the quality and any patterns]

## Findings

### Critical (must fix before proceeding)
- [ ] [file:line]: The problem and why it matters

### Important (should fix, not blocking)
- [ ] [file:line]: The problem and the fix

### Minor (nice to have)
- [ ] [file:line]: The problem and a suggestion

### Positive
- What was done well

## Checklist Results
| Section | Result | Notes |
|---------|--------|-------|
| Standards Compliance | PASS/FAIL | ... |
| Architecture Alignment | PASS/FAIL | ... |
| Security Audit | PASS/FAIL | ... |
| Skills and Commands | PASS/FAIL/N/A | ... |
| Compositions and Templates | PASS/FAIL/N/A | ... |
| House Style | PASS/FAIL/N/A | ... |
| Infrastructure | PASS/FAIL/N/A | ... |
| Test Coverage | PASS/FAIL/N/A | ... |
| Code Quality | PASS/FAIL | ... |

## Next Steps
- Ordered actions from the findings (if any)
```

---

## 10. Severity Definitions

| Level | Meaning | Action |
| --- | --- | --- |
| **Critical** | A security hole, data loss risk, crash, broken skill or render, or a rule break that will spread across phases | Fix before the next phase |
| **Important** | A weak pattern, a missing edge case, an inconsistency with the conventions or a maintenance concern | Fix soon; may wait briefly if logged |
| **Minor** | Style, naming or an optional optimization | Fix if convenient; does not block |
| **Positive** | Work that shows the project standards well | None; noted to reinforce the pattern |

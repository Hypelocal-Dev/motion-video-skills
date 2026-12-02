---
type: session-protocol
title: Core Instructions
description: Session protocol, workflow rules and phased roadmap for motion-video-skills.
timestamp: 2026-12-02T13:41:52Z
---

# Core Instructions: motion-video-skills Development

This file is the **primary entry point** for any AI-assisted development session on this project. Read it first, and follow it exactly.

---

## 1. Context Loading

Before you write any code, load project context in this order:

1. **This file** (`CORE-INSTRUCTIONS.md`): workflow rules and session protocol
2. **[PROJECT.md](PROJECT.md)**: architecture, stack, decisions and current state
3. **[PROJECT-LOG.md](PROJECT-LOG.md)**: what was built, what changed and where things stopped
4. **[CONVENTIONS.md](CONVENTIONS.md)**: coding standards, patterns and generation rules

Do not skip a file. When two files conflict, the earlier file in this list wins.

---

## 2. Session Protocol

Every development session follows this loop:

ORIENT → PLAN → BUILD → VERIFY → LOG

### Orient

- Read the last entry in `PROJECT-LOG.md`. That is your starting point.
- Read `PROJECT.md` to confirm the current architecture and next steps.
- Run `git status` and `git log --oneline -5`, and check for open pull requests with `gh pr list`.
- Find what is complete and what remains.

### Plan

- State the goal for this session before you write code.
- Break the goal into concrete, ordered tasks.
- If the goal is not clear, ask. Do not guess.

### Build

- Do one task at a time.
- Follow every rule in [CONVENTIONS.md](CONVENTIONS.md).
- Look for an existing pattern in the scripts and skills before you make a new one.
- Leave no placeholder code (`TODO`, `pass`, `...`). Finish every function.

### Verify

- Run `python3 scripts/validate.py`, ruff, shellcheck and markdownlint. The commands are in Run & Verify in [PROJECT.md](PROJECT.md).
- Run the unit tests when `tests/` exists. If the area you changed has no tests, write that down as a follow-up.
- For a change a person can see (a render, a skill's behavior, the editor page, script output), walk the matching smoke path in Run & Verify. Read the contact sheet or the page yourself. If you can't run it, log the change as unverified.
- Review your output against [CONVENTIONS.md](CONVENTIONS.md) before you call a task done.
- At the end of a phase, run the [CODE-REVIEW.md](CODE-REVIEW.md) prompt on every file the phase changed.

### Log

- Update [PROJECT-LOG.md](PROJECT-LOG.md) at the end of the session, or when you reach a milestone.
- Update [PROJECT.md](PROJECT.md) if the architecture, decisions, next steps, known limitations or run steps changed.
- Update the `timestamp` front matter of every framework file you changed (ISO 8601, UTC). A stale timestamp is how a later session detects drift.
- **Log hygiene:** keep only the **last 5 entries** in `PROJECT-LOG.md`. When a new entry makes 6, move the oldest to `PROJECT-LOG-ARCHIVE.md`. Create that file if needed, with the same front matter as `PROJECT-LOG.md` but `type: dev-log-archive`.

**Handoff format for each log entry:**

```text
## YYYY-MM-DD

### Completed
- What was built or changed (bullet list)
- Note what is now runnable or testable, and how it was verified

### Next Steps
- What should be done in the next session (ordered)

### Decisions (if any)
- [Decision]: [Rationale]

### Blockers (if any)
- Anything preventing progress
```

### When Things Go Wrong

- **Code review fails:** Fix every Critical finding before you go on. Log the review result and the fixes. Do not start the next phase until no Critical items remain.
- **Blocker found:** Stop building. Log the blocker in `PROJECT-LOG.md`. Update `PROJECT.md` if it affects the architecture. Ask Trent for direction.
- **Architecture change needed:** Propose the change to Trent. If he approves, update `PROJECT.md` and `CONVENTIONS.md` first, then continue. Log the change and its reason as a Decision.
- **CI fails on a pull request:** Read the failed job's log, fix the cause on the same branch, and push. Do not skip or disable a check.
- **Session ends mid-task:** Log the partial progress with a clear starting point in Next Steps. Never leave work in an unclear state.

---

## 3. File Responsibilities

| File | Purpose | When to Update |
| --- | --- | --- |
| `CORE-INSTRUCTIONS.md` | Session protocol and workflow rules | Only when the workflow itself changes |
| [CODE-REVIEW.md](CODE-REVIEW.md) | Structured code review prompt | Only when the review criteria or process change |
| [PROJECT.md](PROJECT.md) | Architecture, stack, run and verify steps, state, decisions, known limitations | When any of those change |
| [PROJECT-LOG.md](PROJECT-LOG.md) | Chronological development log | Every session or milestone |
| [CONVENTIONS.md](CONVENTIONS.md) | Coding standards and generation rules | When coding patterns or conventions change |
| `CLAUDE.md` | Pointer that Claude Code loads on its own; routes here | Never; regenerate only if the tooling changes |

---

## 4. Development Priorities

Build in this order. Finish most of a phase before you start the next. If a later phase shows a gap in an earlier one, fix the earlier phase first, log the change, then continue. Do not let debt build up across phases.

### Phase 1: Foundation

- [x] Add the AI Development Framework files
- [x] Point the README, `SECURITY.md`, `plugin.json` and the local git remote at `Hypelocal-Dev/motion-video-skills`
- [x] Update the marketplace and plugin descriptions to cover footage editing (tutorials, clips, event highlights)
- [x] Add `clips_track.py` to the README scripts table
- [x] Code review via [CODE-REVIEW.md](CODE-REVIEW.md)

### Phase 2: House Style

- [x] Write the house-style rules file, with the scope order: brand kit first, rebuilt client UI second, house style last
- [x] Link the rules from the skills that design on screen: `motion-video`, `tutorial-edit` and `clips`
- [x] Bundle Allo (`AlloVariableFriendly.woff2` and its OFL license) and make it the default face in the templates and the tutorial and clips themes
- [x] Add a style check script and run it from the `video-qa` loop
- [x] Render both templates, one tutorial and one event clip in Allo, and read their contact sheets
- [x] Add the house-style rules to [CONVENTIONS.md](CONVENTIONS.md) and [CODE-REVIEW.md](CODE-REVIEW.md)
- [x] Code review via [CODE-REVIEW.md](CODE-REVIEW.md)

### Phase 3: Asset Sources

- [x] Add public-domain image search to `archive_media.py`: 7 approved libraries through Openverse, CC0 and Public Domain Mark only
- [x] Add NASA images and video to `archive_media.py`, with a credit check for non-NASA parties
- [x] Make `get` refuse any file outside the approved libraries or licenses, and write a credit line for each file
- [x] Teach the skills the asset scan for b-roll and assets: the project's own files, Envato through its search connector, then the public-domain libraries
- [x] Add the approved sources to [CONVENTIONS.md](CONVENTIONS.md), [CODE-REVIEW.md](CODE-REVIEW.md) and `SECURITY.md`
- [x] Search and fetch one file from each source into a scratch project, and confirm that a file outside the rules is refused
- [x] Code review via [CODE-REVIEW.md](CODE-REVIEW.md)

### Phase 4: Editor Restyle

- [ ] Restyle `edit_video.html` under the house style: Allo, 2 weights, 4 sizes or fewer, tabular figures in place of monospace, fewer borders, no pills
- [ ] Walk the editor smoke path at desktop and tablet widths
- [ ] Code review via [CODE-REVIEW.md](CODE-REVIEW.md)

### Phase 5: Release Automation

- [ ] Trent (as org admin) allows GitHub Actions to create and approve pull requests in Hypelocal-Dev
- [ ] Confirm that the next `feat:` merge opens a release pull request on its own, and that CI runs on it
- [ ] Update the release section of `CONTRIBUTING.md` to match
- [ ] Code review via [CODE-REVIEW.md](CODE-REVIEW.md)

### Phase 6: Testing and Hardening

- [ ] Add `tests/` with `unittest` tests for pure helpers: caption paging, tutorial time maps and the style-check rules
- [ ] Add a CI step that runs `python3 -m unittest discover -s tests`
- [ ] Code review via [CODE-REVIEW.md](CODE-REVIEW.md)

---

## 5. Rules for AI Assistants

1. **Do not invent files.** Reference only files that exist. Search before you import or link.
2. **Do not repeat yourself.** If a pattern exists in the codebase, reuse it.
3. **Do not over-engineer.** Build what is needed now. Add no speculative abstractions.
4. **Do not skip the log.** Every session ends with a `PROJECT-LOG.md` update.
5. **Do not ignore errors.** If something fails, fix it or write it down. Never move on silently.
6. **Ask when uncertain.** A question costs less than a wrong assumption.
7. **One concern at a time.** Finish the current task before you start the next.
8. **Keep PROJECT.md current.** Update it when you change the architecture, make a decision or finish a milestone.
9. **Log framework changes.** If you change `CORE-INSTRUCTIONS.md`, `CODE-REVIEW.md` or `CONVENTIONS.md`, note the change and its reason in `PROJECT-LOG.md`.
10. **Do not edit versions or the changelog.** release-please owns `version.txt`, the `plugin.json` version and `CHANGELOG.md`.
11. **Do not merge pull requests.** Open them and get CI green. Trent merges.

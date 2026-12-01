---
type: dev-log
title: Project Log
description: Chronological development log for motion-video-skills.
timestamp: 2026-12-01T19:54:30Z
---

# Project Log

Development notes for motion-video-skills. The newest entry is first. Keep 5 entries at most. Older entries move to `PROJECT-LOG-ARCHIVE.md`.

---

## 2026-12-01

### Completed

- Added the AI Development Framework: [CONVENTIONS.md](CONVENTIONS.md), [CORE-INSTRUCTIONS.md](CORE-INSTRUCTIONS.md), [PROJECT.md](PROJECT.md), this log, [CODE-REVIEW.md](CODE-REVIEW.md) and `CLAUDE.md`.
- Assessed the existing codebase at v0.11.0: 110 tracked files, 1 plugin, 11 skills, 6 commands, 2 templates, 24 Python and 7 Bash scripts. CI passed on `main` (2026-11-26). No pull requests or issues were open.
- Wrote the framework to match the existing conventions: `CONTRIBUTING.md` (branches, Conventional Commits titles, squash merges, one idea per pull request), `.editorconfig`, ruff (py39, line 120), shellcheck, markdownlint, and the skill and template rules.
- Pointed the README, `SECURITY.md`, `plugin.json` and the local git remote at `Hypelocal-Dev/motion-video-skills`.
- Rewrote the marketplace and plugin descriptions and the README intro to cover footage editing.
- Corrected `SECURITY.md`: it named one download source, and the scripts use six.
- Added `clips_track.py` to the README scripts table.
- Verified with `scripts/validate.py`, markdownlint (37 files, 0 errors) and a JSON parse of both manifests. No product behavior changed, so no smoke path was walked.
- Phase 1 code review: PASS WITH NOTES. 0 Critical, 0 Important, 3 Minor: this pull request holds two ideas (framework and links), 9 scripts call ffmpeg without `-nostdin`, and old `CHANGELOG.md` links still say `tjdotwal`. All 3 were accepted and logged.

### Next Steps

1. Phase 2: write the house-style rules file, with the scope order.
2. Phase 2: bundle Allo and make it the default face in the templates, tutorials and clips.
3. Phase 2: add the style check and run it from `video-qa`.
4. Phase 2: render both templates, one tutorial and one event clip in Allo, and read the contact sheets.
5. Phase 2: run the code review.

### Decisions

- Commit the framework files at the repo root: they hold no secrets, and only `motion-video/` ships to users.
- Scope two conventions to match the existing code: `-nostdin` is required on new ffmpeg calls only, and fixed-path scripts may read `sys.argv`.
- Use a 5-phase roadmap: Foundation, House Style, Editor Restyle, Release Automation, Testing and Hardening.
- Fix release pull requests with the Hypelocal-Dev org setting, not a token: no secret or app to maintain.
- Add stdlib `unittest` tests in Phase 5: no new dependency.
- Set markdownlint's MD025 to ignore the front matter `title`: every framework file has both a `title` field and an H1.

### Blockers

- Phase 4 needs a Hypelocal-Dev org admin to allow GitHub Actions to create and approve pull requests.

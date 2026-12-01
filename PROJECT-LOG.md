---
type: dev-log
title: Project Log
description: Chronological development log for motion-video-skills.
timestamp: 2026-12-01T20:06:06Z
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

- Phase 2: wrote `motion-video/skills/motion-video/references/house-style.md` and linked it from the `motion-video`, `tutorial-edit`, `clips` and `video-qa` skills.
- Phase 2: bundled Allo 1.1.1 (`AlloVariableFriendly.woff2`, SHA256 checked against its release) with its OFL license in `motion-video/fonts/` and both templates.
- Phase 2: switched both templates from Plus Jakarta Sans (Google Fonts) to Allo with weights 400 and 700, and balanced the square template's headline wraps.
- Phase 2: switched the clips and tutorial defaults to Allo with weights 400 and 700. Clips read the heading weight from a new theme key, `bold`.
- Phase 2: fixed a crash. The clips event layout read the `deep` color, which the default theme didn't have.
- Phase 2: added `style_check.py`, a CI step that runs it on both templates, and `validate.py` checks for font copies and font licenses.
- Phase 2 verified: both templates linted and draft-rendered; contact sheets compared before and after; loop seam 61.6 dB; loudness -12.0 and -12.5 LUFS. A generated event clip and a generated tutorial built, rendered, passed the style check and were read frame by frame.
- Phase 2 code review: PASS WITH NOTES. 0 Critical, 0 Important, 3 Minor, all fixed: stale font copies weren't refreshed, Allo's source wasn't recorded, and `CODE-REVIEW.md` held em dashes from the framework template.

### Next Steps

1. Phase 3: restyle `edit_video.html` under the house style.
2. Phase 3: walk the editor smoke path at desktop and tablet widths.
3. Phase 3: run the code review.
4. Phase 4: Trent allows GitHub Actions to create pull requests in Hypelocal-Dev.

### Decisions

- Commit the framework files at the repo root: they hold no secrets, and only `motion-video/` ships to users.
- Scope two conventions to match the existing code: `-nostdin` is required on new ffmpeg calls only, and fixed-path scripts may read `sys.argv`.
- Use a 5-phase roadmap: Foundation, House Style, Editor Restyle, Release Automation, Testing and Hardening.
- Fix release pull requests with the Hypelocal-Dev org setting, not a token: no secret or app to maintain.
- Add stdlib `unittest` tests in Phase 5: no new dependency.
- Make Allo the house face and bundle it: screen-tuned, open license, and renders need no network for it.
- Fail the style check only on banned fonts, weights and em dashes. Report sizes, colors, borders and pills, because they depend on context.
- Framework change: added House Style sections to [CONVENTIONS.md](CONVENTIONS.md) and [CODE-REVIEW.md](CODE-REVIEW.md), and removed the em dashes from the review report template.
- Set markdownlint's MD025 to ignore the front matter `title`: every framework file has both a `title` field and an H1.

### Blockers

- Phase 4 needs a Hypelocal-Dev org admin to allow GitHub Actions to create and approve pull requests.

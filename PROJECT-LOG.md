---
type: dev-log
title: Project Log
description: Chronological development log for motion-video-skills.
timestamp: 2026-12-22T16:46:56Z
---

# Project Log

Development notes for motion-video-skills. The newest entry is first. Keep 5 entries at most. Older entries move to `PROJECT-LOG-ARCHIVE.md`.

---

## 2026-12-22

### Completed

- Released v0.13.0 (pull request #36, opened by hand from release-please's branch). The post-merge Release run tagged it and attached the sample renders.
- Critic pass in `video-qa`: after the first draft render, a fresh agent sees only the brief, the contact sheet, the motion strips and the taste rules. It lists the weakest moments worst first, with timestamps and the rule each breaks. The builder fixes, renders again and asks a new critic. Two rounds at most; what is left goes in the handover report. Added motion strips (12 frames across each main move) as a QA step, and both to the handover checklist. The `motion-video` QA step now runs it.
- Nine taste rules in `motion-techniques`, with their scope (all nine for demos, explainers, heroes and end cards; rules 5 to 9 for footage ads) and a credit line. Replaced "Kinetic headlines" and "Motion blur (experimental)"; lowered the overshoot range to `back.out(1.2–1.4)`. The `motion-video` plan step now writes the client's own look and the one big moment to `NOTES.md`.
- Templates under taste rules 4 to 6: each scene has one lead with its own entrance (mask, slide, blur, grow from the tap), headline words sharpen from a blur and land still, group gaps shrink, nothing scales up from below 0.9, and overshoot is gone where no tap caused the move. Fixed two old bugs the critic found: the wide end card's logo and CTA showed before their entrance, and the zoom into the calendar showed both scenes at once. First critic run: two rounds, useful. It found 3 bugs I had introduced and 2 old ones. Round two still marks the class-screen cross-fade, the dock pills bunching, the missing push-in (rule 3), the logo pop and the zoom transition as broken, so the PR is not merged.
- Five critic follow-ups (Trent: fix all five): the class screen opens as an iris from the tapped row, the dock pills spread sideways before they drop, both templates push in on the proof and pull back, the logo mask uses px on both ends (mixed % and px made masks reveal late and pop), and the pile zooms through into the calendar. Caption pages no longer overlap. After two critic rounds, fixed: the tap overlap, the pills, square-loop's push and the zoom through. Not fixed: the wide explainer's push and pull still read as a whip, and its logo still arrives with the CTA. Not merged.
- Both templates start neutral: slate and gray tokens, a flat background, no glows, no violet gradients or violet-tinted shadows. Every `back.out` is 1.4 or less (was up to 2).
- Fixed a false malware block. macOS XProtect killed `contact_sheet.py` and the Claude session running it at the frame 152.33s. The likely cause: `-ss 152.33` can be read as the web address 152.0.0.33, which partly matches the Mac's scam-site list. macOS hides the address it blocked, so this isn't proven. A new helper, `_audio.ffmpeg_time`, writes times as whole microseconds (`152330000us`). It is used in `contact_sheet.py`, `loop_check.py`, `clips_make.py`, `clips_speakers.py`, `clips_track.py`, `tutorial_cut.py` and `archive_media.py`.
- Verified the time fix: old and new scripts gave identical output on generated 30 and 29.97 fps clips. The new contact sheet ran at 152.33s with no XProtect lookup or block in the system log. `validate.py`, ruff, markdownlint and `style_check.py` passed. shellcheck isn't installed here, and no Bash file changed.
- Verified: HyperFrames CLI 0.10.61 supports `data-motion-blur="on"`. The hyperframes skill's `references/motion.md`, `look.md` and `review.md` exist upstream in plugin 0.10.61. Lint 0 errors on both templates, `style_check.py` passed on both, draft renders at 30fps read on contact sheets (no violet, no overlaps, text intact), square-loop loop check PASS at 91.5 dB. `validate.py` and markdownlint passed.

### Next Steps

1. Trent reviews and merges the critic and taste rules pull request.
2. Bring the generators under the same caps: `clips_make.py` and `tutorial_gen.py` still use `back.out` up to 2.2, and `tutorial_gen.py` draws glows.
3. Use the critic on the next real video and check that two rounds is the right limit.
4. Phase 4: restyle `edit_video.html` under the house style.
5. Fix the two older bugs found while testing: `contact_sheet.py` with one frame, and `clips_speakers.py` with no readings.

### Decisions

- ffmpeg times are whole microseconds, not milliseconds. Milliseconds picked the wrong frame in 12 of 82 checks at 29.97 fps.
- One critic: taste rule 8's "agent that didn't build the scene" is the video-qa critic, so there is one two-round limit.
- A new critic agent each round, with the same inputs, so round two isn't anchored on round one.
- Rule 1 now says not to ship a starter template's neutral grays as the finished look, because the templates no longer carry violet.
- The engine-notes rule says what to do when the files are missing: the copy of the hyperframes plugin on Trent's Mac (0.8.181) predates them.

## 2026-12-02

### Completed

- Released v0.12.0 (pull request #34, opened by hand). release-please built the release branch but GitHub Actions still can't open pull requests in Hypelocal-Dev.
- Phase 3: `archive_media.py` searches 2 new sources. `search images` covers 7 approved libraries through Openverse (Wikimedia Commons, Europeana, Smithsonian, The Met, Rijksmuseum, NYPL and NASA), CC0 and Public Domain Mark only. `search nasa` covers NASA's Image and Video Library, full-size images and video.
- Phase 3: `get` takes `ov:<id>` and `nasa:<id>`. It refuses a file from an unapproved source, a file with another license, and a NASA file whose credit names anyone besides NASA (until `--checked`). It scales images wider than 3,840 px down, converts formats a browser can't show, and writes a credit line to `NOTES.md`.
- Phase 3: `get` now checks `--name` for a plain file name, and a non-JSON reply from an API stops with a message instead of a traceback. New ffmpeg calls use `-nostdin`.
- Phase 3: rewrote the `archive-media` skill as the asset scan: the project's own files first, then Envato or a public-domain source, whichever fits the shot. Envato is search only, through Envato's MCP server. A person licenses and downloads each file, and Claude records it under **Licensed sources**. Linked the scan from the `motion-video`, `video-editor`, `sound-bed` and `clips` skills.
- Phase 3: added Envato's MCP server to Trent's Claude Code user config (`claude mcp add --transport http envato https://mcp.envato.com/mcp --scope user`). It connected, and its tool list showed 14 search tools.
- Phase 3: added the approved sources to [CONVENTIONS.md](CONVENTIONS.md), [CODE-REVIEW.md](CODE-REVIEW.md), `SECURITY.md`, the README (a feature bullet, an optional Envato setup step, 2 table rows) and [PROJECT.md](PROJECT.md) (services, 5 decisions, 4 limitations, an assets smoke path).
- Phase 3 verified: live searches on all 4 sources. `get` saved one image each from Wikimedia Commons, Europeana, Smithsonian, The Met, Rijksmuseum and NYPL, plus a NASA image, two 4-second NASA video clips and a 2-second Prelinger clip, into a scratch project. Credit lines were correct. `get` refused a Flickr image, a CC BY 3.0 image, an ESA-credited NASA image and `--name ../escape`. Ruff, `validate.py` and markdownlint passed.
- Phase 3 code review: PASS WITH NOTES. 0 Critical, 0 Important, 5 Minor, 4 fixed: missing `args` type hints, a traceback on a non-JSON reply, an unchecked `--name` (older code), and "10 libraries" in the README where 8 are searchable. Accepted: `slug` cuts long titles mid-word at 60 characters (older code). The no-ai-slop scan of the new skill text found 1 dash used as a separator, now fixed.

### Next Steps

1. Phase 3: Trent merges the asset sources pull request.
2. Phase 4: restyle `edit_video.html` under the house style, walk the editor smoke path, and run the code review.
3. Phase 5: Trent allows GitHub Actions to create pull requests in Hypelocal-Dev.

### Decisions

- Framework change: inserted Phase 3, Asset Sources, into the roadmap. Editor Restyle, Release Automation and Testing and Hardening moved to Phases 4, 5 and 6.
- Third-party media comes only from the project's files, Envato licenses for that project, or the 10 approved public-domain libraries. Trent set the rule. Added to [CONVENTIONS.md](CONVENTIONS.md) and [CODE-REVIEW.md](CODE-REVIEW.md).
- Reach 7 libraries through Openverse: one API, one license field. Limit results to the approved sources, because Openverse also returns Flickr photos.
- Give NASA its own back end: Openverse holds only 1,024 px Flickr copies, and the NASA API adds full-size files and video.
- Skip the Library of Congress: its API answered every script request with a Cloudflare bot check (HTTP 403). Getting past a bot check isn't allowed.
- Skip the National Gallery of Art: it has no search API.
- Keep Envato search only: Envato has no download API, and its terms ban scripts and bots for downloads. Pexels was considered and dropped, because it isn't public domain.
- The download rule allows the files that Openverse results link to for approved libraries after the license check, because those files sit on many provider servers.
- Keep the skill name `archive-media`. Five skills and the README route to it by name.

### Blockers

- Phase 5 still needs a Hypelocal-Dev org admin to allow GitHub Actions to create and approve pull requests.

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

---
type: project-state
title: motion-video-skills
description: A Claude Code plugin that makes and edits videos with HyperFrames.
timestamp: 2026-12-22T16:46:56Z
---

# motion-video-skills

A Claude Code plugin marketplace with one plugin, `motion-video`. It makes narrated product and UI motion videos, and it edits real footage into tutorials, social clips and event highlights. HyperFrames renders every video from HTML.

## Overview

The plugin gives Claude a production workflow and the scripts to run it:

- **Make from a brief:** script, local voiceover (Kokoro), a sound bed cut to the scenes, an animated HTML composition, QA and a 60fps MP4. It ships two templates that render without edits.
- **Edit footage:** turn a long narrated screen recording into a branded tutorial (`tutorial-edit`). Cut captioned vertical, square or wide clips from any long video, including event and sports highlights that follow the action (`clips`).
- **Review:** a local editor page (`edit_video.py`) where a person pins notes to frames. Claude picks up the notes, renders again and replies on each one.
- **Supporting skills:** rights-safe b-roll, images and music (Envato through its search connector, and approved public-domain sources), a reference folder of saved videos, motion techniques, a guided setup and QA checks.

Users are the Hypelocal team and anyone who installs the public marketplace. The repo is public at [Hypelocal-Dev/motion-video-skills](https://github.com/Hypelocal-Dev/motion-video-skills). Trent Walker owns it.

## Tech Stack

| Layer | Technology |
| --- | --- |
| Plugin format | Claude Code plugin: skills and commands in Markdown, one SessionStart hook |
| Scripts | Python 3.9+ (standard library only) and Bash |
| Video | HTML, CSS and GSAP compositions rendered by the HyperFrames CLI (`npx hyperframes`, Node 22+) |
| Media tools | ffmpeg and ffprobe |
| Voice | Kokoro TTS (`kokoro-onnx`) in `~/.motion-video/venv`; Whisper word timings |
| Database | None. State lives in files in each video project folder. |
| Distribution | Claude Code plugin marketplace (`/plugin marketplace add Hypelocal-Dev/motion-video-skills`) |
| Releases | release-please on GitHub Actions; one version in `version.txt` and `motion-video/.claude-plugin/plugin.json` |
| CI | GitHub Actions: validation, ruff, shellcheck, markdownlint, template lint and draft renders |
| Dependency | The `hyperframes` plugin, installed on its own as a plugin dependency |

## Architecture

```text
.claude-plugin/marketplace.json   marketplace entry; lists the motion-video plugin and its hyperframes dependency
motion-video/                     the plugin (the only folder that ships to users)
  .claude-plugin/plugin.json      plugin manifest; release-please sets its version
  hooks/hooks.json                SessionStart hook: runs first_run.sh to offer setup
  fonts/                          Allo, the house face (AlloVariableFriendly.woff2) and its OFL license
  commands/                       /new-video, /video-doctor, /edit-video, /tutorial, /clips, /references
  skills/                         11 skills, each SKILL.md plus optional references/
    motion-video/                 the brief-to-MP4 workflow; routes to the other skills
                                  (references: house-style, shared with tutorial-edit and clips)
    voiceover/ sound-bed/         narration, music beds and loudness
    video-qa/                     lint, contact sheets, motion strips, critic pass, loop and loudness checks, handover checklist
    video-editor/                 the local notes editor loop
    motion-techniques/            motion patterns and the nine taste rules (references: prompt-motion, motionvideo-xyz)
    tutorial-edit/                long screen recording to branded tutorial (references: brand, craft, plan-format)
    clips/                        best moments to captioned clips (references: finding-moments)
    archive-media/                asset scan: Envato handoff, public-domain images, NASA, Prelinger, 78s
    reference-library/            the person's folder of reference videos
    setup/                        guided first-run setup
  scripts/                        about 30 stdlib Python and Bash tools
    _audio.py _env.sh             shared helpers and shared paths
    setup.sh doctor.sh first_run.sh
    new_video.py                  new project from a template
    tts.sh vo_finish.sh vo_gaps.py captions.py
    envelope.py build_bed.py synth_bed.py loudness.py
    contact_sheet.py loop_check.py style_check.py
    edit_video.py edit_video.html the review editor (server plus page)
    archive_media.py references.py
    tutorial_*.py tutorial_build.sh   tutorial-edit pipeline
    clips_*.py                    clips pipeline (find, make, speakers, track, transients)
  templates/
    square-loop/                  1200x1200 looping hero with a persistent checklist (each template keeps a copy of Allo)
    wide-explainer/               1920x1080 explainer with word-by-word captions
scripts/validate.py               repo validation: manifests, front matter, templates, no home paths
.github/workflows/                ci.yml, release.yml (release-please), pr-title.yml
docs/demo.gif                     README demo
```

## Services and Infrastructure

| Service | Purpose |
| --- | --- |
| GitHub (Hypelocal-Dev org) | Source, pull requests, CI, releases |
| release-please (GitHub Action) | Opens release pull requests, tags releases, attaches sample renders |
| Claude Code plugin marketplace | Installs and updates the plugin from this repo |
| npm | The HyperFrames CLI, fetched by `npx` |
| PyPI | `kokoro-onnx` and `soundfile` for the voice environment |
| jsDelivr | GSAP, loaded by generated compositions |
| Google Fonts | Brand fonts a theme names, and the Caveat hand font for tutorial notes |
| Internet Archive | Archival b-roll and 78rpm music for `archive-media` |
| Openverse | Search for public-domain and CC0 images from 7 approved libraries (no key; 100 searches a minute, 1,000 a day) |
| NASA Image and Video Library | Full-size NASA images and video (no key) |
| Envato (optional MCP connector) | Searches the Envato catalog and returns links. A person licenses and downloads each file. |

## Run & Verify

How to run the plugin's tools and check that a change works.

| Item | Value |
| --- | --- |
| Setup | Node 22+, ffmpeg, Git LFS, Python 3.9+. Run `motion-video/scripts/setup.sh`, then `motion-video/scripts/doctor.sh`. |
| Start | No server. Each script runs on its own. In Claude Code, install the plugin from this checkout and start a new session. |
| Open | `motion-video/scripts/new_video.py --list` lists the templates. `edit_video.py open <project>` opens the editor at `http://127.0.0.1:4400` or the next free port. |
| Tests | `python3 scripts/validate.py`, `ruff check .`, `shellcheck -x motion-video/scripts/*.sh`, `npx --yes markdownlint-cli2@0.17.2 "**/*.md"`, `style_check.py` on each template. Unit tests arrive in Phase 6. |
| Live checks | Read contact sheets (PNG) for renders. Use the built-in browser pane or Playwright for the editor page. |

**Smoke paths** (walk the matching one after a change a person can see):

1. **Render:** `new_video.py square-loop <scratch>/demo`, then `npx hyperframes lint` and `npx hyperframes render -q draft -f 30 -o renders/draft.mp4` in that folder. Run `contact_sheet.py renders/draft.mp4` and read the sheet.
2. **Editor:** `edit_video.py open <scratch>/demo`. Leave a note with a box and an image. Click Send to Claude. Confirm that `edit_video.py wait <scratch>/demo` prints the note, and that `edit_video.py reply` shows on the page.
3. **Clips:** generate a short video with speech and transcribe it with `npx hyperframes transcribe`. Run `clips_find.py lines` on the word timings, write a `clips.json` with one clip, then run `clips_find.py frames clips.json` and `clips_make.py clips.json --render`. Read the contact sheet.
4. **Assets:** in `<scratch>/demo`, run `archive_media.py search images lighthouse` and `archive_media.py search nasa "apollo launch" --type video`. `get` one `ov:` id and one `nasa:` id with `--start` and `--end`. Confirm the files in `assets/archive/` and their credit lines in `NOTES.md`. Confirm that `get` refuses an Openverse id from Flickr or with a CC BY license.

## Conventions

Summary only. The full standards live in [CONVENTIONS.md](CONVENTIONS.md).

- **Commits:** Conventional Commits pull request titles, squash-merged
- **Branches:** `feat/`, `fix/` or `docs/` plus a short name
- **Env vars:** `MV_` or `MOTION_VIDEO_` prefix

## Key Decisions

| Decision | Rationale |
| --- | --- |
| HyperFrames renders every video | Claude writes HTML well, and renders are frame-exact and repeatable. The repo depends on HyperFrames and copies none of it. |
| Scripts use the Python standard library only | Users install nothing beyond the voice environment. Scripts run on any Python 3.9+. |
| Voice is local (Kokoro) with Whisper timings | Free, offline and repeatable. The timings drive animation and captions. |
| Footage editing lives in the `motion-video` plugin | `tutorial-edit` and `clips` share the scripts by relative path. A separate plugin would need copies or a cross-plugin path. |
| The review editor is a local page | Notes stay on the person's machine in `review/notes.json`. Send to Claude releases a background `wait`, which wakes Claude. |
| GIF overlays become VP9 WebM with alpha | HyperFrames seeks video frames. A GIF plays on the wall clock and starts mid-loop. |
| One version for the whole repo | release-please writes `version.txt` and `plugin.json` together. `validate.py` checks that they match. |
| Framework files are committed at the repo root | They hold no secrets and help every contributor. Only `motion-video/` ships to users. |
| Release pull requests open through an org setting | Trent allows GitHub Actions to create pull requests in Hypelocal-Dev. No token or app to maintain. |
| Unit tests use stdlib `unittest` | No new dependency, and one CI step. |
| Allo is the house face, bundled with the plugin | Screen-tuned, open license, tabular figures and optical sizing. Renders need no network for it. |
| A client brand kit wins first, a rebuilt product UI second, the house style last | Client work stays on brand, and copied UI stays faithful. |
| The style check fails only on banned fonts, weights and em dashes | Those are clear-cut. Sizes, colors, borders and pills depend on context, so it reports them. |
| Clips read their heading weight from the theme key `bold` (default 700) | Brand kits that want heavier type set 900 without code changes. |
| Third-party media comes only from the project's files, Envato licenses for that project, or 10 approved public-domain libraries | Trent's rule. Every file has a clear license and a credit line, and nothing comes from a general web search. |
| Openverse reaches 7 of the 10 libraries through one API | One license field and one filter, instead of 7 connectors to maintain. Results are limited to the approved sources, because Openverse also indexes Flickr. |
| NASA has its own back end | Openverse holds only NASA's Flickr copies at 1,024 px. The NASA API adds full-size files and video. |
| Envato is search only, through Envato's own MCP server | Envato has no download API, and its terms ban scripts and bots. A person licenses each file to the project. |
| `archive-media` keeps its name | Five skills and the README route to it by name. Its description carries the new trigger words. |

## Known Limitations / Tech Debt

- release-please can't open release pull requests in Hypelocal-Dev. Since v0.7.0, every release pull request was opened by hand. Phase 5 fixes it.
- The scripts have no unit tests.
- The Library of Congress API answers scripts with a bot check, and the National Gallery of Art has no search API. Neither is searchable here. Many of their public-domain images are on Wikimedia Commons.
- Openverse holds only part of the NYPL (about 1,300 images) and the Rijksmuseum (about 30,000 images) collections.
- Envato's MCP server is a proof of concept, and Envato can change it.
- The NASA credit check is strict. It sends any credit beyond NASA and its centers (such as STScI or a university) to a manual check.
- Older `CHANGELOG.md` entries link to `tjdotwal/motion-video-skills`. release-please owns that file, and GitHub redirects the links.
- Some scripts still take a bare decimal on the command line, such as `--start 152.33`. macOS could read one as a web address, the way it did with ffmpeg's `-ss`. It hasn't happened yet.
- `contact_sheet.py` crashes when it gets one frame (`--times 0`), because ffmpeg's `xstack` needs two inputs. The `motion-video` skill suggests that command.
- `clips_speakers.py` gets no readings with ffmpeg 8.1.1: it runs ffmpeg with `-v error`, which hides the lines it reads.
- 9 scripts call ffmpeg without `-nostdin`. The rule applies to new calls only.
- Tutorial cards use 11 type sizes against the house limit of 4.
- Some house graphics still use pill shapes: the clips tag, the tutorial caption chips and the square-loop checklist.
- Allo 1.1.1 came out on 2026-11-27. When a newer release fixes something, re-download it, check it against its SHA256SUMS, and copy it to `fonts/` and both templates.
- The editor page breaks the planned house style: Inter in its font stack, 9 monospace uses, 57 border declarations, 3 weights and 19 colors.
- A draft render takes about as long as the video, so long edits are slow.
- `edit_video.py` uses `fcntl`, so the editor runs on macOS and Linux only.
- `clips_make.py` and `tutorial_gen.py` break two taste rules: overshoot up to `back.out(2.2)` and glows in tutorial cards.
- None of the taste rules has been tested on a real client video yet.

## Current Status

**Phase: 4, Editor Restyle** (not started). Phases 1 to 3 are complete; Phase 3 shipped in v0.13.0. The critic pass and taste rules are in review, outside the phase plan.

See [CORE-INSTRUCTIONS.md](CORE-INSTRUCTIONS.md) section 4 for the full roadmap.

### Next Steps

1. Trent merges the critic and taste rules pull request.
2. Bring `clips_make.py` and `tutorial_gen.py` under the taste rules' overshoot cap, and drop the tutorial glows.
3. Phase 4: restyle `edit_video.html` under the house style, walk the editor smoke path, and run the code review.
4. Phase 5: Trent allows GitHub Actions to create pull requests in Hypelocal-Dev.

## References

| File | Purpose |
| --- | --- |
| [CORE-INSTRUCTIONS.md](CORE-INSTRUCTIONS.md) | Session protocol, workflow rules and the roadmap |
| [CODE-REVIEW.md](CODE-REVIEW.md) | Structured code review prompt, run after each phase |
| [CONVENTIONS.md](CONVENTIONS.md) | Coding standards and generation rules |
| [PROJECT-LOG.md](PROJECT-LOG.md) | Chronological development log |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Public contributor guide: branches, checks, releases |

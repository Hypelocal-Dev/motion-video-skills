---
type: coding-standards
title: Conventions
description: Coding standards and generation rules for motion-video-skills.
timestamp: 2026-12-22T16:46:56Z
---

# motion-video-skills: Coding Conventions

> A Claude Code plugin that makes and edits videos with HyperFrames.

See [PROJECT.md](PROJECT.md) for the stack, the architecture tree and the services. This file holds coding conventions and generation rules only. [CONTRIBUTING.md](CONTRIBUTING.md) is the public version of the Git and release rules, and the two must agree.

## Python

- Use the standard library only. Scripts are not a package and have no install step.
- Target Python 3.9. Start each script with `from __future__ import annotations`.
- Type-hint the signatures of new and changed functions.
- Start each script with a docstring that says what it does and gives usage examples.
- Parse options with `argparse`, and pass the docstring as the description with `RawDescriptionHelpFormatter`. A script that takes only fixed paths may read `sys.argv`, and it prints its docstring when the paths are missing.
- Run tools with `subprocess.run` and a list of arguments. Never use `shell=True`.
- Call ffmpeg and ffprobe with `-v error`. Add `-nostdin` to every new ffmpeg call, so ffmpeg in a background job never waits on the terminal.
- Pass every `-ss` and `-t` time through `_audio.ffmpeg_time`. macOS can read a bare decimal such as `152.33` as a web address and kill the session.
- Put helpers shared by several scripts in a file that starts with `_`, such as `_audio.py`. Import from it before you write a new helper.
- Check for a required tool with `_audio.require(tool)` before you call it.
- Use `pathlib.Path` for paths.
- Keep ruff clean with the config in `pyproject.toml` (rules E, F, W, I, B, UP; line length 120).

## Bash

- Start each script with `#!/usr/bin/env bash` and `set -uo pipefail` (add `-e` when every failure should stop the script).
- Read shared paths from `_env.sh`, sourced with a shellcheck `source=` comment.
- Keep shellcheck clean with `shellcheck -x`.
- Never call `sudo`. Install user tools into `~/.motion-video`.

## Naming

- **Scripts:** `snake_case.py` and `snake_case.sh`. Scripts for one feature share a prefix, such as `clips_*.py` and `tutorial_*.py`.
- **Shared helpers:** a leading underscore, such as `_audio.py` and `_env.sh`.
- **Skills:** a kebab-case folder under `motion-video/skills/`. The `name` in the front matter matches the folder.
- **Commands:** `kebab-case.md` under `motion-video/commands/`.
- **Templates:** a kebab-case folder under `motion-video/templates/`.
- **Python functions and variables:** `snake_case`. **Constants:** `UPPER_SNAKE_CASE`. **Classes:** `PascalCase`.
- **Env vars:** `UPPER_SNAKE_CASE` with the prefix `MV_` or `MOTION_VIDEO_`. A variable that another tool reads keeps that tool's name, such as `HYPERFRAMES_PYTHON`.

## Errors and Output

- Stop on an expected failure with `sys.exit("...")`. The message names the problem and the fix, such as "Run scripts/doctor.sh".
- Never show a traceback for an expected failure, such as a missing file, a missing tool or bad input.
- Print plain text to stdout. Say what the script wrote and where, such as `wrote renders/draft.contact.png`.
- Use `print(..., flush=True)` in scripts that run in the background, so Claude sees each line when it happens.
- Use no logging library.

## Data and Files

- There is no database. State lives in files inside the person's project folder.
- Write JSON with `indent=2` and a trailing newline.
- Write a file that another process reads (such as `review/notes.json`) to a temp file first, then rename it. Lock it with `fcntl` when two processes write it.
- Put renders in `renders/`, source media in `assets/incoming/`, and media used in a composition in `assets/`.
- Never overwrite a render the person is watching. Render each new version to a new file name.

## Skills and Commands

- Front matter has `name` and `description`. The description says when to use the skill, in 1024 characters or fewer.
- Write instructions as plain, numbered steps. Put long reference material in the skill's `references/` folder.
- Refer to scripts from a skill as `<base dir>/../../scripts`. Refer to them from a command as `${CLAUDE_PLUGIN_ROOT}/scripts`.
- Never write an absolute or home-folder path in a shipped file. `scripts/validate.py` fails the build on one.
- Keep examples fictional. Never commit client names, logos, photos, footage or audio.
- Write prose plainly. Run the `no-ai-slop` skill on new skill text when it is installed.

## Compositions and Templates

- Follow the HyperFrames composition rules in the `/hyperframes` skills, and the build rules in step 7 of `motion-video/skills/motion-video/SKILL.md`.
- Keep `npx hyperframes lint` at 0 errors. Say why each remaining warning is acceptable.
- A template renders without edits. It has `index.html`, `meta.json` and a `TEMPLATE.md` whose first line describes it.
- Audio in a template is generated or rights-free.
- Third-party media comes only from the project's own files, Envato items licensed to that project, or the approved public-domain sources in the `archive-media` skill. Each file has a credit line in the project's `NOTES.md`.

## House Style

- On-screen design follows `motion-video/skills/motion-video/references/house-style.md`. A client brand kit wins first, a rebuilt product UI second.
- The house face is Allo, bundled in `motion-video/fonts/`. A template keeps a byte-identical copy in `assets/fonts/`; `scripts/validate.py` checks it.
- Use font weights 400 and 700 only in templates and in composition generators. Put a brand-controlled weight in a theme key, such as `bold` in `clips_make.py`.
- Use no em dashes in on-screen text, script defaults or examples.
- Keep `style_check.py` passing on both templates. CI runs it.

## Dependencies and Releases

- release-please sets versions. Never edit `version.txt`, a `plugin.json` version or `CHANGELOG.md` by hand.
- Pin tool versions in CI, such as `ruff==0.8.4` and `markdownlint-cli2@0.17.2`.
- `setup.sh` installs runtime dependencies into `~/.motion-video/venv`. `doctor.sh` checks them.
- A bundled third-party file (a font, a sound, a clip) needs a license that allows redistribution. Commit that license next to the file.

## Testing

- CI runs `scripts/validate.py`, ruff, shellcheck, markdownlint, and a lint plus draft render of each template. All must pass before a merge.
- Unit tests use the standard library `unittest`. Put them in `tests/test_<script>.py` and run them with `python3 -m unittest discover -s tests`.
- Test pure functions, such as timing maps and caption paging, with small inline data. Never commit test media larger than 1 MB. Generate it in the test instead.

## Security

- Never log or commit an API key, a token or a credential.
- A local server binds to `127.0.0.1` only. It rejects writes without the page's own header, and it serves no file outside the project folder.
- Download only from a source the scripts already use: npm, PyPI, jsDelivr, Google Fonts, GitHub releases, the Internet Archive, the NASA Image and Video Library, and the files that Openverse results link to for the approved libraries after the license check. Record the source and license of each new download.
- Never download from Envato or another paid stock site in a script. A person licenses and downloads those files.
- Validate every path that comes from a person or a page before you read or write it.

## Git

- Branch from `main` as `feat/short-name`, `fix/short-name` or `docs/short-name`.
- Write pull request titles as Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`, `ci:`, `refactor:`). The title becomes the squash-merge commit.
- Keep each pull request to one idea.
- Never push to `main`. Never force-push a shared branch.
- Ignore render output, scratch files and local env files (see `.gitignore`).

## When Generating Code

1. Search the scripts and skills for a similar pattern first, and reuse it.
2. Read the skill or script you change in full before you edit it.
3. Put a shared helper in a `_`-prefixed file, not in a copy.
4. Give every new script a usage docstring and a `--help` that works.
5. Fail with a clear `sys.exit` message, not a traceback.
6. Keep new Python on the standard library.
7. Write no placeholder code (`TODO`, `pass`, `...`).
8. Make sure every path you reference exists. A skill that names a script that isn't there fails silently for the person.
9. Run `python3 scripts/validate.py`, ruff, shellcheck and markdownlint before you call a task done.
10. Render a draft and read a contact sheet after any change to a composition, template or composition generator.
11. Update the README tables when you add or rename a skill, command or script.

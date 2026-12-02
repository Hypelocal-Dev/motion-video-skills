# motion-video-skills

[![CI](https://github.com/Hypelocal-Dev/motion-video-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/Hypelocal-Dev/motion-video-skills/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Hypelocal-Dev/motion-video-skills?sort=semver)](https://github.com/Hypelocal-Dev/motion-video-skills/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Make narrated motion videos with Claude Code: landing-page heroes, product explainers and
social cuts. Edit your own footage, too: long screen recordings into tutorials, and long
videos into captioned clips and event highlights. For a new video, you bring a brief. Claude writes or takes the script, generates the voiceover
locally, builds the sound bed, animates the product UI in HTML and renders a 60fps MP4
with [HyperFrames](https://github.com/heygen-com/hyperframes). It checks the result
before you see it.

<p align="center">
  <img src="docs/demo.gif" width="480" alt="The square-loop template: a checklist of Booked, Paid and Reminded checks off as a phone books a class, payments flip to Paid and reminders go out, ending on the Brightdesk logo.">
</p>

The `square-loop` template, rendered unedited. Full-quality renders of both templates are
attached to every [release](https://github.com/Hypelocal-Dev/motion-video-skills/releases).

## What you get

- **A production workflow.** The `motion-video` skill takes a brief through script,
  voiceover, sound, build, QA and delivery, and asks only for what the brief leaves out.
- **Voiceover that sounds right.** Local Kokoro text-to-speech, word timings from Whisper,
  and fixes for the usual problems, like misread numbers and pauses inside them.
- **Sound that lands on the cuts.** Tools to map a music track's hits and rebuild it so
  they line up with your scenes.
- **Two templates that render out of the box:**
  - A 1200x1200 looping hero with a persistent checklist.
  - A 1920x1080 explainer with word-by-word captions.
- **QA tools.** Contact sheets, a loop-seam check and loudness checks.
- **A local editor for notes.** Say "let's edit this" and the latest render opens in your
  browser. Pin notes to exact frames, drag a box over the part you mean, and drop in an
  image or GIF to put on screen. Claude works through the notes and replies on each one.
- **Tutorial edits from long recordings.** Drop in a 10-60 minute screen recording and
  get a tight, branded tutorial: an agenda opener, chapter cards that track progress,
  side panels instead of watching someone type, sketch diagrams, fast-forwards over the
  waiting, captions, zooms, a privacy sweep and a carved music bed. Brand kits from
  your guidelines are saved and reused.
- **Clips from any long video.** Claude finds the moments worth posting, checks every
  frame, reframes for 9:16 (stacked, focus-follow, center, speaker pan or split), adds
  big word-by-word captions and a title, and renders each clip in your brand colors.
- **B-roll and images with clear rights.** Ask for b-roll, a photo or music, and Claude
  checks your files first, then searches Envato and the approved public-domain libraries.
  Public-domain finds are cut into the project with a credit line. For Envato, Claude
  lists links, you license and download the files, and Claude places them.
- **A reference folder.** Save videos you like into one folder. Then say "use
  spinny-logo for the logo reveal" and Claude studies that clip and builds the element.

## Install

You need [Claude Code](https://claude.com/claude-code), Node 22 or newer, ffmpeg, Git LFS
and Python 3.9 or newer. On a Mac with Homebrew:

```sh
brew install node ffmpeg git-lfs && git lfs install
```

Git LFS is needed because HyperFrames stores some files with it. Without it, adding the
HyperFrames marketplace fails with `git-lfs: command not found`.

**1. Add the two marketplaces and install** (in Claude Code; in a terminal, use
`claude plugin ...` instead of `/plugin ...`):

```text
/plugin marketplace add heygen-com/hyperframes
/plugin marketplace add Hypelocal-Dev/motion-video-skills
/plugin install motion-video@motion-video-skills
```

HyperFrames installs automatically as a dependency. The HyperFrames marketplace has to be
added first, or the install stops and tells you to add it.

**2. Start a new Claude Code session.** If anything is missing, Claude says so and offers
to walk you through setup. It installs the missing tools with your OK, sets up the voice
environment in `~/.motion-video/venv` and makes a test render. It never uses sudo. To
run the walkthrough any time, say "set me up for motion video" or run `/video-doctor`.

**3. Optional: install a plain-writing editor** for scripts Claude writes:

```sh
npx skills add petergyang/no-ai-slop --skill no-ai-slop --global --yes
```

**4. Optional: connect Envato** if you have an Envato subscription. Claude can then
search Envato's stock video, photos, music and sound effects:

```sh
claude mcp add --transport http envato https://mcp.envato.com/mcp --scope user
```

The connector only searches. You license and download each file on Envato's site.

**Updating:** run `/plugin` and turn on auto-update for both marketplaces, or run
`claude plugin marketplace update` now and then.

### Without Claude Code

The scripts work on their own. Clone the repo and run setup:

```sh
git clone https://github.com/Hypelocal-Dev/motion-video-skills.git
cd motion-video-skills/motion-video/scripts
./setup.sh && ./doctor.sh
./new_video.py square-loop ~/videos/my-first-video
```

## Use it

Start a project from a template:

```text
/new-video square-loop ~/videos/spring-launch
```

Or describe what you want and the `motion-video` skill takes over:

> Make a 30 second square hero video for our booking app's pricing page. The H1 next to it
> is "Book, pay and remind in one place". Here's the brief and our logo.

Claude reads the brief, tells you what's missing, and shows draft frames before the
final render. Every project keeps a `NOTES.md`, so you or a later session can pick it up.

To give notes on a draft, say "let's edit this" or run `/edit-video`. The latest render
opens in your browser. Pause where something should change and type a note. Drag on the
frame to mark the area you mean, or drop in an image or GIF to put there. Click
**Send to Claude** when you're done. Claude makes the changes, renders again and replies
on each note. Everything stays on your machine.

To edit a long recording someone narrated, run `/tutorial ~/videos/crm-setup` or say:

> Here's a 25 minute screen recording of me setting up our CRM automation. Turn it into
> a tutorial.

Claude sets up the project (`footage/`, `inspo/`, `brand/`, `work/`, `edit/`, `renders/`)
and asks for the recording, 2-3 videos whose style you like, and your brand guidelines
and logo. It cuts the recording down, sweeps it for private screens, plans the graphics,
shows you stills, then renders. Save a brand once with `tutorial_new.py brand-save` and
start the next project with `--brand <name>`.

For social cuts, say "make clips from this" or run `/clips`. After a tutorial edit,
clips come from the cut version and reuse its brand and privacy covers.

To work from references, save videos into `~/Documents/motion-references` (or set
`MV_REFERENCES` to another folder). Use subfolders if you like. To point at a moment,
put a note next to the video in a file with the same name, such as `spinny-logo.md`
containing "the text wipe at 0:04". Then name the video in a request:

> Use spinny-logo for the logo reveal, and match the type from kinetic-words.

Claude makes a contact sheet of each new video, writes a breakdown of the parts you
point at, and reuses that breakdown in later sessions. Run `/references` to see what's
in the folder, or `/references grain` to search it.

## What's inside

| Skill | Use it for |
| --- | --- |
| `motion-video` | The end-to-end workflow, from brief to delivered MP4 |
| `voiceover` | Generating, fixing and timing narration |
| `sound-bed` | Music and effects that hit on the cuts, plus loudness |
| `video-qa` | Lint, the house-style check, contact sheets, loop and loudness checks, and the handover checklist |
| `video-editor` | Leaving timed notes on a render in a local editor, and working through them |
| `motion-techniques` | Patterns that make product videos feel continuous: one camera, a persistent element, a clean loop |
| `archive-media` | Finding b-roll, images and music with clear rights: Envato, public-domain images, NASA, Prelinger films and 78rpm records |
| `reference-library` | Studying videos from your reference folder and rebuilding the parts you name |
| `tutorial-edit` | Turning a long narrated screen recording into a branded tutorial |
| `clips` | Finding the best moments in a long video and cutting captioned vertical clips |
| `setup` | Walking a new install through setup, one checked step at a time |

| Command | What it does |
| --- | --- |
| `/new-video [template] [folder]` | Checks your setup, creates a project from a template, starts the brief |
| `/video-doctor` | Checks HyperFrames, ffmpeg and the voice environment |
| `/edit-video [folder]` | Opens the editor on the latest render so you can leave notes |
| `/tutorial [folder] [recording]` | Sets up a tutorial-edit project and asks for footage, inspo and brand files |
| `/clips [video] [how many]` | Finds moments in a longer video and cuts them into captioned clips |
| `/references [name or search]` | Indexes new videos in your reference folder, then lists, shows or searches them |

| Script (`motion-video/scripts/`) | What it does |
| --- | --- |
| `setup.sh`, `doctor.sh` | Install and check dependencies |
| `new_video.py` | Create a project from a template |
| `tts.sh`, `vo_finish.sh` | Generate a voiceover line, normalize it and get word timings |
| `vo_gaps.py` | Find and shorten pauses inside a spoken number or name |
| `captions.py` | Turn word timings into caption pages |
| `envelope.py`, `build_bed.py` | Map a track's hits and rebuild it to your cuts |
| `synth_bed.py` | Generate a rights-free placeholder bed |
| `contact_sheet.py`, `loop_check.py`, `loudness.py` | QA a render |
| `style_check.py` | Check a composition against the house style: banned fonts, weights, em dashes |
| `edit_video.py` | Run the editor, wait for notes, print them and reply |
| `archive_media.py` | Search the approved public-domain sources, cut a clip or save an image into the project, and credit it |
| `references.py` | Index, search and make close-up contact sheets of your reference videos |
| `tutorial_new.py` | Set up a tutorial project; save and reuse brand kits |
| `tutorial_cut.py` | Find pauses, cut the recording into a spine, sweep for private screens, map times |
| `tutorial_gen.py`, `tutorial_build.sh` | Build the HyperFrames composition from `plan.json` and lint it |
| `tutorial_bed.py`, `tutorial_mix.py` | Synthesize a rights-free lo-fi bed and effects; carve it under the voice |
| `clips_find.py` | Print a transcript as timed lines; contact sheet per planned clip |
| `clips_make.py` | Build and render one captioned HyperFrames project per clip |
| `clips_speakers.py`, `clips_transients.py` | Who's talking when (for speaker pans); impact sounds for montages |
| `clips_track.py` | Follow the action in event footage so the crop stays on it |

## Repository layout

```text
.claude-plugin/marketplace.json   marketplace entry (what /plugin marketplace add reads)
motion-video/                     the plugin
  .claude-plugin/plugin.json      plugin manifest (version lives here)
  skills/                         the skills
  commands/                       slash commands
  hooks/                          session-start setup check
  scripts/                        stdlib Python and Bash tools
  templates/                      ready-to-render starter projects
scripts/                          repo tooling (validation for CI)
```

## Contributing

Changes go through pull requests, and CI must pass first. See
[CONTRIBUTING.md](CONTRIBUTING.md) for the branch, commit and release conventions.

## Credits

- [HyperFrames](https://github.com/heygen-com/hyperframes) by HeyGen (Apache-2.0) renders
  every video. This repo depends on it and doesn't copy it.
- [Prompt Motion](https://prompt-motion.com) inspired the techniques in `motion-techniques`.
  The prompts there belong to their creators, who are credited in
  [the reference list](motion-video/skills/motion-techniques/references/prompt-motion.md).
- [no-ai-slop](https://github.com/petergyang/no-ai-slop) by Peter Yang (MIT) is the
  optional writing editor.
- Voice: [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) through `kokoro-onnx`.
- [clipify](https://github.com/louisedesadeleer/clipify) by Louise de Sadeleer (MIT) is
  the basis of the `clips` skill's moment-finding signals, speaker pan and impact
  detector. Its license is in
  [clips/references/clipify-license.txt](motion-video/skills/clips/references/clipify-license.txt).

## License

[MIT](LICENSE). The demo brand in the templates, Brightdesk, is fictional.

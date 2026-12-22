---
name: video-qa
description: Check a rendered motion video before handing it over. Use after any HyperFrames render, before delivering a video, or when someone reports a visual or audio problem. Covers lint, draft renders, contact sheets, motion strips, the critic pass, loop seams, loudness and the delivery checklist.
---

# Video QA

Scripts are in `<base dir>/../../scripts` (call it `$MV`).

## Loop

1. **Lint:** `npx hyperframes lint`. Fix every error. Read every warning. Some warnings
   are known and fine (duplicate image sources, file length). Say which ones you left.
2. **Style check:** `$MV/style_check.py .` checks the composition against the house style
   (`<base dir>/../motion-video/references/house-style.md`). Fix every FAIL. Add
   `--brand` when a client brand kit sets the fonts. Read the info lines against the rules.
3. **Draft render:** `npx hyperframes render -q draft -f 30 -o renders/draft.mp4`.
   It takes about a second of render time per second of video.
4. **Contact sheet** at the moments that matter, not just even spacing:

   ```bash
   $MV/contact_sheet.py renders/draft.mp4 --times 0.05,4.9,7.6,11.6,16.6,19.8 --cols 3
   ```

   Pick the frame just after each entrance, each check-off and each transition, plus the
   first and last frames. Then read the sheet.
5. **Motion strips** (taste rule 8 in the motion-techniques skill). For each main move,
   tile 12 frames across it, one strip per move:

   ```bash
   $MV/contact_sheet.py renders/draft.mp4 --cols 6 -o renders/strip-hero.png \
     --times 6.0,6.06,6.12,6.18,6.24,6.3,6.36,6.42,6.48,6.54,6.6,6.66
   ```

   Look for jumps, two states showing at once and text still moving after it lands.
6. **Critic.** Run the critic pass below.
7. Fix and repeat. Re-render only what you need to check, and re-check the frames that
   changed.

## Critic pass

You built the video, so you see what you meant, not what is on screen. A critic that
didn't build it catches what is weak, not only what is broken. Run it after the first
draft render of every video built from a brief.

1. **Start a fresh agent** that took no part in the build (a subagent, if your host has
   one). Give it only:
   - the brief, as the person gave it;
   - the contact sheet and the motion strips, with the timestamps of each frame;
   - the taste rules (the "Taste rules" section of `<base dir>/../motion-techniques/SKILL.md`) and
     `<base dir>/../motion-video/references/house-style.md`, plus the client's brand kit
     if there is one.

   Don't give it your reasoning, your timeline table, `NOTES.md` decisions or the
   composition code.
2. **Ask it to act as a picky motion director** seeing the video once, on a phone. It
   lists the weakest moments, worst first, one line each:
   `t=4.2s · where · problem · rule it breaks`. It doesn't score the video and doesn't
   edit anything.
3. **Fix** the lines worth fixing, worst first. Render the draft again, make new sheets
   and strips for what changed, and give them to a new critic agent with the same inputs.
4. **Stop after two rounds.** Whatever is still weak goes in the handover report with
   its timestamp.

On a footage edit (tutorial-edit, clips, or an ad cut from real footage), the critic
judges taste rules 5 to 9 only. If your host can't start a separate agent, do the pass
yourself from only those inputs, and say so in the report.

This is the only critic. Taste rule 8 uses it too, so there is one two-round limit, not two.

## What to look for on every sheet

- **Text.** Headlines overflow the frame or wrap badly. Watch for orphans and lines that
  end on "and", and for a scaled-up headline that runs off the edge.
- **Overlaps.** Two layers land on each other, or a floating element covers UI.
- **Hidden layers.** A tag, chip or toast never appears, usually because it sits under
  a later sibling or its initial state was never reversed.
- **Targets.** A cursor or tap lands off its button, or confetti fires from the wrong spot.
- **See-through screens.** A phone screen that slides over another needs its own
  background.
- **Stray state.** A green check box left behind, or a gap left where an item was removed.
- **Brief rules.** Banned words or UI on screen, invented claims, competitor names, an
  animated CTA when the page has a real one.

## Final render and checks

```bash
npx hyperframes render -q delivery -f 60 -o renders/<Name>.mp4
$MV/loop_check.py renders/<Name>.mp4        # looping videos: PASS at 40 dB or more
$MV/loudness.py renders/<Name>.mp4          # about -14 to -12 LUFS
```

## Handover checklist

- [ ] Lint has 0 errors, and you can say what each remaining warning is.
- [ ] Contact sheets checked for every scene and transition.
- [ ] Motion strips checked for each main move.
- [ ] Critic pass run (two rounds at most). Its unfixed lines are in the report.
- [ ] Loop check passes (looping videos).
- [ ] Loudness is in range.
- [ ] `NOTES.md` is updated.
- [ ] The report names what to check by ear, with timestamps, and lists mock data and
      judgment calls.

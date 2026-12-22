---
name: motion-techniques
description: Motion design patterns that make product-UI videos feel continuous and premium, written for HyperFrames and GSAP. Use when planning or building the animation of a motion video, choosing transitions, making a video loop cleanly, or when a draft feels like a slideshow or looks generic. Holds the nine taste rules the video-qa critic judges against.
---

# Motion techniques

These patterns come from building product videos and from studying the
[Prompt Motion](https://prompt-motion.com) library. Prompt Motion is a curated collection of
motion videos made with Claude, with the prompts behind them. The prompts belong to
their creators, so this skill describes the techniques in its own words and links to the
originals in [references/prompt-motion.md](references/prompt-motion.md).

## Matching a rough idea

When the person describes what they want loosely ("make it pop", "something like a
sports highlight", "a slick reveal at the end"), translate it into named techniques before
building. Look in these, in order:

1. **This skill's patterns** below.
2. **The person's own reference folder** (the reference-library skill), if they have one.
3. **[Prompt Motion](https://prompt-motion.com)**: see [references/prompt-motion.md](references/prompt-motion.md).
4. **[MotionVideo](https://motionvideo.xyz)**: its Moves catalog names the technique
   (match cut, spring, split-flap text) and its gallery shows it in use. See
   [references/motionvideo-xyz.md](references/motionvideo-xyz.md).
5. **The HyperFrames registry** (hyperframes-registry skill) for a ready-made block that
   already does it.

Show the person two or three matches with links ("this, this or this?") and build from
the one they pick. Describe techniques in your own words, and never copy prompts from
these sites into a project or this repo.

## Use these

### One world, one camera

Lay every scene out as a panel on one large canvas (`#world`) and move a camera between
them (`gsap.to("#world", { x, y })`). Nothing hard-cuts, and related UI can sit next to
each other: the phone that books, then the dashboard that sees it. With the camera at a
panel and scale 1, panel coordinates equal screen coordinates, which keeps cursor and
tap targets simple.

### A persistent element that resolves

Give the video one element that stays on screen and changes as the story moves. Examples:
a three-item checklist that checks off, or an inbox of complaints that empties as each
one gets solved. It turns a feature tour into one story, and muted viewers can follow it.
Keep it outside the world so the camera doesn't move it.

### Proof that travels

When a scene proves a point, send something from the proof to the persistent element. A
check that flies from the Submit button into "Registered" works. So does an email chip
that turns green and leaves the inbox. Fly with x and y on different eases
(`power2.inOut` and `power3.in`) for an arc.

### A loop that doesn't jump

For autoplaying loops, end on a fade to a copy of the opening background (`#veil`), and
start the video on that same empty background. Hold the end frame first, so people can
read it. Then check the seam with `loop_check.py`.

### Real input, small overshoot

Every change comes from a visible click, tap or drag. Use springy eases with at most a
small overshoot (`back.out(1.2–1.4)` for pops). Avoid bounce. Admin and business audiences
read bounce as cheap.

### Counts and tags that update

Numbers ticking (Paid 142 to 147), tags flipping (Pending to Paid) and capacity bars
filling read as "real time" without any explanation.

## Taste rules

**Where they apply.** All nine apply to product demos, explainers, landing page heroes
and end cards. On ads cut from real footage or a customer's own words, use rules 5 to 9
only and skip the big moment. The footage is the proof, and a designed look on top turns
it back into an ad. If a viewer would notice the design before their own problem, take
the design out.

### Read the engine's craft notes first

Before planning the timeline, read `references/motion.md` and `references/look.md` in
the hyperframes skill. Before delivery, read its `references/review.md`. The client's
brand and the house style win wherever they disagree. These notes ship with the
hyperframes plugin from 0.10 on. If they're missing, the plugin is out of date: tell the
person to run `claude plugin update hyperframes@hyperframes`.

### 1. Give this client its own look

Before building, write one line for each: the look every competitor uses, the obvious
opposite, and something this client has that neither one shows (a material, a place, a
tool, a document). Build from the third. Never ship a starter template's neutral grays
as the finished look, and never add violet, blurred glows or a soft gradient. If the
video would still work with another client's logo on it, it isn't finished.

### 2. One big moment

Name the moment people should remember in `NOTES.md`. It shows what the offer changes.
Give it the biggest move, the most screen and the strongest sound hit. Keep every other
scene quieter. Never add a second.

### 3. Push in on the proof

The camera zooms as well as pans. When a tap, a tag or a number proves the line, push in
until it fills at least 40% of the frame's width or height. Hold, then pull back. In a
scene that is only type, make the biggest text at least 6 times the smallest.

### 4. Cast the scene

Give every element one job: lead, support, decoration or still. One lead per scene. It
moves first and furthest. Support moves 50 to 70% as far. Decoration only fades. If a
card moves in, its contents are already on it. In a group, shrink the gaps (0.12s,
0.09s, 0.07s), never equal steps. Never open two scenes in a row with the same entrance:
uncover with a mask, sharpen from a blur, grow from the thing that was tapped, or slide.

### 5. Land soft, leave fast

- Lead arriving: `power4.out`, 0.6 to 0.8s.
- Camera, or anything crossing the screen: `power3.inOut`.
- Leaving: `power3.in`, 40 to 50% shorter than the arrival.
- Overshoot only when a tap set the thing moving, `back.out(1.4)` at most. No bounce on
  text, cards or CTAs.
- For fast moves, set `data-motion-blur="on"` on the composition root. Test one scene
  first, and run `npx hyperframes check` after adding it. It needs HyperFrames CLI 0.10
  or later.

### 6. Nothing appears from nowhere

Never scale up from 0. Start at 0.9 or larger, with a fade. Set the transform origin to
whatever caused it, so an alert grows out of its button. Things leave the way they came in.

### 7. Land the words, then hold them

Text stops moving the moment it lands. Hold each line for 0.5s plus 0.3s a word. Hold the
last line for at least 2s.

### 8. Check the motion, not only the frames

For each main move, make a strip of 12 frames across it with `contact_sheet.py --times`.
Look for jumps, two states showing at once and text that is still moving. The critic in
the **video-qa** skill reads these strips and names the worst problems. Fix them and check
again, two rounds at most.

### 9. Turn corrections into rules

When the person corrects a video, propose one rule in their words, with their reason. Add
it to `house-style.md` (in the motion-video skill's references) only after they say yes.
Skip corrections that fit only this one video.

## Avoid these

- Particle bursts, heavy glows and 3D flips in product-UI videos. They pull attention off
  the product. Confetti on a CTA click is the exception, and only when there's a CTA to click.
- Animating a CTA button when a real one sits next to the video on the page.
- Exit animations that empty a scene before its transition. The transition is the exit.
- Copying a library prompt word for word into a project. Borrow the technique and credit it.

## Credits

The taste rules borrow ideas from Emil Kowalski's animation skills, Impeccable, Taste
Skill and the HyperFrames craft notes, written here in our own words.

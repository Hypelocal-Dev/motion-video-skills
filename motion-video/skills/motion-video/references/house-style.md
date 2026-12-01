# House style

The default look for anything Claude designs on screen: titles, captions, chapter and end
cards, callouts, lower thirds, tags and labels. The `motion-video`, `tutorial-edit` and
`clips` skills use it.

## What wins

Apply the first one that exists:

1. **The client's brand kit.** Its fonts, weights and colors replace the house ones. The
   other rules still apply.
2. **A rebuilt product UI.** A screen copied from a real app keeps that app's type sizes,
   chips and borders. A made-up UI in a template follows the house fonts and weights, and
   keeps its own sizes and shapes.
3. **The house style.** Everything else.

## Type

- Use Allo. The plugin's `fonts/` folder holds `AlloVariableFriendly.woff2` (Allo 1.1.1
  from github.com/joshpuckett/allo) and its SIL Open Font License 1.1 (`OFL.txt`).
- Never use Inter, Instrument Serif, Geist or a monospace font.
- Use two weights: Regular (400) and Bold (700).
- Use 4 type sizes or fewer for the house graphics in one video.
- Set `font-variant-numeric: tabular-nums` on numbers that change, such as timers,
  scores and counters. It replaces monospace.
- Leave optical sizing on (the CSS default). Allo tightens itself at headline sizes.
- Make the smallest house text 1/36 of the frame's short side or larger: 30 px at 1080,
  33 px at 1200.

## Words on screen

- Use no em dashes in on-screen text or voiceover scripts. Use a period, a comma or a
  colon.
- Put no small second line under a title, card or label. If the line matters, set it at
  a readable size. If it doesn't, cut it.

## Color

- Use 2 colors and 3 shades: an ink, an accent, and 3 tints or shades of them. Black and
  white over footage don't count.
- A brand kit replaces these.

## Shapes

- Add no pills: no rounded tags, chips or badges as decoration.
- When a caption or label needs a backing to read over footage, use a plain box with a
  corner radius of 12 px or less at 1080.
- Separate things with space and fill, not borders.
- Add no dividers.
- Keep line art simple: a sketch diagram uses a few strokes, not a detailed drawing.

## Motion

- Animate only to show a change or to lead the eye.
- Add no decorative motion: no floating shapes, shimmer, bouncing icons or idle loops.
- The `motion-techniques` skill has the patterns.

## Check it

Run `style_check.py` on the project folder. It fails on a banned font, a weight other than
400 or 700, and an em dash. It also reports type sizes, colors, borders and pill shapes
for you to judge against the rules above. Add `--brand` when a client brand kit sets the
fonts.

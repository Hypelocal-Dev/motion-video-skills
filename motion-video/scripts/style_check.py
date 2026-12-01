#!/usr/bin/env python3
"""Check a video project's composition against the house style.

Reads index.html and every compositions/*.html in a project folder (or one HTML file).
The rules are in skills/motion-video/references/house-style.md.

Fails on what the house style bans outright:
  - a banned font: Inter, Instrument Serif, Geist or a monospace font
  - a font weight other than 400 (Regular) or 700 (Bold)
  - an em dash in on-screen text
Reports the rest for you to judge: type sizes, colors, borders and pill shapes. A rebuilt
product UI keeps its own sizes and shapes, so those are never failures.

Exits 1 when anything fails.

Examples:
  style_check.py ~/videos/spring-launch
  style_check.py ~/videos/client-ad --brand     # a client brand kit sets the fonts and weights
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ALLOWED_WEIGHTS = {"400", "700", "normal", "bold"}
BANNED = {"inter", "instrument serif", "geist", "monospace", "ui-monospace", "menlo", "monaco", "consolas",
          "courier", "courier new", "source code pro", "sfmono-regular"}
VALUE = r"""((?:"[^"]*"|'[^']*'|[^;}"'<>\n])+)"""  # a CSS value, inside a <style> block or a style="" attribute
FAMILY = re.compile(r"font-family\s*:\s*" + VALUE, re.I)
SHORTHAND = re.compile(r"(?<![-\w])font\s*:\s*" + VALUE, re.I)
WEIGHT = re.compile(r"font-weight\s*:\s*([^;}\"'\n]+)|fontWeight\s*:\s*['\"]?(\w+)", re.I)
SIZE = re.compile(r"(\d+(?:\.\d+)?)px(?:/[\d.]+\w*)?\s")
GOOGLE = re.compile(r"fonts\.googleapis\.com/css2?\?family=([^&\"':]+)")
COLOR = re.compile(r"#(?:[0-9a-f]{8}|[0-9a-f]{6}|[0-9a-f]{3,4})\b|rgba?\([^)]*\)|hsla?\([^)]*\)", re.I)
BORDER = re.compile(r"(?<![-\w])border(?:-top|-right|-bottom|-left)?\s*:\s*([^;}\"'\n]+)", re.I)
PILL = re.compile(r"border-radius\s*:\s*(\d+)px", re.I)
EM_DASH = re.compile(r"—|&mdash;|&#8212;|\\u2014")
BLACK_WHITE = {"#000", "#000000", "#fff", "#ffffff"}


def blank(text: str, pattern: str) -> str:
    """Replace each match with spaces, keeping newlines so line numbers stay right."""
    return re.sub(pattern, lambda m: re.sub(r"[^\n]", " ", m.group(0)), text, flags=re.S)


def banned(family: str) -> bool:
    name = family.strip().strip("\"'").lower()
    if name.startswith("var(") or not name:
        return False
    return (name in BANNED or name.startswith(("inter ", "geist")) or bool(re.search(r"\bmono\b", name))
            or name.endswith(" code"))


def shorthand_parts(value: str) -> tuple[str | None, str | None, str]:
    """Split a `font:` shorthand into (weight, size in px, family list)."""
    m = re.search(r"(\d+(?:\.\d+)?)(px|em|rem|%)(?:/\S+)?\s+(.+)$", value.strip())
    if not m:
        return None, None, ""
    before = value[:m.start()].split()
    weight = next((w for w in before if re.fullmatch(r"\d{3}|bold|bolder|lighter|normal", w)), None)
    return weight, m.group(1) if m.group(2) == "px" else None, m.group(3)


def check(path: Path, brand: bool) -> tuple[list[str], dict[str, set]]:
    raw = path.read_text(errors="replace")
    text = blank(raw, r"<!--.*?-->")
    no_faces = blank(text, r"@font-face\s*\{[^}]*\}")
    line = lambda pos: text.count("\n", 0, pos) + 1  # noqa: E731
    fails: list[str] = []
    seen: dict[str, set] = {"sizes": set(), "colors": set(), "borders": set(), "pills": set()}

    families = [(m.start(), m.group(1)) for m in FAMILY.finditer(text)]
    for m in SHORTHAND.finditer(no_faces):
        weight, size, fams = shorthand_parts(m.group(1))
        families.append((m.start(), fams))
        if size:
            seen["sizes"].add(size)
        if weight and weight not in ALLOWED_WEIGHTS and not brand:
            fails.append(f"{path.name}:{line(m.start())}  weight {weight} (use 400 or 700)")
    families += [(m.start(), m.group(1).replace("+", " ")) for m in GOOGLE.finditer(text)]
    if not brand:
        for pos, value in families:
            for fam in value.split(","):
                if banned(fam):
                    fails.append(f"{path.name}:{line(pos)}  banned font: {fam.strip()}")
        for m in WEIGHT.finditer(no_faces):
            weight = (m.group(1) or m.group(2)).strip().lower()
            if weight not in ALLOWED_WEIGHTS:
                fails.append(f"{path.name}:{line(m.start())}  weight {weight} (use 400 or 700)")
    for m in EM_DASH.finditer(text):
        fails.append(f"{path.name}:{line(m.start())}  em dash in on-screen text")

    seen["sizes"] |= {m.group(1) for m in re.finditer(r"font-size\s*:\s*(\d+(?:\.\d+)?)px", text, re.I)}
    for m in COLOR.finditer(no_faces):
        c = m.group(0).lower().replace(" ", "")
        if c not in BLACK_WHITE:
            seen["colors"].add(c)
    seen["borders"] = {f"{line(m.start())}" for m in BORDER.finditer(text)
                       if m.group(1).strip().lower() not in {"0", "none", "0px"}}
    seen["pills"] = {f"{line(m.start())}" for m in PILL.finditer(text) if int(m.group(1)) >= 999}
    return fails, seen


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("project", help="a project folder, or one HTML file")
    p.add_argument("--brand", action="store_true",
                   help="a client brand kit sets the fonts and weights; skip those checks")
    args = p.parse_args()

    target = Path(args.project).expanduser()
    if target.is_file():
        files = [target]
    elif target.is_dir():
        files = [f for f in [target / "index.html", *sorted((target / "compositions").rglob("*.html"))] if f.exists()]
    else:
        sys.exit(f"{target} is not a folder or a file")
    if not files:
        sys.exit(f"no index.html or compositions/*.html in {target}")

    fails: list[str] = []
    totals: dict[str, set] = {"sizes": set(), "colors": set(), "borders": set(), "pills": set()}
    for f in files:
        file_fails, seen = check(f, args.brand)
        fails += file_fails
        for key, values in seen.items():
            totals[key] |= {f"{f.name}:{v}" for v in values} if key in ("borders", "pills") else values

    print(f"style check: {target} ({len(files)} file{'s' * (len(files) != 1)}){' with --brand' * args.brand}")
    for f in fails:
        print(f"FAIL  {f}")
    sizes = sorted(totals["sizes"], key=float)
    print(f"info  type sizes: {len(sizes)} ({', '.join(s + 'px' for s in sizes) or 'none'}). "
          "House graphics use 4 or fewer; a rebuilt product UI is exempt.")
    print(f"info  colors: {len(totals['colors'])} besides black and white. House style: 2 colors and 3 shades, "
          "or the brand's.")
    print(f"info  borders: {len(totals['borders'])}. Pill radii (999px or more): {len(totals['pills'])}.")
    if fails:
        print(f"{len(fails)} problem{'s' * (len(fails) != 1)}. Fix them, or add --brand if a client brand kit "
              "sets the fonts.")
        sys.exit(1)
    print("passed")


if __name__ == "__main__":
    main()

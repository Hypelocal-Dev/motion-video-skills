#!/usr/bin/env python3
"""Find and fetch rights-safe b-roll, images and period music for a video project.

Four sources, and only these:
  prelinger  The Internet Archive's Prelinger films: ads, educational and industrial
             films, home movies. Most are public domain.
  78         The Internet Archive's 78rpm records (Great 78 Project), for period music.
  images     Photos, prints and art from 7 approved libraries, through Openverse:
             Wikimedia Commons, Europeana, Smithsonian, The Met, Rijksmuseum, NYPL and
             NASA. Only files marked CC0 or Public Domain Mark.
  nasa       NASA's Image and Video Library: full-size images and video.

`get` saves the file, or a trimmed clip of it, into the project's assets/archive/ and
adds a credit line to NOTES.md. It refuses a file outside these rules.

78s: a US recording enters the public domain 100 years after the end of its publication
year, so `search 78` only returns records from that cutoff or earlier, and `get` refuses
later ones unless you pass --allow-later.

NASA: a file whose credit names anyone besides NASA (a university, another space agency)
needs a rights check on its page. `get` refuses it until you pass --checked.

Examples:
  archive_media.py search prelinger "traffic safety" --years 1940-1960
  archive_media.py search 78 charleston
  archive_media.py search images lighthouse --library met,wikimedia --shape wide
  archive_media.py search nasa "apollo launch" --type video
  archive_media.py files WeDriver1936
  archive_media.py files nasa:as11-40-5903
  archive_media.py get WeDriver1936 ~/videos/spring-launch --start 42 --end 48
  archive_media.py get ov:a9bb0428-d59a-4d66-9df9-495803e40f14 ~/videos/spring-launch --name honfleur
  archive_media.py get nasa:as11-40-5903 ~/videos/spring-launch --name aldrin
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import quote, urlencode

from _audio import ffmpeg_time, require

API = "https://archive.org"
OPENVERSE = "https://api.openverse.org/v1"
NASA_API = "https://images-api.nasa.gov"
UA = {"User-Agent": "motion-video-skills (archive_media.py)"}
COLLECTIONS = {"prelinger": "prelinger", "78": "georgeblood"}
FIELDS = ["identifier", "title", "date", "year", "creator", "runtime", "licenseurl", "mediatype"]
# Best file format first. Original FLAC beats the MP3 derivative; h.264 MP4 plays everywhere.
VIDEO_FORMATS = ["h.264", "h.264 IA", "MPEG4", "512Kb MPEG4", "Ogg Video", "MPEG2"]
AUDIO_FORMATS = ["24bit Flac", "Flac", "VBR MP3", "128Kbps MP3", "Ogg Vorbis"]

# The approved public-domain libraries that Openverse indexes, by Openverse source name.
# Smithsonian has one source per museum, so its sources match by prefix.
LIBRARIES = {"wikimedia": "Wikimedia Commons", "europeana": "Europeana", "smithsonian": "Smithsonian",
             "met": "The Met", "rijksmuseum": "Rijksmuseum", "nypl": "New York Public Library", "nasa": "NASA"}
OPEN_LICENSES = {"cc0": "CC0", "pdm": "Public Domain Mark"}
OPENVERSE_MAX_ROWS = 20  # the most Openverse returns per page without a key
# Credits that name only NASA and its own centers. Anything else needs a rights check.
NASA_CREDITS = {"nasa", "jpl", "jpl-caltech", "caltech", "gsfc", "jsc", "ksc", "msfc", "larc", "grc", "arc",
                "afrc", "ssc"}
NASA_VIDEO_FILES = ["~orig.mp4", "~large.mp4", "~medium.mp4", "~small.mp4", "~mobile.mp4"]
NASA_IMAGE_FILES = ["~orig.jpg", "~orig.png", "~orig.tif", "~large.jpg", "~large.png", "~medium.jpg"]
BROWSER_IMAGES = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp", "image/gif": ".gif"}
MAX_IMAGE_WIDTH = 3840  # wide enough for a 2x push-in on a 1920 frame


def last_public_year() -> int:
    return date.today().year - 101


def fetch_json(url: str) -> Any:
    req = urllib.request.Request(url, headers=UA)
    host = url.split("/")[2]
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 429:
            sys.exit(f"{host} says too many requests. Wait a minute and try again. Openverse allows "
                     "100 searches a minute and 1,000 a day without a key.")
        if e.code == 404:
            sys.exit(f"{host} has no such item (404). Check the id.")
        sys.exit(f"{host} answered {e.code}. Try again, or check the id.")
    except (urllib.error.URLError, TimeoutError) as e:
        sys.exit(f"Couldn't reach {host}: {e}. Check the network and try again.")
    except ValueError:
        sys.exit(f"{host} didn't answer with data (it may be showing a bot check). Try again later.")


def first(value) -> str:
    if isinstance(value, list):
        return ", ".join(str(v) for v in value[:3])
    return "" if value is None else str(value)


def year_of(meta: dict) -> int | None:
    m = re.match(r"\d{4}", first(meta.get("date")) or first(meta.get("year")))
    return int(m.group()) if m else None


def seconds(length) -> float | None:
    if length in (None, ""):
        return None
    try:
        parts = [float(p) for p in str(length).split(":")]
    except ValueError:
        return None
    total = 0.0
    for p in parts:
        total = total * 60 + p
    return total


def fmt_len(s: float | None) -> str:
    return "" if s is None else f"{int(s // 60)}:{int(s % 60):02d}"


def is_78(meta: dict) -> bool:
    cols = meta.get("collection") or []
    cols = [cols] if isinstance(cols, str) else cols
    return "78rpm" in cols or "georgeblood" in cols


def rights(meta: dict) -> str:
    if is_78(meta):
        y = year_of(meta)
        if y is None:
            return "date unknown, check before use"
        return "public domain (US)" if y <= last_public_year() else f"not public domain until {y + 101}"
    lic = meta.get("licenseurl")
    if not lic:
        return "no license listed, check before use"
    if "publicdomain" in lic:
        return "public domain"
    return lic


def split_id(identifier: str) -> tuple[str, str]:
    """Split `ov:<id>` and `nasa:<id>` from a bare Internet Archive identifier."""
    kind, sep, rest = identifier.partition(":")
    if sep and kind in ("ov", "nasa") and rest:
        return kind, rest
    return "ia", identifier


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "file"


# ---------------------------------------------------------------- Openverse and NASA

def library_of(source: str) -> str | None:
    """The approved library an Openverse source belongs to, or None."""
    if source.startswith("smithsonian_"):
        return "smithsonian"
    return source if source in LIBRARIES else None


def parse_libraries(value: str | None) -> list[str]:
    if not value:
        return list(LIBRARIES)
    libs = [v.strip().lower() for v in value.split(",") if v.strip()]
    unknown = [v for v in libs if v not in LIBRARIES]
    if unknown:
        sys.exit(f"Unknown library: {', '.join(unknown)}. Use any of: {', '.join(LIBRARIES)}.")
    return libs


def openverse_sources(libs: list[str]) -> str:
    """Openverse source names for the chosen libraries."""
    names = [lib for lib in libs if lib != "smithsonian"]
    if "smithsonian" in libs:
        names += [s["source_name"] for s in fetch_json(f"{OPENVERSE}/images/stats/")
                  if s["source_name"].startswith("smithsonian_")]
    return ",".join(names)


def openverse_image(image_id: str) -> dict:
    return fetch_json(f"{OPENVERSE}/images/{quote(image_id)}/")


def openverse_status(r: dict) -> str | None:
    """Why an Openverse image is refused, or None when it passes."""
    if not library_of(r.get("source", "")):
        return f"it comes from {r.get('source')}, which isn't one of the approved libraries"
    if r.get("license") not in OPEN_LICENSES:
        return f"its license is {r.get('license', '?').upper()} {r.get('license_version') or ''}".rstrip() + \
            ", not CC0 or Public Domain Mark"
    return None


def nasa_item(nasa_id: str) -> dict:
    items = fetch_json(f"{NASA_API}/search?{urlencode({'nasa_id': nasa_id})}")["collection"]["items"]
    if not items:
        sys.exit(f"No NASA item called {nasa_id}. Search with `search nasa`.")
    return items[0]["data"][0]


def nasa_files(nasa_id: str) -> list[str]:
    hrefs = [i["href"] for i in fetch_json(f"{NASA_API}/asset/{quote(nasa_id)}")["collection"]["items"]]
    return [h.replace("http://", "https://", 1) for h in hrefs]


def nasa_credit(data: dict) -> str:
    return (data.get("secondary_creator") or "").strip()


def nasa_only(credit: str) -> bool:
    """True when a NASA credit names only NASA and its own centers."""
    parts = [p.strip().lower() for p in re.split(r"[/,;]|\band\b", credit) if p.strip()]
    return all(p in NASA_CREDITS or p.startswith(("nasa ", "nasa's ")) for p in parts)


def nasa_status(data: dict) -> str:
    credit = nasa_credit(data)
    return "not copyrighted (NASA)" if nasa_only(credit) else f"check rights: the credit names {credit}"


# ---------------------------------------------------------------- search

def search_archive(args: argparse.Namespace) -> None:
    q = f"collection:{COLLECTIONS[args.collection]} AND ({args.query})"
    lo, hi = None, None
    if args.years:
        lo, _, hi = args.years.partition("-")
        hi = hi or lo
    if args.collection == "78" and not args.allow_later:
        hi = str(min(int(hi), last_public_year())) if hi else str(last_public_year())
    if lo or hi:
        q += f" AND date:[{lo or '1800'}-01-01 TO {hi or '2100'}-12-31]"
    params = [("q", q), ("rows", args.rows), ("output", "json"), ("sort[]", args.sort)]
    params += [("fl[]", f) for f in FIELDS]
    docs = fetch_json(f"{API}/advancedsearch.php?{urlencode(params)}")["response"]["docs"]
    if not docs:
        print("Nothing found. Try broader words or a wider --years range.")
        return
    if args.collection == "78" and not args.allow_later:
        print(f"Records from {last_public_year()} or earlier (US public domain).\n")
    for d in docs:
        if args.collection == "78":
            d["collection"] = ["georgeblood"]
        line = f"{first(d.get('date'))[:10] or first(d.get('year')) or '????'}  {first(d.get('title'))}"
        if d.get("creator"):
            line += f"  ({first(d['creator'])})"
        if d.get("runtime"):
            line += f"  {d['runtime']}"
        print(line)
        print(f"    {d['identifier']}  [{rights(d)}]")
        print(f"    {API}/details/{d['identifier']}")


def search_images(args: argparse.Namespace) -> None:
    libs = parse_libraries(args.library)
    params = {"q": args.query, "license": "cc0,pdm", "source": openverse_sources(libs),
              "page_size": max(1, min(args.rows, OPENVERSE_MAX_ROWS))}
    if args.shape:
        params["aspect_ratio"] = args.shape
    results = [r for r in fetch_json(f"{OPENVERSE}/images/?{urlencode(params)}").get("results", [])
               if openverse_status(r) is None]
    if not results:
        print("Nothing found. Openverse matches every word, so try one or two plain words."
              + (" --shape also skips images of unknown size." if args.shape else ""))
        return
    for r in results:
        size = f"{r['width']}x{r['height']}" if r.get("width") and r.get("height") else "size unknown"
        line = f"{LIBRARIES[library_of(r['source'])]}  {r.get('title') or 'Untitled'}"
        if r.get("creator"):
            line += f"  ({r['creator']})"
        print(line)
        print(f"    ov:{r['id']}  [{OPEN_LICENSES[r['license']]}]  {size}")
        print(f"    {r.get('foreign_landing_url') or r['url']}")


def search_nasa(args: argparse.Namespace) -> None:
    params = {"q": args.query, "media_type": args.type, "page_size": max(1, args.rows)}
    if args.years:
        lo, _, hi = args.years.partition("-")
        params.update(year_start=lo, year_end=hi or lo)
    items = fetch_json(f"{NASA_API}/search?{urlencode(params)}")["collection"]["items"][:args.rows]
    if not items:
        print("Nothing found. Try other words, or the other --type.")
        return
    for it in items:
        d = it["data"][0]
        print(f"{(d.get('date_created') or '????')[:10]}  {d.get('title', '')}  ({d.get('center', 'NASA')})")
        ref = f"nasa:{d['nasa_id']}"
        print(f"    {json.dumps(ref) if ' ' in ref else ref}  [{nasa_status(d)}]")
        print(f"    https://images.nasa.gov/details/{quote(d['nasa_id'])}")


def cmd_search(args: argparse.Namespace) -> None:
    if args.library and args.collection != "images":
        sys.exit("--library works with `search images` only.")
    if args.shape and args.collection != "images":
        sys.exit("--shape works with `search images` only.")
    {"images": search_images, "nasa": search_nasa}.get(args.collection, search_archive)(args)


# ---------------------------------------------------------------- files

def item(identifier: str) -> dict:
    data = fetch_json(f"{API}/metadata/{quote(identifier)}")
    if not data.get("metadata"):
        sys.exit(f"No item called {identifier} on archive.org")
    return data


def media_files(data: dict) -> list[dict]:
    order = VIDEO_FORMATS + AUDIO_FORMATS
    files = [f for f in data["files"] if f.get("format") in order]
    return sorted(files, key=lambda f: order.index(f["format"]))


def cmd_files(args: argparse.Namespace) -> None:
    kind, ident = split_id(args.identifier)
    if kind == "ov":
        r = openverse_image(ident)
        refused = openverse_status(r)
        print(f"{r.get('title') or 'Untitled'}{'  (' + r['creator'] + ')' if r.get('creator') else ''}")
        print(f"Library: {LIBRARIES.get(library_of(r.get('source', '')) or '', r.get('source'))}")
        print(f"Rights: {'refused, ' + refused if refused else OPEN_LICENSES[r['license']]}")
        if r.get("width") and r.get("height"):
            print(f"Size: {r['width']}x{r['height']}")
        print(f"Page: {r.get('foreign_landing_url')}\nFile: {r.get('url')}")
        return
    if kind == "nasa":
        d = nasa_item(ident)
        print(f"{d.get('title', '')}  ({(d.get('date_created') or '')[:10]}, {d['media_type']})")
        print(f"Rights: {nasa_status(d)}\n")
        for href in nasa_files(ident):
            print(f"  {href.rsplit('/', 1)[-1]}")
        return
    data = item(ident)
    meta = data["metadata"]
    print(f"{first(meta.get('title'))}  ({first(meta.get('date')) or first(meta.get('year'))})")
    print(f"Rights: {rights(meta)}\n")
    for f in media_files(data):
        size = int(f.get("size") or 0) / 1e6
        print(f"  {f['format']:<12} {fmt_len(seconds(f.get('length'))):>6}  {size:7.1f} MB  {f['name']}")
    thumbs = [f["name"] for f in data["files"] if f.get("format") == "Thumbnail"]
    if thumbs:
        print(f"\n{len(thumbs)} thumbnails, e.g. {API}/download/{quote(ident)}/{quote(thumbs[0])}")


# ---------------------------------------------------------------- get

def download(url: str, dest: Path, tries: int = 3) -> str:
    """Save url to dest and return its content type."""
    for attempt in range(1, tries + 1):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r, dest.open("wb") as fh:
                shutil.copyfileobj(r, fh)
                return r.headers.get_content_type()
        except (urllib.error.URLError, TimeoutError) as e:
            # File servers return the odd 5xx; a retry usually lands.
            if attempt == tries:
                sys.exit(f"Download failed after {tries} tries: {e}")
            time.sleep(2 * attempt)
    return ""


def convert(src: str, out: Path, is_video: bool, start: float | None, end: float | None) -> bool:
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y"]
    if src.startswith("http"):
        cmd += ["-user_agent", UA["User-Agent"]]
    if start is not None:
        cmd += ["-ss", ffmpeg_time(start)]
    cmd += ["-i", src]
    if end is not None:
        cmd += ["-t", ffmpeg_time(end - (start or 0))]
    if is_video:
        # Re-encode so the cut lands on the exact frame. Archival sound is usually noise, so drop it.
        cmd += ["-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-an", str(out)]
    else:
        cmd += ["-ar", "48000", "-ac", "2", str(out)]
    return subprocess.run(cmd).returncode == 0 and out.exists() and out.stat().st_size > 0


def image_width(path: Path) -> int:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout.strip()
    return int(out) if out.isdigit() else 0


def save_image(url: str, out_dir: Path, name: str) -> Path:
    """Download an image. Keep it as is when a browser can show it and it's 3840 px wide or less.
    Otherwise convert it to JPEG (PNG stays PNG) and scale it down to 3840 px wide."""
    raw = out_dir / f".{name}.download"
    try:
        ext = BROWSER_IMAGES.get(download(url, raw))
        width = image_width(raw)
        if ext == ".gif" or (ext and width <= MAX_IMAGE_WIDTH):
            out = out_dir / f"{name}{ext}"
            raw.replace(out)
            return out
        out = out_dir / f"{name}{'.png' if ext == '.png' else '.jpg'}"
        cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(raw), "-frames:v", "1",
               "-vf", f"scale='min({MAX_IMAGE_WIDTH},iw)':-2", "-q:v", "2", str(out)]
        if subprocess.run(cmd).returncode != 0 or not out.exists():
            sys.exit(f"ffmpeg couldn't read the image at {url}. Pick another one.")
        return out
    finally:
        raw.unlink(missing_ok=True)


def add_credit(root: Path, line: str) -> None:
    notes = root / "NOTES.md"
    text = notes.read_text() if notes.exists() else ""
    if "## Archival sources" not in text:
        text += ("\n" if text and not text.endswith("\n\n") else "") + "## Archival sources\n\n"
    notes.write_text(text + line)


def out_name(args: argparse.Namespace, fallback: str) -> str:
    """The output file name without extension: --name, checked, or a slug of the fallback."""
    if args.name is None:
        return slug(fallback)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", args.name) or ".." in args.name:
        sys.exit(f"--name {args.name!r} isn't a plain file name. Use letters, numbers, dots, dashes and underscores.")
    return args.name


def span_of(args: argparse.Namespace) -> str:
    if args.start is None and args.end is None:
        return ""
    return f", {args.start or 0}s to {args.end if args.end is not None else 'end'}s of the source"


def get_openverse(root: Path, image_id: str, args: argparse.Namespace) -> None:
    r = openverse_image(image_id)
    refused = openverse_status(r)
    if refused:
        sys.exit(f"ov:{image_id} is refused: {refused}. Pick another image.")
    out_dir = root / "assets" / "archive"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = save_image(r["url"], out_dir, out_name(args, r.get("title") or image_id))
    lib = LIBRARIES[library_of(r["source"])]
    status = OPEN_LICENSES[r["license"]]
    add_credit(root, f"- `assets/archive/{out.name}`: {r.get('title') or 'Untitled'}"
                     f"{', ' + r['creator'] if r.get('creator') else ''}. {lib}, "
                     f"{r.get('foreign_landing_url') or r['url']}. Rights: {status} (found through Openverse).\n")
    print(f"Saved {out.relative_to(root)}  [{status}, {lib}]")


def get_nasa(root: Path, nasa_id: str, args: argparse.Namespace) -> None:
    d = nasa_item(nasa_id)
    status = nasa_status(d)
    if not nasa_only(nasa_credit(d)):
        if not args.checked:
            sys.exit(f"nasa:{nasa_id}: {status}. Read https://images.nasa.gov/details/{quote(nasa_id)}, "
                     "then pass --checked if the rights allow this use.")
        status = f"credit names {nasa_credit(d)}; rights checked by hand"
    hrefs = nasa_files(nasa_id)
    is_video = d["media_type"] == "video"
    if args.file:
        picks = [h for h in hrefs if h.rsplit("/", 1)[-1] == args.file]
    else:
        order = NASA_VIDEO_FILES if is_video else NASA_IMAGE_FILES
        picks = sorted((h for h in hrefs if any(h.endswith(s) for s in order)),
                       key=lambda h: next(i for i, s in enumerate(order) if h.endswith(s)))
    if not picks:
        sys.exit(f"No usable file in nasa:{nasa_id}. Run `files nasa:{nasa_id}` and pass one with --file.")
    out_dir = root / "assets" / "archive"
    out_dir.mkdir(parents=True, exist_ok=True)
    name = out_name(args, d.get("title") or nasa_id)
    if is_video:
        out = out_dir / f"{name}.mp4"
        if not convert(picks[0], out, True, args.start, args.end):
            sys.exit(f"ffmpeg couldn't read {picks[0].rsplit('/', 1)[-1]}. Try another file with --file.")
    else:
        out = save_image(picks[0], out_dir, name)
    credit = nasa_credit(d) or "NASA"
    add_credit(root, f"- `assets/archive/{out.name}`: {d.get('title', '')} ({(d.get('date_created') or '')[:10]}), "
                     f"{credit}{span_of(args) if is_video else ''}. https://images.nasa.gov/details/{quote(nasa_id)}. "
                     f"Rights: {status}.\n")
    print(f"Saved {out.relative_to(root)}  [{status}]")


def get_archive(root: Path, identifier: str, args: argparse.Namespace) -> None:
    data = item(identifier)
    meta = data["metadata"]
    status = rights(meta)
    if is_78(meta) and not status.startswith("public domain") and not args.allow_later:
        sys.exit(f"{identifier}: {status}. Pick an earlier record, or pass --allow-later if you have a license.")

    files = media_files(data)
    if args.file:
        files = [f for f in data["files"] if f["name"] == args.file]
    if not files:
        sys.exit(f"No playable file in {identifier}. Run `files` to see what's there.")
    src = files[0]

    out_dir = root / "assets" / "archive"
    out_dir.mkdir(parents=True, exist_ok=True)
    is_video = src["format"] in VIDEO_FORMATS
    ext = ".mp4" if is_video else ".wav"
    name = out_name(args, identifier)
    out = out_dir / f"{name}{ext}"

    url = f"{API}/download/{quote(identifier)}/{quote(src['name'])}"
    trimmed = args.start is not None or args.end is not None
    # A clip is cut straight from the URL, which reads only the part it needs. If the
    # server won't seek, or for whole files, download first.
    if not (trimmed and convert(url, out, is_video, args.start, args.end)):
        raw = out_dir / f".{name}.download{Path(src['name']).suffix}"
        print(f"Downloading {src['name']} ({int(src.get('size') or 0) / 1e6:.0f} MB)...", file=sys.stderr)
        try:
            download(url, raw)
            if not convert(str(raw), out, is_video, args.start, args.end):
                sys.exit(f"ffmpeg couldn't read {src['name']}. Try another file with --file.")
        finally:
            raw.unlink(missing_ok=True)

    add_credit(root, f"- `assets/archive/{out.name}`: {first(meta.get('title'))}"
                     f" ({first(meta.get('date')) or first(meta.get('year')) or 'undated'})"
                     f"{', ' + first(meta.get('creator')) if meta.get('creator') else ''}{span_of(args)}."
                     f" {API}/details/{identifier}. Rights: {status}.\n")
    print(f"Saved {out.relative_to(root)}  [{status}]")


def cmd_get(args: argparse.Namespace) -> None:
    root = Path(args.project).expanduser().resolve()
    if not (root / "index.html").exists():
        sys.exit(f"{root} is not a video project (no index.html)")
    require("ffmpeg")
    require("ffprobe")
    kind, ident = split_id(args.identifier)
    {"ov": get_openverse, "nasa": get_nasa}.get(kind, get_archive)(root, ident, args)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("search", help="search Prelinger films, 78rpm records, approved image libraries or NASA")
    s.add_argument("collection", choices=[*COLLECTIONS, "images", "nasa"])
    s.add_argument("query", help="words to search for; for prelinger and 78, also an archive.org query")
    s.add_argument("--years", help="prelinger, 78 and nasa: a year or range, e.g. 1950 or 1940-1960")
    s.add_argument("--rows", type=int, default=10)
    s.add_argument("--sort", default="downloads desc", help="prelinger and 78: e.g. 'downloads desc' or 'date asc'")
    s.add_argument("--allow-later", action="store_true", help="78s: include records still under copyright")
    s.add_argument("--library", help=f"images: some of {', '.join(LIBRARIES)} (default: all)")
    s.add_argument("--shape", choices=["wide", "tall", "square"], help="images: the picture's shape")
    s.add_argument("--type", choices=["image", "video"], default="image", help="nasa: images or video")
    s.set_defaults(func=cmd_search)

    f = sub.add_parser("files", help="show an item's files and rights")
    f.add_argument("identifier", help="an archive.org identifier, ov:<id> or nasa:<id>")
    f.set_defaults(func=cmd_files)

    g = sub.add_parser("get", help="download an item, or a clip of it, into the project's assets/archive/")
    g.add_argument("identifier", help="an archive.org identifier, ov:<id> or nasa:<id>")
    g.add_argument("project")
    g.add_argument("--start", type=float, help="video and audio: clip start in source seconds")
    g.add_argument("--end", type=float, help="video and audio: clip end in source seconds")
    g.add_argument("--file", help="a specific file name from `files` (default: the best one)")
    g.add_argument("--name", help="output name without extension")
    g.add_argument("--allow-later", action="store_true", help="78s: fetch a record still under copyright")
    g.add_argument("--checked", action="store_true",
                   help="nasa: you read the item's page and its credit allows this use")
    g.set_defaults(func=cmd_get)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

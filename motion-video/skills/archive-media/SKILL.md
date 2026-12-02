---
name: archive-media
description: Find rights-safe b-roll, images, music and other assets for a video and bring them into the project with a credit. Scans the project's own files, Envato (through its search connector; a person licenses and downloads each item) and approved public-domain sources: images from Wikimedia Commons, Europeana, the Smithsonian, The Met, the Rijksmuseum, NYPL and NASA, NASA video, Prelinger films and 78rpm records. Use whenever someone asks for b-roll, stock footage, stock photos, images, pictures, art, illustrations, music, sound effects or other assets to put in a video; wants archival, vintage, retro, newsreel, museum or space material; or a note in the video editor asks for any of these.
---

# Archive media

Scripts are in `<base dir>/../../scripts` (call it `$MV`). The tool for the public-domain
sources is `$MV/archive_media.py`. It needs Python and ffmpeg, and no account or key.

## The rule

Third-party media in a video comes from three places only:

1. **The project's own files:** the person's footage, `brand/` and `assets/incoming/`.
2. **Envato:** items a person licensed to this project on Envato's site.
3. **The approved public-domain sources** below.

Never take images, footage or music from a general web search, an image search or social
media. If nothing in these places fits, say so and suggest a design without the asset.

## Scan for assets

When someone asks for b-roll or an asset, check the project's own files first. Then pick
sources by what the shot needs:

| The shot needs | Search |
| --- | --- |
| Modern people, places, products, lifestyle, stock video, music or sound effects | Envato |
| History, art, maps, vintage ads, old photos, nature, science | `images` |
| Space, rockets, Earth from orbit, mission footage | `nasa` |
| Old film footage, 1930s to 1970s | `prelinger` |
| Period music, 1900s to 1950s | `78` |

For one or two slots, fetch the best find and say what you picked and why. For more
slots, or when the look is a matter of taste, show 3 to 5 finds per slot first: title,
source, license and link. Give each slot the time and the area of the frame it fills.

## Envato

Envato is the paid source for modern stock. Its search connector (the `envato` MCP
server) searches the catalog and returns links. It can't download or license anything.

If the connector's tools aren't in the session, say so and give the setup command. Then
carry on with the public-domain sources:

```bash
claude mcp add --transport http envato https://mcp.envato.com/mcp --scope user
```

1. Search with the tool that matches the asset: `search_stock_video`, `search_photos`,
   `search_music`, `search_sound_effects` or `search_graphics`. Use its filters for
   orientation, resolution and length.
2. List the finds with their Envato links.
3. Ask the person to download each one on Envato, licensed to the client's project name,
   and to put the files in the project's `assets/incoming/`.
4. When the files arrive, copy what you use into `assets/`. Add a line for each one to
   `NOTES.md` under **Licensed sources**: the file, the Envato title and link, the
   project name on the license, and the date.

Never download from Envato yourself. Use no scripts, no third-party "Envato downloader"
tools or APIs, and no scraping. Envato's terms ban them, and a breach can cost the
account and the licenses it holds. Never put an Envato preview in a render. Previews
aren't licensed.

## Public-domain sources

`get` checks the rights, saves the file into `assets/archive/` and writes a credit line
to `NOTES.md` under **Archival sources**. Keep those lines. They are the record if a
client or platform asks where a file came from.

### Images from the approved libraries

`images` searches 7 libraries through Openverse: Wikimedia Commons (`wikimedia`),
Europeana (`europeana`), the Smithsonian (`smithsonian`), The Met (`met`), the Rijksmuseum
(`rijksmuseum`), the New York Public Library (`nypl`) and NASA (`nasa`). It returns only
files marked CC0 or Public Domain Mark. `get` refuses anything else.

```bash
$MV/archive_media.py search images lighthouse
$MV/archive_media.py search images windmill --library rijksmuseum,met --shape wide
$MV/archive_media.py files ov:a9bb0428-d59a-4d66-9df9-495803e40f14
$MV/archive_media.py get ov:a9bb0428-d59a-4d66-9df9-495803e40f14 <project> --name honfleur
```

- Openverse matches every word, so search with one or two plain words, such as
  "kitchen" or "farm 1930s". `--shape` also skips images of unknown size.
- Wikimedia Commons is the largest library, so it fills most result lists. Use
  `--library` to reach the others.
- Openverse allows 100 searches a minute and 1,000 a day without a key.
- `get` keeps an image as it is when it's 3,840 px wide or less. It scales a wider image
  down to 3,840 px and converts a format the browser can't show to JPEG.

Two of the approved libraries have no search here. The Library of Congress blocks
scripts with a bot check, and the National Gallery of Art has no search API. Many of
their public-domain images are on Wikimedia Commons, so search there. Or ask the person
to download a file from loc.gov or nga.gov and put it in `assets/incoming/`.

### NASA images and video

`nasa` searches NASA's Image and Video Library at full size, video included.

```bash
$MV/archive_media.py search nasa "apollo launch" --type video
$MV/archive_media.py search nasa "earth from orbit" --years 2015-2025
$MV/archive_media.py get nasa:as11-40-5903 <project> --name aldrin
$MV/archive_media.py get "nasa:Apollo 14 Launch Coverage" <project> --start 120 --end 124 --name launch
```

Some NASA ids contain spaces. Keep the quotes from the search output.

NASA's own work isn't copyrighted, but a file can credit other people too, such as a
university or the European Space Agency. `search` marks those "check rights", and `get`
refuses them until you read the item's page and pass `--checked`.

### Prelinger films and 78rpm records

- **Prelinger** (`prelinger`): about 2,000 ephemeral films from 1903 to the 1980s, such
  as ads, driver's ed, industrial films and home movies. Most are public domain. Use items
  marked public domain. If an item says "no license listed", read its page first.
- **78rpm** (`78`): shellac records from the Great 78 Project, mostly 1900s to 1950s, with
  dance bands, jazz, ragtime, novelty songs and spoken word. In the US a recording enters
  the public domain 100 years after the end of its publication year. `search 78` returns
  only records old enough. `get` refuses later ones unless you pass `--allow-later`. Pass
  it only when the person says they hold a license.

```bash
$MV/archive_media.py search prelinger "kitchen appliances" --years 1950-1962
$MV/archive_media.py search 78 "fox trot" --rows 20
$MV/archive_media.py search prelinger 'subject:"Automobiles"'
```

Results are sorted by downloads, which surfaces the better-known, better-scanned items.
`--sort "date asc"` sorts by date instead. Search words match titles, descriptions and
subjects, so describe what's on screen ("assembly line", "family dinner") rather than
the mood.

Then look before you cut:

```bash
$MV/archive_media.py files WeDriver1936
```

This lists the video or audio files with their lengths and a thumbnail link. For a
film, find the shot. Fetch a low-res copy, run `$MV/contact_sheet.py` on it with
`--count 40`, and read the sheet to pick start and end times.

```bash
$MV/archive_media.py get WeDriver1936 /tmp/look --file WeDriver1936_512kb.mp4 --name look
```

`/tmp/look` needs an `index.html`, so use a scratch project, or fetch into the real
project and delete the preview afterwards. For a 78, listen to it, or read its
`_whisper_asr.json` to find where the singing starts, since the band intro is often the
usable part.

## Rights beyond copyright

Public domain and CC0 cover copyright only. Check these before a file goes into an ad:

- **People:** a recognizable person can have publicity rights. In an ad, pick a shot with
  no recognizable faces, or ask the person whether they hold a release.
- **Logos and trademarks** in a picture stay protected. Crop them out or pick another
  shot.
- **NASA:** never use the NASA insignia, logotype or seal. Never imply that NASA endorses
  a product. Current NASA astronauts can't appear in an ad. A former astronaut or an
  estate must give permission first. Credit NASA.
- **Envato:** a license covers one project. Reusing an item in a new project needs a new
  download and license.

## Cut it in

```bash
$MV/archive_media.py get WeDriver1936 <project> --start 42 --end 46 --name drivers
$MV/archive_media.py get 78_charleston-mad_n-m-l-dance-orchestra_gbia0039051b <project> --start 8 --end 38 --name bed
```

A clip with `--start`/`--end` is cut straight from the URL, so a few seconds out of a
long film take a few seconds. Video comes out as H.264 MP4 without sound. Audio comes
out as 48kHz stereo WAV. Images keep their format, or become JPEG. All of them land in
`assets/archive/`.

- **Film b-roll:** a `<video>` with `class="clip"`, `muted`, `data-start`,
  `data-duration` and its own `data-track-index`, placed like any other clip. Old film is
  4:3 and soft. Crop it with `object-fit: cover` inside a frame, or keep the 4:3 and
  design around it. Grain and gate weave are part of the look, so don't over-sharpen.
  Prelinger films are often sped up or slowed down. If motion looks wrong, set
  `playbackRate` or retime with ffmpeg `setpts`.
- **Images:** an `<img>` with `object-fit: cover` inside a timed element. Move it only to
  show a change or lead the eye (see `<base dir>/../motion-video/references/house-style.md`). A slow
  push-in is the usual move. The **motion-techniques** skill has the patterns.
- **78 music:** treat the WAV as the bed and continue with the **sound-bed** skill:
  `envelope.py` to map its hits, `build_bed.py` to fit it to the cuts, then the loudness
  check. 78s are mono and have surface noise. A gentle high-pass around 60Hz and a
  low-pass around 8kHz keep the period sound without the hiss. Turn the bed down under
  narration.

## From the editor

When a note in the video editor asks for an asset ("old newsreel here", "a photo of the
moon landing", "1920s music under this", "stock shot of a busy cafe"), pick the source
from the table above. For a public-domain find, cut it to the note's time range (about 2
seconds if it has no end time), place it at the note's area, and reply with the title,
source and year. For Envato, reply with 2 or 3 finds and their links, ask the person to
license and download the one they want, and leave the note open. If nothing fits, reply
with the closest finds and their links, and leave the note open.

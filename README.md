# Slack Tide

A story RPG in the style of late-1990s console adventures: real-time 3D characters walking through pre-rendered pictures. Three chapters, eight screens, three puzzles. It runs in the browser, on a phone or a computer.

## Play it on your computer

    cd site
    python3 -m http.server 8000

Then open http://localhost:8000. You need to be online, because three.js is loaded from a CDN. Opening `index.html` by double-clicking won't work, browsers block that.

## Play it online

Every push to `main` that changes `site/` updates https://samousse7.github.io/slack-tide/ (once Settings, Pages, Source is set to GitHub Actions).

## What is where

| Path | What it is |
| --- | --- |
| `site/` | The whole game. This is the only folder needed to host it. |
| `site/js/story.js` | All dialogue, items, prices, coins, exits and hints. Start here to change the story. |
| `site/js/puzzles.js` | The rules and moving parts of the chapter three puzzles. |
| `site/js/engine.js` | Drawing, walking, saving, menus. |
| `site/js/hero.js` | Character animation. |
| `scene.py` | The orrery hall in Blender. |
| `harbour.py`, `loft.py`, `market.py`, `wenna.py`, `slip.py`, `tower.py`, `works.py` | The other seven screens. |
| `lib.py` | Materials, props and render settings shared by those seven. |
| `rooms.py` | Cameras, lights and walkable areas. |
| `bakeroom.py` | Turns Blender output into the files the game loads. |
| `sculpt.py`, `sculpt_people.py` | The characters. |
| `blend/` | The cottage attic as a Blender file, to practise on (Blender 5.3 or later). |
| `tests/` | Scripts that play the game and check the puzzles. |

## Rebuild a screen

Uses Python 3.13.

    pip install -r requirements.txt
    python3 slip.py preview      # quick look, in build/slip/preview.exr
    python3 slip.py depth        # how far away everything is
    python3 slip.py final        # the picture, takes minutes
    python3 slip.py sun          # where the main light falls (outdoor screens, hall and attic)
    python3 slip.py light        # the same, for lighting the characters
    python3 rooms.py slip
    python3 bakeroom.py slip

The market street and Wenna's house also need `python3 market.py albedo` (or `wenna.py`), used for their live lamps. Raw renders go in `build/`, which is not in git because it gets very large.

## Test

    python3 -m playwright install chromium
    node tests/puzzles.mjs       # tries every puzzle state
    python3 tests/chapter1.py    # plays a chapter; also chapter2, chapter3, chapter3_ending and touch

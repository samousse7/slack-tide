# Slack Tide

A story RPG in the style of late-1990s console adventures: real-time 3D characters walking through pre-rendered pictures. Three chapters, eight screens, three puzzles, and the tide book: one short day in which you write the tides yourself.

**Play:** https://samousse7.github.io/slack-tide/

It runs in the browser, on a phone or a computer. Every push to `main` updates it.

## The game

| Path | What it is |
| --- | --- |
| `index.html` | The page: title, buttons, menus. |
| `js/story.js` | Dialogue, items, prices, coins, exits and hints. Start here to change the story. |
| `js/guide.js` | The opening cards, the goal shown under the picture, and where the marker points. |
| `js/puzzles.js` | The rules and moving parts of the chapter three puzzles. |
| `js/day.js` | The tide book: its rules, dialogue and boats. The rules are at the top. |
| `js/sound.js` | All sound and music, made live in the browser. No recordings. |
| `js/engine.js` | Drawing, walking, saving, menus. |
| `js/hero.js` | Character animation. |
| `rooms/`, `people/`, `hero.json` | Pictures, depth maps and characters, made by the scripts in `tools/`. |

To run it on your computer, type `python3 -m http.server 8000` in this folder and open http://localhost:8000. Double-clicking `index.html` won't work, browsers block that.

## tools/

Not needed to play. These scripts make the pictures and characters, using Python 3.13. Run them from inside `tools/`.

- `scene.py` is the orrery hall. `harbour.py`, `loft.py`, `market.py`, `wenna.py`, `slip.py`, `tower.py`, `works.py` and `basin.py` are the other screens, and `lib.py` is what those eight share. `basin.py` is drained on purpose: the game pours the sea in live.
- `rooms.py` sets cameras, lights and walkable areas. `bakeroom.py` turns Blender output into the files the game loads.
- `sculpt.py` and `sculpt_people.py` make the characters.
- `blend/` has the cottage attic as a Blender file, to practise on (Blender 5.3 or later).

To rebuild a screen:

    pip install -r requirements.txt
    python3 slip.py preview      # quick look, in build/slip/preview.exr
    python3 slip.py depth        # how far away everything is
    python3 slip.py final        # the picture, takes minutes
    python3 slip.py sun          # where the main light falls (outdoor screens, hall and attic)
    python3 slip.py light        # the same, for lighting the characters
    python3 rooms.py slip
    python3 bakeroom.py slip

The market street and Wenna's house also need `albedo`, used for their live lamps. Raw renders go in `tools/build/`, which is not in git because it gets very large.

To test:

    python3 -m playwright install chromium
    node tests/puzzles.mjs       # tries every puzzle state
    python3 tests/chapter1.py    # also chapter2, chapter3, chapter3_ending and touch
    python3 tests/follow.py      # finishes the game by following only the goal and marker
    python3 tests/tide_book.py   # plays three different days
    python3 tests/listen.py      # writes the sound to .wav files in build/

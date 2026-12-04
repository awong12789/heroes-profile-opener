# Heroes Profile Opener

Opens a [Heroes Profile](https://www.heroesprofile.com) lookup for every player in your
current Heroes of the Storm match, all in one new browser window.

Windows only. Not affiliated with Heroes Profile or Blizzard.

## How it works

When a match starts, Heroes of the Storm writes the lobby roster to a temp file:

```
%TEMP%\Heroes of the Storm\TempWriteReplayP1\replay.server.battlelobby
```

The BattleTags are stored in it as plain text (`Name#1234`). `lobby_watcher.py` reads
them from there, so no screenshots or OCR are needed. It then opens
`https://www.heroesprofile.com/battletag/searched/Name%231234/alt` for each player.

This relies on undocumented game behavior, so a game patch could change it.

## Usage

Requires Python 3.8+. `lobby_watcher.py` has no third-party dependencies.

```bash
python lobby_watcher.py          # watch in the background, open tabs for each new match
python lobby_watcher.py --once   # read the current lobby file once and exit
python lobby_watcher.py --dry    # print the players instead of opening a browser
```

The watcher ignores whatever is in the file when it starts (the previous match) and
only acts when the file changes. Idle, it uses around 13 MB of RAM and no noticeable CPU.

### Run it with a double-click

Make a shortcut with:

- **Target:** `pythonw.exe "C:\path\to\lobby_watcher.py" --once`
- **Start in:** the project folder

`pythonw` runs without a console window, and errors (for example, no lobby file yet) show
as a popup. Use the same shortcut without `--once` and put it in `shell:startup` to run the
watcher at login.

### Settings

Edit the constants at the top of `lobby_watcher.py`:

| Setting | What it does |
| --- | --- |
| `IGNORE_TAGS` | BattleTags to skip, for example your own (`{"Name#1234"}`) |
| `FIREFOX_PATH` | Where Firefox is installed |
| `SETTLE_SECONDS` | Wait after the file changes before reading it |
| `OPEN_DELAY_SECONDS` | Extra delay before opening tabs, if they pull focus from the game |

If Firefox is found, all profiles open in a new window (`-new-window`, then `-new-tab`).
Otherwise it falls back to your default browser, which can't be forced into a separate window.

## Notes

- The roster includes you. Bots and AI players have no BattleTag, so they are not listed.
- Team order is not preserved.
- Heroes Profile pages are behind Cloudflare, so this tool only opens the pages. It does
  not scrape them. For data in your own code, Heroes Profile has a paid
  [API](https://api.heroesprofile.com/docs).

## Screenshot version (legacy)

`main.py` is the original approach: pick a screenshot of the loading screen and it reads the
names with Tesseract OCR. It needs [Tesseract](https://github.com/tesseract-ocr/tesseract)
installed and the packages in `requirements.txt`. It only reads names, not the `#1234`, and
the pixel positions assume a 1920x1080 screenshot.

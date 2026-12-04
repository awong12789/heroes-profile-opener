"""Open a heroesprofile.com lookup for every player when a Heroes of the Storm match starts.

Reads the BattleTags from the game's own lobby file instead of OCR'ing a screenshot.

    python lobby_watcher.py          # watch forever, open tabs for each new match
    python lobby_watcher.py --once   # read the current lobby file once, then exit
    python lobby_watcher.py --dry    # print names instead of opening a browser
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import time
import webbrowser
from pathlib import Path
from urllib.parse import quote

BASE_URL = "https://www.heroesprofile.com/battletag/searched/{battletag}/alt"

LOBBY_FILE = (
    Path(os.environ["TEMP"])
    / "Heroes of the Storm"
    / "TempWriteReplayP1"
    / "replay.server.battlelobby"
)

# Tags to skip (e.g. yourself), written like "Name#1234".
IGNORE_TAGS = set()

FIREFOX_PATH = Path(r"C:\Program Files\Mozilla Firefox\firefox.exe")

POLL_SECONDS = 2
# Wait after the file changes so it is fully written, and so the tabs
# don't open at the exact moment the game is loading.
SETTLE_SECONDS = 3
OPEN_DELAY_SECONDS = 0

TAG_RE = re.compile(r"(?<!\w)([^\W_]{2,12})#(\d{3,6})(?!\d)", re.UNICODE)


def read_tags(path):
    text = path.read_bytes().decode("utf-8", errors="replace")
    tags = []
    for m in TAG_RE.finditer(text):
        name, number = m.groups()
        tag = f"{name}#{number}"
        # The file also holds internal ids like "T:49724296#677"
        if text[max(0, m.start() - 2):m.start()].endswith("T:"):
            continue
        if tag in IGNORE_TAGS or tag in tags:
            continue
        tags.append(tag)
    return tags


def find_firefox():
    if FIREFOX_PATH.exists():
        return str(FIREFOX_PATH)
    return shutil.which("firefox")


def open_profiles(tags):
    if OPEN_DELAY_SECONDS:
        time.sleep(OPEN_DELAY_SECONDS)
    urls = []
    for tag in tags:
        name, number = tag.split("#")
        # The "#" must be percent-encoded (%23) or the browser treats it as a fragment.
        urls.append(BASE_URL.format(battletag=f"{quote(name, safe='')}%23{number}"))

    firefox = find_firefox()
    if firefox:
        # One invocation: a brand-new window holding every profile as a tab.
        args = [firefox, "-new-window", urls[0]]
        for url in urls[1:]:
            args += ["-new-tab", url]
        subprocess.Popen(args)
        return

    # Fallback for other browsers: can't force a separate window.
    for i, url in enumerate(urls):
        (webbrowser.open_new if i == 0 else webbrowser.open_new_tab)(url)
        time.sleep(0.1)


def handle(path, dry):
    tags = read_tags(path)
    print(f"[{time.strftime('%H:%M:%S')}] {len(tags)} players: {', '.join(tags)}")
    if not dry and tags:
        open_profiles(tags)


def fail(message):
    if sys.stdout is None:  # running under pythonw
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Heroes Profile Opener", message)
    sys.exit(message)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--dry", action="store_true")
    args = ap.parse_args()

    if args.once:
        # Also used by a pythonw shortcut (no console), so report problems in a popup.
        if not LOBBY_FILE.exists():
            fail(f"Lobby file not found:\n{LOBBY_FILE}")
        tags = read_tags(LOBBY_FILE)
        if not tags:
            fail("No BattleTags found in the lobby file.")
        handle(LOBBY_FILE, args.dry)
        return

    print(f"Watching {LOBBY_FILE}")
    # Whatever is there at startup is the previous match; don't act on it.
    last = LOBBY_FILE.stat().st_mtime_ns if LOBBY_FILE.exists() else None
    while True:
        try:
            mtime = LOBBY_FILE.stat().st_mtime_ns
        except FileNotFoundError:
            mtime = None
        if mtime is not None and mtime != last:
            time.sleep(SETTLE_SECONDS)
            last = LOBBY_FILE.stat().st_mtime_ns
            try:
                handle(LOBBY_FILE, args.dry)
            except OSError as ex:
                print(f"Could not read lobby file: {ex}")
        else:
            last = mtime if mtime is not None else last
        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()

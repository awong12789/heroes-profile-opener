from pathlib import Path
from urllib.parse import quote
import tkinter as tk
from tkinter import filedialog, messagebox
import webbrowser

from PIL import Image
from PIL import ImageOps, ImageEnhance
import pytesseract
import os
import time

BASE_URL = "https://www.heroesprofile.com/battletag/searched/{playername}/alt"

# Optional if Tesseract isn't in PATH
TESSERACT_CMD = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

REFERENCE_WIDTH = 1920
REFERENCE_HEIGHT = 1080

# Player name rows from your screenshot
PLAYER_BOXES = [
    (460, 315, 570, 330),
    (460, 367, 570, 382),
    (460, 419, 570, 434),
    (460, 471, 570, 486),
    (460, 523, 570, 538),
    (460, 575, 570, 590),
    (460, 627, 570, 642),
    (460, 679, 570, 694),
    (460, 731, 570, 746),
    (460, 783, 570, 798),
]


def configure_tesseract():
    if Path(TESSERACT_CMD).exists():
        pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD


def select_image():
    filename = filedialog.askopenfilename(
        title="Select screenshot",
        filetypes=[
            ("Image Files", "*.png *.jpg *.jpeg"),
            ("All Files", "*.*"),
        ],
    )

    return Path(filename) if filename else None


def scale_box(box, width_scale, height_scale):
    left, top, right, bottom = box

    return (
        int(left * width_scale),
        int(top * height_scale),
        int(right * width_scale),
        int(bottom * height_scale),
    )


def clean_name(text):
    return text.strip().replace("\n", "").replace("\r", "")


def extract_player_names(image_path):
    names = []

    with Image.open(image_path) as img:
        width, height = img.size

        scale_x = width / REFERENCE_WIDTH
        scale_y = height / REFERENCE_HEIGHT

        debug_dir = Path("debug")
        debug_dir.mkdir(exist_ok=True)

        for i, box in enumerate(PLAYER_BOXES, start=1):
            scaled_box = scale_box(box, scale_x, scale_y)

            crop = img.crop(scaled_box)

            # Save debug crop
            crop.save(debug_dir / f"player_{i}.png")

            text = pytesseract.image_to_string(
                crop,
                config=(
                    "--psm 7 "
                    "-c tessedit_char_whitelist="
                    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
                    "abcdefghijklmnopqrstuvwxyz"
                    "0123456789"
                ),
            )

            names.append(clean_name(text))

    return names


def open_urls(names):
    first = True

    for name in names:
        if not name:
            continue

        url = BASE_URL.format(
            playername=quote(name, safe="")
        )

        if first:
            os.system(f'start firefox --new-window "{url}"')
            first = False
        else:
            webbrowser.open_new_tab(url)
        time.sleep(0.1)


def main():
    configure_tesseract()

    root = tk.Tk()
    root.withdraw()

    image_path = select_image()

    if not image_path:
        return

    try:
        names = extract_player_names(image_path)

        detected = "\n".join(
            f"{i+1}. {name}"
            for i, name in enumerate(names)
        )

        answer = messagebox.askyesno(
            "Detected Players",
            f"Found:\n\n{detected}\n\nOpen URLs?"
        )

        if answer:
            open_urls(names)

    except Exception as ex:
        messagebox.showerror(
            "Error",
            str(ex)
        )


if __name__ == "__main__":
    main()

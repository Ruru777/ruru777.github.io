"""Export the two LaTeX animate sequences on slide 18 of TPD.pdf as one GIF.

Run with Python 3, pypdf, NumPy and Pillow. No PDF actions are executed.
"""

from pathlib import Path
import re

import numpy as np
from PIL import Image
from pypdf import PdfReader


ASSETS = Path(__file__).resolve().parents[1]
OUTPUT = ASSETS / "optimization"
GAP = 128
TRANSPARENT = 255


def sequences():
    """Read the numbered button appearances in frame order, ignoring controls."""
    pdf = PdfReader(ASSETS / "TPD.pdf")
    tracks = [{}, {}]
    for ref in pdf.pages[17]["/Annots"]:
        widget = ref.get_object()
        name = re.fullmatch(r"([01])\.(\d+)", widget.get("/T", ""))
        if not name:
            continue
        track, index = map(int, name.groups())
        item = widget["/AP"]["/N"]
        while item["/Subtype"] == "/Form":
            child, = item["/Resources"]["/XObject"].values()
            item = child.get_object()
        if item["/ColorSpace"][:2] != ["/Indexed", "/DeviceRGB"]:
            raise ValueError("Expected indexed RGB plot frames")
        tracks[track][index] = item
    if [len(track) for track in tracks] != [251, 27]:
        raise ValueError("Expected 251 and 27 frames on slide 18")
    return tracks


def indexed(item):
    table = item["/ColorSpace"][3].get_object().get_data()
    colors = np.frombuffer(table, dtype=np.uint8).reshape(-1, 3)
    pixels = np.frombuffer(item.get_data(), dtype=np.uint8)
    return colors, pixels.reshape(item["/Height"], item["/Width"])


def plot_frames(track, palette):
    # The slide re-quantizes each still separately. Stabilize the stationary
    # surface against small dithering changes while preserving the moving marks.
    colors, data = indexed(track[0])
    first = colors[data].astype(np.int16)
    for index in range(len(track)):
        colors, data = indexed(track[index])
        distance = colors[:, None, :].astype(np.int32) - palette[None, :, :]
        nearest = (distance ** 2).sum(axis=2).argmin(axis=1).astype(np.uint8)
        mapped = nearest[data]
        if index == 0:
            base = mapped
        changed = np.abs(colors[data] - first).max(axis=2) > 32
        yield np.where(changed, mapped, base)


def export():
    natural, transformed = sequences()
    # A single shared palette keeps the background steady and reserves a
    # transparent index for pixels unchanged from the preceding GIF frame.
    colors, data = indexed(natural[0])
    accents = np.array([[255, 0, 0], [0, 255, 0], [0, 0, 0], [255, 255, 255]], np.uint8)
    palette = np.vstack((colors[:251], accents))
    table = palette.tobytes() + bytes(3)
    gap = np.full((data.shape[0], GAP), 254, np.uint8)
    right_frames = plot_frames(transformed, palette)
    previous = None
    frames = []
    for index, left in enumerate(plot_frames(natural, palette)):
        # Both animations run at 10 fps. Hold the last green frame while the
        # red path continues so no part of either trajectory is sped up.
        if index < len(transformed):
            right = next(right_frames)
        current = np.hstack((left, gap, right))
        delta = current if previous is None else np.where(
            current == previous, TRANSPARENT, current
        )
        frame = Image.fromarray(delta)
        frame.putpalette(table)
        frames.append(frame)
        previous = current

    OUTPUT.mkdir(exist_ok=True)
    poster = Image.fromarray(current)
    poster.putpalette(table)
    poster.save(OUTPUT / "primal-dual.png")
    frames[0].save(
        OUTPUT / "primal-dual.gif", save_all=True, append_images=frames[1:],
        duration=[100] * (len(frames) - 1) + [1600], loop=0,
        disposal=1, transparency=TRANSPARENT, optimize=False,
    )


if __name__ == "__main__":
    export()

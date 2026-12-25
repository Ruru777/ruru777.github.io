"""Plot a duck-shaped interface and the Cartesian cells that it cuts.

Install with "python -m pip install numpy numba pillow".
Run "python plot_duck.py" or "python plot_duck.py --cells 32 --output fine.png".
The script generates both views from equations without reading any image or mesh.
The shape is an original level-set model inspired by Guo and Zhang, Example 4
(https://arxiv.org/pdf/2004.08984#page=19). It approximates the scanned duck.
"""

import argparse
from math import cos, floor, radians, sin, sqrt
from pathlib import Path

import numpy as np
from numba import njit, prange
from PIL import Image

# The paper's physical box is [0.2,1] x [0.2,1] x [0.1,0.9].
# Write the shape in local units, with z=0 at its base and x towards the bill.
SCALE = 0.305
BASE = np.array([0.571, 0.600, 0.215])
LOWER = (np.array([0.2, 0.2, 0.1]) - BASE) / SCALE
SIDE = 0.8 / SCALE


@njit
def blend(a, b, width):
    """Smooth minimum for joining two implicit solids."""
    overlap = max(width - abs(a - b), 0.0)
    return min(a, b) - 0.25 * overlap * overlap / width


@njit
def oval(x, y, z, a, b, c):
    return min(a, b, c) * (sqrt((x / a) ** 2 + (y / b) ** 2 + (z / c) ** 2) - 1.0)


@njit
def duck(x, y, z):
    """Negative inside, positive outside. The zero level set is the interface."""
    # Lift the back of the body into a tail, then round the contact with the base.
    lift = max(0.0, -x - 0.22) ** 2
    body = oval(x + 0.055, y, z - 0.424 - 0.57 * lift, 0.947, 0.648, 0.489)
    body = -blend(-body, z, 0.075)
    wing = oval(x + 0.184, abs(y) - 0.413, z - 0.427 - 0.71 * lift, 0.698, 0.289, 0.251)
    body = blend(body, wing, 0.056)

    neck = oval(x - 0.317, y, z - 0.874, 0.277, 0.26, 0.28)
    head = oval(x - 0.376, y, z - 1.230, 0.410, 0.381, 0.455)
    bird = blend(body, blend(neck, head, 0.090), 0.095)

    # Two tapered lobes with a shallow gap between the tips of the bill.
    u = x - 0.709
    top = oval(x - 0.833, y, z - 1.182 - 1.20 * u * u, 0.239, 0.24, 0.070)
    bottom = oval(x - 0.847, y, z - 1.100 + 0.053 * u, 0.233, 0.207, 0.083)
    bird = blend(bird, blend(top, bottom, 0.041), 0.060)
    return bird


@njit
def cut_cells(n, subdivisions=10):
    """Test both signs on a fine lattice within each coarse cell.

    Sampling the interiors as well as corners helps resolve the bill. A cut is
    detected when the sampled minimum and maximum straddle zero.
    """
    m = n * subdivisions + 1
    inside = np.empty((m, m, m), dtype=np.bool_)
    for i, j, k in np.ndindex(inside.shape):
        x = LOWER[0] + i * SIDE / (m - 1)
        y = LOWER[1] + j * SIDE / (m - 1)
        z = LOWER[2] + k * SIDE / (m - 1)
        inside[i, j, k] = duck(x, y, z) <= 0

    cells = np.zeros((n, n, n), dtype=np.bool_)
    for i, j, k in np.ndindex(cells.shape):
        a, b, c = i * subdivisions, j * subdivisions, k * subdivisions
        w = subdivisions + 1
        block = inside[a : a + w, b : b + w, c : c + w]
        cells[i, j, k] = block.any() and not block.all()
    return cells


@njit
def shade(x, y, z, view):
    # Finite differences for the outward normal and a soft key light from above.
    e = 0.0003
    a = duck(x + e, y, z) - duck(x - e, y, z)
    b = duck(x, y + e, z) - duck(x, y - e, z)
    c = duck(x, y, z + e) - duck(x, y, z - e)
    length = sqrt(a * a + b * b + c * c)
    a, b, c = a / length, b / length, c / length
    facing = max(0.0, a * view[0] + b * view[1] + c * view[2])
    diffuse = -0.31 * a - 0.55 * b + 0.775 * c
    highlight = max(0.0, -0.31 * view[0] - 0.55 * view[1] + 0.775 * view[2])
    gloss = max(0.0, 2 * diffuse * facing - highlight) ** 18
    light = max(0.0, min(1.0, 0.43 + 0.57 * diffuse + 0.10 * a))
    # Approximate ambient occlusion by checking the space along the normal.
    open_space = 0.0
    for d in (0.04, 0.09, 0.20, 0.38):
        open_space += max(0.0, min(1.0, 1.42 * duck(x + a * d, y + b * d, z + c * d) / d))
    occlusion = 0.54 + 0.115 * open_space
    # Contact shadows below the head and the upper bill.
    for d in (0.035, 0.08, 0.14, 0.22, 0.32, 0.46, 0.65):
        gap = duck(x - 0.31 * d, y - 0.55 * d, z + 0.775 * d)
        occlusion = min(occlusion, 0.79 + 0.40 * max(0.0, gap / d))
    edge = (1.0 - facing) ** 3
    r = (3 + 28 * light**3 + 92 * gloss + 22 * edge) * occlusion
    g = (60 + 150 * light + 38 * gloss + 49 * edge) * occlusion
    b = (123 + 110 * light + 22 * gloss + 43 * edge) * occlusion
    return r, g, b


@njit
def surface(point, view):
    """March towards the first visible zero of the field along an orthographic ray."""
    depth = 1.55
    while depth >= -1.55:
        x = point[0] + depth * view[0]
        y = point[1] + depth * view[1]
        z = point[2] + depth * view[2]
        f = duck(x, y, z)
        if f < 0.00004:
            return depth, shade(x, y, z, view)
        depth -= min(0.12, 0.57 * f)
    return -10.0, (255.0, 255.0, 255.0)


@njit
def grid(point, view, depth, color, cells, line_radius):
    """Intersect the same ray with grid faces in front of the opaque interface."""
    n = len(cells)
    h = SIDE / n
    origin = (point - LOWER) / h
    faces = 0
    ink = 0.0
    # Cycle through planes normal to x, y and z. Index a plane first in
    # each view of the cell array, followed by its two in-plane coordinates.
    for i in range(3):
        j, k = (i + 1) % 3, (i + 2) % 3
        # Project the perpendicular distance to each edge onto the image plane.
        scale_j = abs(view[i]) / sqrt(view[i] ** 2 + view[j] ** 2)
        scale_k = abs(view[i]) / sqrt(view[i] ** 2 + view[k] ** 2)
        blocks = cells.transpose(i, j, k)
        for plane in range(n + 1):
            t = (plane - origin[i]) / view[i]
            if t * h <= depth:
                continue
            u, v = origin[j] + t * view[j], origin[k] + t * view[k]
            if not (0 <= u < n and 0 <= v < n):
                continue
            a, b = floor(u), floor(v)
            before = plane > 0 and blocks[plane - 1, a, b]
            after = plane < n and blocks[plane, a, b]
            if not (before or after):
                continue
            faces += 1
            distance = min(abs(u - round(u)) * scale_j, abs(v - round(v)) * scale_k) * h
            if distance < line_radius:
                ink = max(ink, 0.59 if before != after else 0.24)

    # Tint transparent faces lightly, and draw each shared edge only once.
    alpha = 1 - 0.949**faces
    result = np.empty(3)
    for i in range(3):
        glass = color[i] * (1.0 - alpha) + (115.0, 174.0, 204.0)[i] * alpha
        result[i] = glass * (1.0 - ink) + (6.0, 40.0, 69.0)[i] * ink
    return result


def camera(cells):
    """Fit the outer corners of the active cubes, including on coarser grids."""
    az, el = radians(31.0), radians(21.0)
    right = np.array([cos(az), sin(az), 0.0])
    up = np.array([-sin(az) * sin(el), cos(az) * sin(el), cos(el)])
    view = np.array([sin(az) * cos(el), -cos(az) * cos(el), sin(el)])
    center = np.array([0.02, 0.0, 0.799])
    h = SIDE / len(cells)
    offsets = LOWER + h * (np.argwhere(cells) + 0.5) - center

    def extent(axis):
        return np.abs(offsets @ axis).max() + 0.5 * h * np.abs(axis).sum()

    span = max(2.50, 2.12 * extent(right), 2.12 * extent(up) / 0.9)
    return right, up, view, center, span


@njit(parallel=True)
def render(width, cells, right, up, view, center, span):
    """Side-by-side views with identical scale, camera and illumination."""
    height = width * 9 // 10
    pixel = span / width
    line_radius = min(0.0038, 0.032 * SIDE / len(cells))
    output = np.empty((height, 2 * width, 3), dtype=np.uint8)
    for row in prange(height):
        for col in range(width):
            point = center + pixel * (
                (col + 0.5 - width / 2) * right + (height / 2 - row - 0.5) * up
            )
            depth, rgb = surface(point, view)
            meshed = grid(point, view, depth, rgb, cells, line_radius)
            for c in range(3):
                output[row, col, c] = min(255.0, rgb[c] + 0.5)
                output[row, width + col, c] = min(255.0, meshed[c] + 0.5)
    return output


def main():
    folder = Path(__file__).resolve().parent
    if folder.name == "codes" and folder.parent.name == "assets":
        folder = folder.parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cells", type=int, default=16, help="cells along each coordinate axis")
    parser.add_argument("--width", type=int, default=2000, help="width of both panels together")
    parser.add_argument("--output", type=Path, default=folder / "unfitted-duck.png")
    args = parser.parse_args()
    if not 4 <= args.cells <= 64 or args.width < 100 or args.width % 20:
        parser.error("Use 4–64 cells and a width of at least 100 pixels in multiples of 20.")
    # Keep the sampling lattice fine enough to detect the bill on coarse grids.
    cells = cut_cells(args.cells, max(4, (160 + args.cells - 1) // args.cells))
    print(f"{cells.sum()} cut cells on a {args.cells}³ grid")
    # Supersample by two to keep thin grid edges smooth.
    pair = Image.fromarray(render(args.width, cells, *camera(cells)))
    pair = pair.resize((args.width, args.width * 9 // 20), Image.Resampling.LANCZOS)
    pair.save(args.output)
    print(args.output)


if __name__ == "__main__":
    main()

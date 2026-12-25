"""Generate the duck's polygonal section and polyhedral cutaway.

Keep plot_duck.py beside this file for the duck geometry and lighting.
Run "python -m pip install numpy numba pillow" then "python plot_polygonal_duck.py".
The script computes both meshes from the level set. No image inputs are used.
"""

import argparse
from functools import lru_cache
from itertools import product
from math import cos, radians, sin
from pathlib import Path

import numpy as np
from numba import njit
from PIL import Image, ImageDraw

from plot_duck import duck, shade

# Local coordinates in plot_duck.py. The grid resolves both tips of the bill.
H = 0.11
X = -1.182 + H * np.arange(23)
Z = -0.142 + H * np.arange(19)
Y = -0.394 + H * np.arange(13)  # remove the part in front of the first plane

MINT = (65, 231, 188)
ORANGE = (255, 167, 32)
EDGE = (9, 55, 84)
BOUNDARY = (0, 93, 183)


@lru_cache(None)
def inside(p):
    return duck(*p) <= 0


@lru_cache(None)
def crossing(a, b):
    """Bisect a sign-changing edge once. Adjacent cells reuse the vertex."""
    for _ in range(32):
        m = tuple((u + v) / 2 for u, v in zip(a, b))
        if duck(*m) <= 0:
            a = m
        else:
            b = m
    return m


def clip(square):
    """Return the part inside the duck and the segment along its boundary."""
    polygon, segment = [], []
    for a, b in zip(square, square[1:] + square[:1]):
        if inside(a):
            polygon.append(a)
        if inside(a) != inside(b):
            point = crossing(a, b) if inside(a) else crossing(b, a)
            segment.append(point)
            polygon.append(point)
    if len(segment) > 2:
        raise ValueError("Ambiguous face. Refine or shift the grid.")
    return polygon, segment


def section(y):
    """Clip each square on a plane parallel to the side of the duck."""
    for a, b in zip(X, X[1:]):
        for c, d in zip(Z, Z[1:]):
            poly, line = clip([(a, y, c), (b, y, c), (b, y, d), (a, y, d)])
            if poly:
                yield poly, line


def shell():
    """Join the six face cuts of each cube to form its outer boundary."""
    faces = [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]
    # Refine one slab at the upper bill to resolve its underside. This slab
    # lies above the exposed wing, so the section at Y[0] keeps its square grid.
    levels = np.insert(Z, 13, (Z[12] + Z[13]) / 2)
    for x, y, z in product(zip(X, X[1:]), zip(Y, Y[1:]), zip(levels, levels[1:])):
        vertices = list(product(x, y, z))
        signs = [inside(v) for v in vertices]
        if all(signs) or not any(signs):
            continue
        neighbors = {}
        for face in faces:
            _, line = clip([vertices[i] for i in face])
            if line:
                a, b = line
                neighbors.setdefault(a, []).append(b)
                neighbors.setdefault(b, []).append(a)
        while neighbors:
            # Each crossing belongs to two adjacent faces of the same cube.
            # Follow these links to visit the boundary vertices in cyclic order.
            start = current = next(iter(neighbors))
            loop = []
            while True:
                loop.append(current)
                a, b = neighbors.pop(current)
                current = a if len(loop) == 1 or a != loop[-2] else b
                if current == start:
                    break
            yield np.asarray(loop)


def triangulate(poly):
    """Split a nonplanar boundary into flat facets, avoiding thin fans."""

    def fan(k):
        p = np.roll(poly, -k, axis=0)
        return np.stack([np.broadcast_to(p[0], p[1:-1].shape), p[1:-1], p[2:]], axis=1)

    def quality(tris):
        a, b, c = tris.transpose(1, 0, 2)
        area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
        return np.min(area / ((a - b) ** 2 + (b - c) ** 2 + (c - a) ** 2).sum(axis=1))

    return fan(0) if len(poly) == 3 else max(map(fan, range(len(poly))), key=quality)


@njit
def rasterize(triangles, colors, width, height, stroke):
    """Use barycentric depth to hide edges on the far side of the duck."""
    pixels = np.full((height, width, 3), 255, dtype=np.uint8)
    depth = np.full((height, width), -np.inf)
    for tri, color in zip(triangles, colors):
        a, b, c = tri
        ab, ac, bc = b - a, c - a, c - b
        area = ab[0] * ac[1] - ab[1] * ac[0]
        if abs(area) < 1e-9:
            continue
        # A barycentric coordinate times the corresponding altitude gives
        # the distance from a pixel to the opposite edge in the image.
        ha = abs(area) / np.hypot(bc[0], bc[1])
        hb = abs(area) / np.hypot(ac[0], ac[1])
        hc = abs(area) / np.hypot(ab[0], ab[1])
        xmin, xmax = max(0, int(tri[:, 0].min())), min(width, 1 + int(tri[:, 0].max()))
        ymin, ymax = max(0, int(tri[:, 1].min())), min(height, 1 + int(tri[:, 1].max()))
        for j in range(ymin, ymax):
            for i in range(xmin, xmax):
                x, y = i - a[0], j - a[1]
                v = (x * ac[1] - y * ac[0]) / area
                w = (y * ab[0] - x * ab[1]) / area
                u = 1.0 - v - w
                if min(u, v, w) < -1e-9:
                    continue
                z = a[2] + v * ab[2] + w * ac[2]
                if z <= depth[j, i]:
                    continue
                depth[j, i] = z
                wire = min(u * ha, v * hb, w * hc) < stroke
                for k in range(3):
                    pixels[j, i, k] = EDGE[k] if wire else color[k]
    return pixels


def draw_section(image, cells, project, outline):
    """Fill full squares in green and clipped polygons in orange."""
    draw = ImageDraw.Draw(image)
    width = max(1, round(image.width * 0.0021))
    edges = []
    border = []
    for polygon, segment in cells:
        points = [tuple(p[:2]) for p in project(polygon)]
        draw.polygon(points, fill=ORANGE if segment else MINT)
        edges.append(points + [points[0]])
        if segment:
            border.append([tuple(p[:2]) for p in project(segment)])
    for seam in edges:
        draw.line(seam, fill=EDGE, width=width, joint="curve")
    for a, b in border:
        draw.line([a, b], fill=outline, width=width * 2)
        for x, y in (a, b):
            draw.ellipse((x - width, y - width, x + width, y + width), fill=outline)


def plot(width, cutaway):
    # Orthographic side view for the center section, oblique view for the cutaway.
    az, el = (radians(31), radians(21)) if cutaway else (0, 0)
    right = [cos(az), sin(az), 0.0]
    down = [sin(az) * sin(el), -cos(az) * sin(el), -cos(el)]
    view = np.array([sin(az) * cos(el), -cos(az) * cos(el), sin(el)])
    rotation = np.array([right, down, view])
    height = width * 9 // 10
    center = [0.002, 0.0, 0.772] if cutaway else [0.04, 0.0, 0.84]
    span = 2.27 if cutaway else 2.29

    def project(points):
        return (np.asarray(points) - center) @ rotation.T * (width / span) + [
            width / 2,
            height / 2,
            0,
        ]

    if cutaway:
        triangles = np.vstack([triangulate(p) for p in shell()])
        rgb = np.array([shade(*p, view) for p in triangles.mean(axis=1)])
        rgb = np.clip(rgb * [0.75, 0.91, 1.12] + [0, 12, 17], 0, 255).astype(np.uint8)
        pixels = rasterize(project(triangles), rgb, width, height, width * 0.00085)
        image = Image.fromarray(pixels)
        draw_section(image, section(Y[0]), project, EDGE)
    else:
        image = Image.new("RGB", (width, height), "white")
        draw_section(image, section(0.0), project, BOUNDARY)
    return image


def main():
    folder = Path(__file__).resolve().parent
    if folder.name == "codes" and folder.parent.name == "assets":
        folder = folder.parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=folder)
    parser.add_argument("--width", type=int, default=1100, help="width of each panel in pixels")
    args = parser.parse_args()
    if args.width < 200 or args.width % 10:
        parser.error("Choose a width of at least 200 pixels in multiples of 10.")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for cutaway, name in [(False, "polygonal-duck.png"), (True, "polyhedral-duck.png")]:
        image = plot(args.width * 3, cutaway)
        path = args.output_dir / name
        image.resize((args.width, args.width * 9 // 10), Image.Resampling.LANCZOS).save(path)
        print(path)


if __name__ == "__main__":
    main()

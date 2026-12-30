"""Mock-up: an upright globe drawn by moving only its coastlines.

Each of the 112 lines is one latitude, so a coast crossing it only slides
along the line. Prints the work per frame, and writes 320x240 frames.
"""
import re
from pathlib import Path

import numpy as np

SOURCE = Path('builds/ideas50/ideas.py').read_text()
exec(re.search(r'LAND = \[.*?\]\]\n', SOURCE, re.S).group())
N, R, CX, CY = 256, 56, 128, 96
SHORTEST = 5        # drop land or sea narrower than this many of 256 steps


def coasts(lat):
    """Return the map longitudes (0-255) where this latitude meets a coast."""
    lon = (np.arange(256) + .5) * 360 / 256 - 180
    land = np.zeros(256, bool)
    for poly in LAND:
        inside = np.zeros(256, bool)
        for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
            if (lat < y0) != (lat < y1):
                inside ^= lon < (x1 - x0) * (lat - y0) / (y1 - y0) + x0
        land |= inside
    while True:
        edges = np.flatnonzero(land != np.roll(land, 1))
        if len(edges) < 2:
            return land, edges
        gaps = (np.roll(edges, -1) - edges) % 256
        k = gaps.argmin()
        if gaps[k] >= SHORTEST:
            return land, edges
        run = (edges[k] + np.arange(gaps[k])) % 256
        land[run] = ~land[run]


def main():
    """Draw 256 frames and count the coast crossings in each."""
    yy, xx = np.mgrid[0:192, 0:256]
    rows = np.arange(CY - R, CY + R)
    half = np.sqrt(R * R - (rows + .5 - CY) ** 2)
    maps = [coasts(np.degrees(np.arcsin((CY - y - .5) / R))) for y in rows]
    disc = np.zeros((192, 256), bool)
    for y, h in zip(rows, half):
        disc[y] = np.abs(xx[0] + .5 - CX) < h
    cells = disc.reshape(24, 8, 32, 8)
    full = np.repeat(np.repeat(cells.all((1, 3)), 8, 0), 8, 1)
    rng = np.random.default_rng(2)
    sky = np.zeros((192, 256), np.uint8)
    for x, y in rng.integers(0, [256, 192], (90, 2)):
        if not cells.any((1, 3))[y // 8, x // 8]:
            sky[y, x] = 7
    frames, seen, moved, old = [], [], [], {}
    for t in range(N + 1):
        s = np.where(disc, 9, sky).astype(np.uint8)
        visible = shifted = 0
        for i, (y, h) in enumerate(zip(rows, half)):
            land, edges = maps[i]
            x = np.arange(CX - R, CX + R)
            u = np.clip((x + .5 - CX) / h, -1, 1)
            lon = np.floor(np.arcsin(u) * 128 / np.pi - t).astype(int) % 256
            on = land[lon] & full[y, x]
            s[y, x[on]] = 12
            for e in edges:
                a = (e + t + 64) % 256
                if a <= 128:
                    visible += 1
                    px = round(h * np.sin((a - 64) * np.pi / 128))
                    shifted += old.get((i, e)) != px
                    old[i, e] = px
        frame = np.zeros((240, 320), np.uint8)
        frame[24:216, 32:288] = s
        frames.append(frame)
        seen.append(visible)
        moved.append(shifted)
    print('visible coast crossings: mean', np.mean(seen), 'max', max(seen))
    print('that move a pixel: mean', np.mean(moved[1:]), 'max', max(moved[1:]))
    print('crossings stored', sum(len(m[1]) for m in maps))
    Path('builds/ideas50/earth_upright.raw').write_bytes(
        np.stack(frames[:N]).tobytes())


if __name__ == '__main__':
    main()

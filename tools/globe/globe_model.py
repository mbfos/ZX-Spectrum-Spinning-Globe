"""The reference model of the globe. The Z80 has to match it exactly.

The globe stands upright, so each TV line is one latitude. A coast that
crosses a line only slides along it, at centre + half-width * sin(angle).

A coast is a number from 0 to 255: the map column where land begins or
ends. Its phase is coast + turn + 64, modulo 256. It comes in at the left
edge at phase 0, is in the middle at 64 and leaves on the right at 128.
From 129 to 255 it is behind the globe.

A strip of 8 x 1 pixels can only have two colours. The strips at the edge
of the globe need black, so each is all land or all sea.

The model never flips pixels as the Z80 does. It works out every picture
from the map alone, so an error on the Z80's screen cannot hide in it.
"""
import math

import numpy as np

from land_clean import LAND, SEAS
from smoothing import join_edges, nudge_coasts

STEPS = 256                             # map columns, and frames per turn
RADIUS, CENTRE_X, CENTRE_Y = 56, 128, 96
TOP, LINES = CENTRE_Y - RADIUS, 2 * RADIUS
LEFT_CELL, WIDE_CELLS = 9, 14           # the 14 x 14 cells of the globe
SHORTEST = 5        # drop land or sea narrower than this many columns
GAPS = 90                               # stars tried, as in the mock-up

# Spectrum colours: 0-7 normal, 8-15 bright
BLACK, WHITE, SEA, GREEN = 0, 7, 9, 12


def latitude(line):
    """Return the latitude of a globe line in degrees."""
    return math.degrees(math.asin((RADIUS - line - .5) / RADIUS))


def fill(shapes, lat):
    """Return which of the 256 map columns lie in the shapes."""
    lon = (np.arange(STEPS) + .5) * 360 / STEPS - 180
    filled = np.zeros(STEPS, bool)
    for shape in shapes:
        inside = np.zeros(STEPS, bool)
        for (x0, y0), (x1, y1) in zip(shape, shape[1:] + shape[:1]):
            if (lat < y0) != (lat < y1):
                inside ^= lon < (x1 - x0) * (lat - y0) / (y1 - y0) + x0
        filled |= inside
    return filled


def drop_short(land, shortest):
    """Drop land and sea narrower than this, the narrowest piece first."""
    land = land.copy()
    while True:
        edges = find_coasts(land)
        if len(edges) < 2:
            return land
        gaps = (np.roll(edges, -1) - edges) % STEPS
        k = gaps.argmin()
        if gaps[k] >= shortest:
            return land
        run = (edges[k] + np.arange(gaps[k])) % STEPS
        land[run] = ~land[run]


def make_map(shapes):
    """Return the map, 112 lines of 256 columns, as in the mock-up."""
    return np.array([drop_short(fill(shapes, latitude(line)), SHORTEST)
                     for line in range(LINES)])


def make_clean_map(shapes, seas, shortest=4, fine=3, fine_from=20):
    """Return a map without spikes.

    Land and sea narrower than `shortest` columns are dropped, or `fine`
    columns south of latitude `fine_from`. The islands there need it, and
    a column is wider on the screen near the equator.

    A map column that differs from both the line above and the line below
    takes their colour. So land and sea are at least two lines high.
    """
    land = np.array([fill(shapes, latitude(line))
                     & ~fill(seas, latitude(line)) for line in range(LINES)])
    for _ in range(20):
        before = land
        land = np.array([
            drop_short(row, fine if latitude(line) < fine_from else shortest)
            for line, row in enumerate(land)])
        padded = np.concatenate([land[:1], land, land[-1:]]).astype(int)
        land = padded[:-2] + padded[1:-1] + padded[2:] >= 2
        if (land == before).all():
            return land
    raise ValueError('the map does not settle')


def find_coasts(land):
    """Return the map columns where land begins or ends."""
    return np.flatnonzero(land != np.roll(land, 1))


def half_width(line):
    """Return half the width of the globe on a line, in pixels."""
    return math.sqrt(RADIUS ** 2 - (line + .5 - RADIUS) ** 2)


def shape_line(line):
    """Return the line whose shape of the sphere is used for this one.

    The southern half mirrors the northern. The 22 lines in the middle are
    all equally wide in pixels, and share five shapes, which saves memory.
    A coast there is never more than one pixel or frame out of place.
    """
    line = min(line, LINES - 1 - line)
    return line if line < 45 else min((line - 45) // 2 * 2 + 46, 54)


def coast_places(line):
    """Return the pixel where a coast stands, for phases 0 to 128.

    The pixels from there to the right belong to the map column that
    begins at the coast. In the middle of the globe a coast can move two
    pixels in a frame. If they lie in different screen bytes, it stops at
    the byte's end and catches up in the next frame. So every move changes
    one byte only.
    """
    half = half_width(shape_line(line))
    places = []
    for phase in range(STEPS // 2 + 1):
        x = half * math.sin((phase - 64) * math.pi / 128)
        place = math.ceil(round(CENTRE_X + x - .5, 9))
        if places and place > places[-1]:
            byte_end = places[-1] // 8 * 8 + 8
            place = min(place, byte_end)
        places.append(place)
    if places[-1] != math.ceil(round(CENTRE_X + half - .5, 9)):
        raise ValueError(f'line {line}: a coast never reaches the edge')
    return places


def find_stars(globe_cells):
    """Return the (x, y) of the stars, the same ones as in the mock-up."""
    places = np.random.default_rng(2).integers(0, [256, 192], (GAPS, 2))
    return sorted({(int(x), int(y)) for x, y in places
                   if not globe_cells[y // 8, x // 8]},
                  key=lambda star: star[::-1])


class Globe:
    """Everything that never changes, and picture() for what does."""

    def __init__(self, land=None, smooth=True):
        self.places = [coast_places(n) for n in range(LINES)]
        across = np.arange(256) + .5 - CENTRE_X
        self.disc = np.zeros((192, 256), bool)
        for n in range(LINES):
            self.disc[TOP + n] = np.abs(across) < half_width(n)
        cells = self.disc.reshape(24, 8, 32, 8)
        self.full_cells = cells.all((1, 3))     # no black sky in them
        self.globe_cells = cells.any((1, 3))
        self.stars = find_stars(self.globe_cells)
        self.sky = np.where(self.disc, SEA, BLACK).astype(np.uint8)
        for x, y in self.stars:
            self.sky[y, x] = WHITE
        strips = self.disc.reshape(192, 32, 8)
        self.full_strips = strips.all(2)        # 8 x 1, all globe
        self.edge_strips = strips.any(2) & ~self.full_strips
        # The last phase that has reached each pixel gives its map column.
        self.at = np.nonzero(self.disc)
        self.line = self.at[0] - TOP
        self.phase = np.array([
            np.searchsorted(self.places[n], x, 'right') - 1
            for n, x in zip(self.line, self.at[1])])
        pixels = self.line, self.at[1], self.phase
        if land is None:
            land = nudge_coasts(make_clean_map(LAND, SEAS), *pixels)
        self.land = land
        self.coasts = [[int(c) for c in find_coasts(row)] for row in land]
        # A strip at the edge has black in it, so all its land or sea has
        # one colour: that of the phase chosen for the strip.
        strips = {(int(y) - TOP, int(cell)):
                  (self.at[0] == y) & (self.at[1] // 8 == cell)
                  for y, cell in np.argwhere(self.edge_strips)}
        self.edges = {                  # {(line, cell): phase}
            place: self.choose_phase(place[0], self.phase[here])
            for place, here in strips.items()}
        if smooth:
            self.edges = join_edges(land, *pixels, self.edges)
        for place, here in strips.items():
            self.phase[here] = self.edges[place]

    def choose_phase(self, line, phases):
        """Return the phase that is wrong for the fewest pixels in a turn."""
        def errors(phase):
            return sum((land != np.roll(land, phase - p)).sum()
                       for p in phases)
        land = self.land[line]
        middle = np.median(phases)
        return min(range(int(phases.min()), int(phases.max()) + 1),
                   key=lambda p: (errors(p), abs(p - middle)))

    def picture(self, turn):
        """Return the TV picture as 192 x 256 Spectrum colours."""
        shown = self.sky.copy()
        column = (self.phase - 64 - turn) % STEPS
        shown[self.at] = np.where(self.land[self.line, column], GREEN, SEA)
        return shown

    def shown_lines(self):
        """Return the globe lines on which a coast can move."""
        return [n for n in range(LINES)
                if self.full_strips[TOP + n].any() and self.coasts[n]]

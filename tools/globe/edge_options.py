"""Mock up ways to show land at the globe's edge. The Z80 is not changed.

edge_options.py folder

An 8 x 8 cell has two colours, but a cell at the edge would need three:
black sky, blue sea and green land. Each option gets round that in its own
way and writes one turn as a film, <option>.raw:

now    no land in edge cells, as in part 1
cells  each edge cell is all green or all blue against the black,
       whichever covers more of the globe in it
ring   land ends on a smooth circle that lies wholly inside the full cells
lines  the colours of the edge cells are changed on every TV line, just
       ahead of the beam. So the choice between green and blue is made for
       a strip of 8 x 1 pixels and not for a cell

All are compared with the ideal: every pixel in its right colour.
"""
import sys
from pathlib import Path

import numpy as np

from globe_model import (CENTRE_X, CENTRE_Y, GREEN, LEFT_CELL, LINES, SEA,
                         STEPS, TOP, WIDE_CELLS, Globe)

BLACK_CELL, FULL_CELL = 0, 3            # what a strip needs, see strip_needs


def ideal_land(globe):
    """Return a function that gives the land of a turn, edge included."""
    y, x = np.nonzero(globe.disc)
    line = y - TOP
    phase = np.array([np.searchsorted(globe.places[n], at, 'right') - 1
                      for n, at in zip(line, x)])

    def land(turn):
        shown = np.zeros((192, 256), bool)
        shown[y, x] = globe.land[line, (phase - 64 - turn) % STEPS]
        return shown

    return land


def spread(values, high):
    """Turn one value per strip of `high` lines back into pixels."""
    return np.repeat(np.repeat(values, high, 0), 8, 1)


def majority(globe, land, high):
    """Return the land if every strip of high x 8 pixels has one colour."""
    size = 192 // high, high, 32, 8
    green = land.reshape(size).sum((1, 3))
    whole = globe.disc.reshape(size).sum((1, 3))
    return spread(2 * green > whole, high) & globe.disc


def ring_mask(globe, full):
    """Return the largest smooth disc inside the full cells, and its size."""
    y, x = np.mgrid[0:192, 0:256] + .5
    distance = np.hypot(x - CENTRE_X, y - CENTRE_Y)
    radius = distance[~full].min()
    return distance < radius, radius


def strip_needs(globe, land):
    """Return what each 8 x 1 strip of the globe's cells must have.

    0 black, 1 blue on black, 2 green on black, 3 green on blue.
    """
    cells = slice(LEFT_CELL, LEFT_CELL + WIDE_CELLS)
    disc = globe.disc[TOP:TOP + LINES].reshape(LINES, 32, 8)[:, cells]
    green = land[TOP:TOP + LINES].reshape(LINES, 32, 8)[:, cells].any(2)
    needs = np.where(green, 2, 1)
    needs[~disc.any(2)] = BLACK_CELL
    needs[disc.all(2)] = FULL_CELL
    return needs


def count_changes(needs):
    """Return how many cells must change colour before each globe line.

    A black strip has no pixels set, so any colour on black will do.
    """
    now = needs[0].copy()
    changes = np.zeros(LINES, int)
    for line in range(1, LINES):
        want = needs[line]
        change = (want != now) & ~((want == BLACK_CELL) & (now != FULL_CELL))
        changes[line] = change.sum()
        now[change] = want[change]
    return changes


def main():
    """Write the films and print the figures."""
    folder = Path(sys.argv[1])
    globe = Globe()
    ideal = ideal_land(globe)
    full = spread(globe.full_cells, 8)
    whole_strips = spread(globe.disc.reshape(192, 32, 8).all(2), 1)
    ring, radius = ring_mask(globe, full)
    films = {name: [] for name in ('now', 'cells', 'ring', 'lines')}
    wrong = {name: [] for name in films}
    changes = []
    for turn in range(STEPS):
        land = ideal(turn)
        by_line = np.where(whole_strips, land, majority(globe, land, 1))
        options = {
            'now': land & full,
            'cells': np.where(full, land, majority(globe, land, 8)),
            'ring': land & ring,
            'lines': by_line}
        for name, shown in options.items():
            picture = globe.sky.copy()
            picture[globe.disc] = np.where(shown, GREEN, SEA)[globe.disc]
            films[name].append(picture)
            wrong[name].append(int((shown != land).sum()))
        if (films['now'][-1] != globe.picture(turn)).any():
            sys.exit('FAIL: "now" is not the picture of part 1')
        changes.append(count_changes(strip_needs(globe, by_line)))
    print(f'the globe has {globe.disc.sum()} pixels, the ring option shows '
          f'land within {radius:.1f} pixels of the centre')
    for name, film in films.items():
        (folder / f'{name}.raw').write_bytes(np.stack(film).tobytes())
        print(f'{name:6} wrong pixels per frame: average '
              f'{np.mean(wrong[name]):6.1f}, most {max(wrong[name])}')
    changes = np.array(changes)
    print(f'lines: colour changes per frame: average '
          f'{changes.sum(1).mean():.0f}, most {changes.sum(1).max()}; '
          f'most before one line {changes.max()}')


if __name__ == '__main__':
    main()

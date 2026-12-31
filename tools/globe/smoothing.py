"""Take the nicks out of the coasts, for every frame of a turn at once.

A nick is a pixel that differs from the pixel above it and from the one
below it. Several side by side look like a stripe. They have two causes:

- At the globe's edge, all land or sea in a strip of 8 x 1 pixels gets the
  colour of one point. If that point jumps to and fro from line to line,
  even a straight coast comes out as stripes. join_edges() chooses the
  points of neighbouring strips together.
- Inside, neighbouring lines of a coast do not take their steps from pixel
  to pixel at the same time. nudge_coasts() moves coasts a little.

Both try the choices one by one, keep the best, and start again until
nothing gets better.
"""
import numpy as np

STEPS = 256
TURNS = np.arange(STEPS)
REACH = 2                               # columns a coast may be nudged
NUDGE_COST = 2                          # nicks in a turn, for each column
LEAST = 3                               # columns between two coasts
ROUNDS = 6


class Turn:
    """The land of every frame of a turn, as shown[line + 1, x, turn]."""

    def __init__(self, land, line, x, phase):
        """Take the land of the map, and the pixels of the globe."""
        lines = len(land)
        self.disc = np.zeros((lines + 2, 256, 1), bool)
        self.disc[line + 1, x] = True
        self.shown = np.zeros((lines + 2, 256, STEPS), bool)
        self.shown[line + 1, x] = land[
            line[:, None], (phase[:, None] - 64 - TURNS) % STEPS]

    def count_nicks(self, line, x):
        """Count the nicks on a line and its neighbours, near x."""
        rows = slice(max(1, line), min(len(self.shown) - 1, line + 3))
        above = slice(rows.start - 1, rows.stop - 1)
        below = slice(rows.start + 1, rows.stop + 1)
        across = slice(x.min(), x.max() + 1)
        shown, disc = self.shown, self.disc
        nicks = ((shown[rows, across] != shown[above, across])
                 & (shown[rows, across] != shown[below, across])
                 & disc[rows, across] & disc[above, across]
                 & disc[below, across])
        return int(nicks.sum())


def paint_line(coasts):
    """Return a line of the map from its [(column, True if land)]."""
    row = np.zeros(STEPS, bool)
    for (begin, land), (end, _) in zip(coasts, coasts[1:] + coasts[:1]):
        row[np.arange(begin, begin + (end - begin) % STEPS) % STEPS] = land
    return row


def keeps_apart(coasts, i):
    """Tell if a coast is still clear of the ones on both sides."""
    here = coasts[i][0]
    after = (coasts[(i + 1) % len(coasts)][0] - here) % STEPS
    before = (here - coasts[i - 1][0]) % STEPS
    return all(LEAST <= gap < STEPS - LEAST for gap in (before, after))


def nudge_coasts(land, line, x, phase):
    """Return the map with coasts moved by up to REACH columns."""
    land = land.copy()
    turn = Turn(land, line, x, phase)
    coasts = [[(int(c), bool(row[c]))
               for c in np.flatnonzero(row != np.roll(row, 1))]
              for row in land]
    first = [list(row) for row in coasts]
    for _ in range(ROUNDS):
        changed = False
        for n, row in enumerate(coasts):
            here = line == n
            across = x[here]
            columns = (phase[here][:, None] - 64 - TURNS) % STEPS
            for i, now in enumerate(row):
                options = []
                for step in range(-REACH, REACH + 1):
                    moved = list(row)
                    moved[i] = (first[n][i][0] + step) % STEPS, now[1]
                    if not keeps_apart(moved, i) and moved[i] != now:
                        continue
                    turn.shown[n + 1, across] = paint_line(moved)[columns]
                    cost = (turn.count_nicks(n, across)
                            + NUDGE_COST * abs(step))
                    options.append((cost, moved[i] != now, step, moved[i]))
                best = min(options)[3]
                changed |= best != now
                row[i] = best
                land[n] = paint_line(row)
                turn.shown[n + 1, across] = land[n][columns]
        if not changed:
            break
    return land


def join_edges(land, line, x, phase, edges):
    """Return better phases for the strips in edges, {(line, cell): phase}.

    Counts the nicks, and the pixels that differ from a globe without
    colour limits. A strip only takes a phase that one of its pixels has,
    or one between them.
    """
    turn = Turn(land, line, x, phase)
    ideal = turn.shown.copy()
    edges = dict(edges)
    pixels = {}
    for n, cell in edges:
        here = (line == n) & (x // 8 == cell)
        pixels[n, cell] = x[here], phase[here]

    def show(n, across, choice):
        turn.shown[n + 1, across] = land[n, (choice - 64 - TURNS) % STEPS]

    for (n, cell), choice in edges.items():
        show(n, pixels[n, cell][0], choice)
    for _ in range(ROUNDS):
        changed = False
        for (n, cell), (across, phases) in sorted(
                pixels.items(), key=lambda item: item[0]):
            now = edges[n, cell]
            options = []
            for choice in range(int(phases.min()), int(phases.max()) + 1):
                show(n, across, choice)
                wrong = turn.shown[n + 1, across] != ideal[n + 1, across]
                cost = int(wrong.sum()) + turn.count_nicks(n, across)
                options.append((cost, choice != now, choice))
            best = min(options)[2]
            changed |= best != now
            edges[n, cell] = best
            show(n, across, best)
        if not changed:
            break
    return edges

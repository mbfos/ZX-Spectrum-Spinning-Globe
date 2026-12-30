"""Work out the time and memory of the globe on paper, without running it.

budget.py

The times are the published T-states of the instructions in macros.asm
and of the main loop, counted for every frame of a turn. Waits for the
video chip are not in them; the last lines show how long they can get.
"""
import numpy as np

from globe_model import LINES, STEPS, TOP, Globe
from make_globe_tables import line_moves

FRAME = 69888
PICTURE, TV_LINE = 14336, 224           # the beam's first line, one line
HIDDEN, STAYS, MOVES = 21, 48, 80       # COAST in macros.asm
LINE_COST = 21
# From the interrupt to Draw_Done, without the coasts: up to 3 T until
# HALT notices it, 19 to answer it, JP 10, counting 16 + 6 + 16, RET 10,
# and the phase 10 + 7 + 11
FIXED = 3 + 19 + 10 + 38 + 10 + 28
WAIT = 6                                # longest wait for one access


def count(globe, lines, clipped):
    """Return coasts (in sight, moving, all) for each frame of a turn.

    `clipped` leaves out the moves in the cells at the globe's edge.
    """
    seen, moving = np.zeros((2, STEPS, len(lines)), int)
    for i, line in enumerate(lines):
        if clipped:
            step = np.array(line_moves(globe, line)[0]) > 0
        else:
            step = np.diff(globe.places[line]) > 0
        for coast in globe.coasts[line]:
            phase = (coast + np.arange(STEPS) + 64) % STEPS
            seen[:, i] += phase < 128
            moving[:, i] += (phase < 128) & step[phase % 128]
    stored = np.array([len(globe.coasts[line]) for line in lines])
    return seen, moving, stored


def report(title, globe, lines, clipped):
    """Print the budget for one set of lines."""
    seen, moving, stored = count(globe, lines, clipped)
    cost = (LINE_COST + stored * HIDDEN + seen * (STAYS - HIDDEN)
            + moving * (MOVES - STAYS))
    total = cost.sum(1) + FIXED
    worst = total.argmax()
    held = total + 2 * WAIT * moving.sum(1)
    beam = PICTURE + TV_LINE * (TOP + np.array(lines))
    ready = FIXED + np.cumsum(cost + 2 * WAIT * moving, axis=1)
    print(title)
    print(f'  coasts: {stored.sum()} stored on {len(lines)} lines, '
          f'in sight at most {seen.sum(1).max()}, '
          f'moving at most {moving.sum(1).max()}')
    print(f'  work: average {total.mean():.0f} T, worst {total[worst]} T '
          f'(turn {worst}), of {FRAME} T')
    print(f'  with the longest wait at every access: worst {held.max()} T, '
          f'spare {FRAME - held.max()} T')
    print(f'  least time from a finished line to the beam: '
          f'{(beam - ready).min()} T')
    pages = LINES // 2 - (8 if clipped else 0)
    print(f'  memory: {6 * len(lines) + 18 * stored.sum()} bytes for lines '
          f'and coasts, {256 * pages} for moves')


def main():
    """Print both budgets."""
    globe = Globe()
    print(f'The beam is away from the globe for {FRAME - LINES * TV_LINE} T '
          'of a frame')
    report('As in the mock-up, land only in whole cells:', globe,
           globe.shown_lines(), True)
    report('If land were drawn right up to the edge:', globe,
           list(range(LINES)), False)


if __name__ == '__main__':
    main()

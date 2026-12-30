"""Work out the time and memory of the globe on paper, without running it.

budget.py

The times are the published T-states of the instructions, counted for
every frame of a turn. Waits for the video chip are not in them.
"""
import numpy as np

from globe_model import LINES, STEPS, TOP, Globe
from make_globe_tables import (BEGIN, HIDDEN_COST, LINE_COST, PICTURE,
                               SEEN_COST, SHAPES, TV_LINE, WRITE_AT,
                               find_border, find_race, find_split,
                               lower_cost, make_race)

FRAME = 69888
COAST_BYTES, EVEN_BYTES, LINE_BYTES = 15, 17, 6


def report(globe):
    """Print the budget."""
    split = find_split(globe)
    border = find_border(globe, split)
    _, reset, _, lead, tail = make_race(globe)
    race_end = PICTURE + TV_LINE * (TOP + LINES - 2) + WRITE_AT + tail
    shown = globe.shown_lines()
    upper = [line for line in shown if line < border]
    coasts = np.concatenate([globe.coasts[line] for line in upper])
    phases = (coasts[None] + np.arange(1, STEPS + 1)[:, None] + 64) % STEPS
    seen = (phases < 128).sum(1)
    ends = (race_end + LINE_COST * len(upper) + HIDDEN_COST * len(coasts)
            + (SEEN_COST - HIDDEN_COST) * seen
            + 14 + 13 * (len(reset) - 2) + 17)
    lower = sum(len(globe.coasts[line]) for line in shown if line >= split)
    middle = sum(len(globe.coasts[line]) for line in range(border, split))
    print(f'coasts: {lower} on the lower lines, {middle} in the border, '
          f'{len(coasts)} on the upper lines, of which at most '
          f'{seen.max()} in sight')
    print(f'lower lines done at {BEGIN + lower_cost(globe, split)} T, beam '
          f'race from {find_race(lead)} to {race_end} T')
    print(f'all done at {ends.mean():.0f} T on average, {ends.max()} T at '
          f'worst, of {FRAME} T')
    code = (COAST_BYTES * len(coasts) + EVEN_BYTES * (lower + middle)
            + LINE_BYTES * len(shown))
    print(f'memory: map as code {code} bytes, moves {256 * len(SHAPES)}')


if __name__ == '__main__':
    report(Globe())

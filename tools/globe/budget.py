"""Work out the time of a frame on paper, without running it.

budget.py

The times are the published T-states of the instructions, counted for
every frame of a turn. Waits for the video chip are not in them; the last
line shows how long they can get.
"""
import numpy as np

from globe_model import LINES, STEPS, TOP, Globe
from make_globe_tables import (BEGIN, HIDDEN_COST, LINE_COST, PICTURE,
                               SEEN_COST, TV_LINE, WRITE_AT, find_split,
                               lower_cost, make_race)

FRAME = 69888
WAIT = 6                                # longest wait for one access


def main():
    """Print the budget."""
    globe = Globe()
    split = find_split(globe)
    _, reset, _, lead, tail = make_race(globe)
    lower = BEGIN + lower_cost(globe, split)
    race = PICTURE + TV_LINE * (TOP - 1) + WRITE_AT - lead
    race_end = PICTURE + TV_LINE * (TOP + LINES - 2) + WRITE_AT + tail
    reset_cost = 14 + 13 * (len(reset) - 2)
    upper = [line for line in globe.shown_lines() if line < split]
    coasts = np.concatenate([globe.coasts[line] for line in upper])
    phases = (coasts[None] + np.arange(1, STEPS + 1)[:, None] + 64) % STEPS
    seen = (phases < 128).sum(1)
    ends = (race_end + LINE_COST * len(upper) + HIDDEN_COST * len(coasts)
            + reset_cost + (SEEN_COST - HIDDEN_COST) * seen + 17)
    held = ends + 2 * WAIT * seen + WAIT * (len(reset) - 2)
    stored = sum(len(globe.coasts[line]) for line in globe.shown_lines())
    print(f'coasts: {stored - len(coasts)} on the lower lines, '
          f'{len(coasts)} on the upper, of which at most {seen.max()} in '
          'sight')
    print(f'lower lines done at {lower} T, beam race from {race} to '
          f'{race_end} T, idle in between {race - lower} T')
    print(f'all done at {ends.mean():.0f} T on average, {ends.max()} T at '
          f'worst, of {FRAME} T')
    print('with the longest wait at every screen access: worst '
          f'{held.max()} T, spare {FRAME - held.max()} T')


if __name__ == '__main__':
    main()

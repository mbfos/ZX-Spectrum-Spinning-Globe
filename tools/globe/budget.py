"""Work out the time and memory of the globe on paper, without running it.

budget.py

The times are the published T-states of the instructions, counted for
every frame of a turn. Waits for the video chip are not in them.
"""
from globe_model import LINES, TOP, Globe
from make_globe_tables import (BEGIN, SHAPES, find_border, find_early,
                               find_split, lower_cost, make_race,
                               upper_cost)

FRAME = 69888
COAST_BYTES, EVEN_BYTES, LINE_BYTES = 15, 17, 6


def report(globe):
    """Print the budget."""
    split = find_split(globe)
    border = find_border(globe, split)
    early = find_early(globe, border)
    race = make_race(globe, early)
    shown = globe.shown_lines()
    upper = [line for line in shown if line < border and line not in early]
    ends = (race['end'] + upper_cost(globe, upper)
            + 14 + 13 * (len(race['reset']) - 2) + 17)
    lower, middle, during, last = (
        sum(len(globe.coasts[line]) for line in lines) for lines in (
            range(split, LINES), range(border, split), early, upper))
    print(f'coasts: {lower} on the lower lines, {middle} in the border, '
          f'{during} during the race (lines {TOP + early[0]} to '
          f'{TOP + early[-1]}), {last} on the upper lines')
    print(f'lower lines done at {BEGIN + lower_cost(globe, split)} T, beam '
          f'race from {race["begin"]} to {race["end"]} T')
    print(f'all done at {ends.mean():.0f} T on average, {ends.max()} T at '
          f'worst (turn {ends.argmax()}), of {FRAME} T')
    code = (COAST_BYTES * last + EVEN_BYTES * (lower + middle + during)
            + LINE_BYTES * len(shown))
    print(f'memory: map as code {code} bytes, moves {256 * len(SHAPES)}')


if __name__ == '__main__':
    report(Globe())

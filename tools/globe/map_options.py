"""Show two cleaner maps beside the old one. The Z80 is not changed.

map_options.py folder

Writes one turn of the globe with each map: old.raw, simple.raw, rich.raw.
Prints the time and memory each would take in the program as it is now.
The rich one does not fit in it.
"""
import sys
from pathlib import Path

import numpy as np

import budget
from globe_model import STEPS, Globe, make_clean_map
from land_clean import LAND, SEAS, SIMPLE_LAND

BYTES = 15, 17                          # COAST and EVEN_COAST


def count_spikes(land):
    """Return how many pieces of land or sea are only one line high."""
    alone = ((land[1:-1] != land[:-2]) & (land[1:-1] != land[2:]))
    return int((alone & ~np.roll(alone, 1, 1)).sum())


def main():
    """Write the films and print the figures."""
    folder = Path(sys.argv[1])
    globes = {'old': Globe(),
              'simple': Globe(make_clean_map(SIMPLE_LAND, [], 5)),
              'rich': Globe(make_clean_map(LAND, SEAS))}
    for name, globe in globes.items():
        film = np.stack([globe.picture(turn) for turn in range(STEPS)])
        (folder / f'{name}.raw').write_bytes(film.tobytes())
        lower = budget.find_split(globe)
        cost = sum(len(globe.coasts[n]) * BYTES[n >= lower] + 6
                   for n in globe.shown_lines())
        print(f'== {name}: {count_spikes(globe.land)} one-line spikes, '
              f'the map as code takes {cost} bytes')
        budget.report(globe)


if __name__ == '__main__':
    main()

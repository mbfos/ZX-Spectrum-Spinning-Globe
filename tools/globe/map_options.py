"""Draw one turn of the globe with each of three maps.

map_options.py folder

Writes old.raw (the mock-up's map), simple.raw and rich.raw, the one the
demo uses. Prints the time and memory each takes on paper.
"""
import sys
from pathlib import Path

import numpy as np

import budget
from globe_model import STEPS, Globe, make_clean_map, make_map
from land import LAND as OLD_LAND
from land_clean import SIMPLE_LAND


def count_spikes(land):
    """Return how many pieces of land or sea are only one line high."""
    alone = ((land[1:-1] != land[:-2]) & (land[1:-1] != land[2:]))
    return int((alone & ~np.roll(alone, 1, 1)).sum())


def main():
    """Write the films and print the figures."""
    folder = Path(sys.argv[1])
    globes = {'old': Globe(make_map(OLD_LAND), smooth=False),
              'simple': Globe(make_clean_map(SIMPLE_LAND, [], 5, 5),
                              smooth=False),
              'rich': Globe()}
    for name, globe in globes.items():
        film = np.stack([globe.picture(turn) for turn in range(STEPS)])
        (folder / f'{name}.raw').write_bytes(film.tobytes())
        print(f'== {name}: {count_spikes(globe.land)} one-line spikes')
        budget.report(globe)


if __name__ == '__main__':
    main()

"""Compare the model with the mock-up, pixel by pixel.

compare_mock_up.py mock_up.raw      (made from the GIF by images.py unpack)

The model is given the mock-up's map for this. Cells at the globe's edge
are left out, because the mock-up shows no land in them. Elsewhere, a
pixel may only change one frame earlier or later than in the mock-up.
"""
import sys

import numpy as np

from globe_model import STEPS, Globe, make_map
from land import LAND


def main():
    """Compare all frames of one turn."""
    globe = Globe(make_map(LAND))
    mock = np.fromfile(sys.argv[1], np.uint8).reshape(-1, 192, 256)
    if len(mock) != STEPS:
        sys.exit(f'FAIL: the mock-up has {len(mock)} frames, not {STEPS}')
    edge = np.repeat(np.repeat(globe.globe_cells & ~globe.full_cells,
                               8, 0), 8, 1)
    differ = []
    for turn, frame in enumerate(mock):
        picture = globe.picture(turn)
        wrong = (frame != picture) & ~edge
        near = ((picture == mock[turn - 1])
                | (picture == mock[(turn + 1) % STEPS]))
        if (wrong & ~near).any():
            sys.exit(f'FAIL: frame {turn} differs from the mock-up')
        differ.append(int(wrong.sum()))
    print('PASS model against mock-up: inside the edge, only '
          f'{np.mean(differ):.1f} pixels a frame differ (at most '
          f'{max(differ)}), and they change one frame earlier or later')


if __name__ == '__main__':
    main()

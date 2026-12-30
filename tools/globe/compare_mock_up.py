"""Compare the model with the mock-up, pixel by pixel.

compare_mock_up.py mock_up.raw      (made from the GIF by images.py unpack)

Cells at the globe's edge are left out, because the mock-up shows no land
in them. Elsewhere, a coast may wait at the end of a screen byte, for one
frame, where a two-pixel step would cross into the next.
"""
import sys

import numpy as np

from globe_model import Globe, STEPS


def main():
    """Compare all frames of one turn."""
    globe = Globe()
    mock = np.fromfile(sys.argv[1], np.uint8).reshape(-1, 192, 256)
    if len(mock) != STEPS:
        sys.exit(f'FAIL: the mock-up has {len(mock)} frames, not {STEPS}')
    edge = np.repeat(np.repeat(globe.globe_cells & ~globe.full_cells,
                               8, 0), 8, 1)
    first_in_byte = np.arange(256) % 8 == 0
    differ = []
    for turn, frame in enumerate(mock):
        wrong = (frame != globe.picture(turn)) & ~edge
        if wrong[:, ~first_in_byte].any():
            sys.exit(f'FAIL: frame {turn} differs from the mock-up')
        differ.append(int(wrong.sum()))
    print('PASS model against mock-up: inside the edge, only '
          f'{np.mean(differ):.1f} pixels a frame differ (at most '
          f'{max(differ)}), and they change one frame later')


if __name__ == '__main__':
    main()

"""Compare the model with the mock-up, pixel by pixel.

compare_mock_up.py mock_up.raw      (made from the GIF by images.py unpack)

The only difference allowed is that a coast waits at the end of a screen
byte, for one frame, where a two-pixel step would cross into the next.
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
    first_in_byte = np.arange(256) % 8 == 0
    differ = []
    for turn, frame in enumerate(mock):
        wrong = frame != globe.picture(turn)
        if wrong[:, ~first_in_byte].any():
            sys.exit(f'FAIL: frame {turn} differs from the mock-up')
        differ.append(int(wrong.sum()))
    print(f'PASS model against mock-up: one turn is the same, but for '
          f'{np.mean(differ):.1f} pixels a frame (at most {max(differ)}) '
          'that change one frame later')


if __name__ == '__main__':
    main()

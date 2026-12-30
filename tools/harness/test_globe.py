"""Check the Z80 globe against the Python model, frame by frame.

test_globe.py program.bin symbols frames steady|shaken|speccy|late
              [film.raw]

Every frame is drawn from what the video chip read while the beam moved,
so flicker, a torn line or a late write counts as wrong pixels.

steady  real 48K timing
shaken  the same, but every frame reaches its HALT 0 to 3 T late in turn,
        so the interrupt is answered in all four phases of the HALT
speccy  shaken, with the simpler timing of the Speccy emulator
late    a test of this test: the race with the beam starts 224 T late, one
        TV line. The pictures must come out wrong, though the memory at
        the end of every frame is the same as in a run that is on time

film.raw gets one full turn, 256 frames, beginning with turn 0 as the
mock-up does.
"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools' / 'globe'))

from beam import ATTRS, SCREEN, SCREEN_END, Beam, colours  # noqa: E402
from globe_model import STEPS, Globe  # noqa: E402
from spectrum import FRAME, Spectrum, read_symbols  # noqa: E402

HOLD_UP = 224                           # T-states, for "late"
STAGES = ('Draw', 'Border', 'Race', 'Upper', 'Reset', 'Draw_Done')


class Margins:
    """How close the writes came to the TV beam, in T-states.

    `before` is the least time from a write to the beam's next visit to
    that byte, and `after` the least time since its last visit.
    """

    def __init__(self):
        self.before = {'pixels': FRAME, 'colours': FRAME}
        self.after = dict(self.before)

    def add(self, beam):
        """Look at one frame's writes."""
        data = np.array(beam.writes)
        when, at = data[:, 0] - beam.began, data[:, 1]
        low = at < ATTRS
        here = at[low] - SCREEN
        y = here >> 5 & 0xC0 | here >> 2 & 0x38 | here >> 8 & 7
        self.note('pixels', beam.pixel_read[y, here & 31][:, None]
                  - when[low][:, None])
        here = at[~low] - ATTRS
        y = (here >> 5)[:, None] * 8 + np.arange(8)
        self.note('colours', beam.attr_read[y, (here & 31)[:, None]]
                  - when[~low][:, None])

    def note(self, kind, gaps):
        """Take in the times from writes to visits, in this frame."""
        for shift in (-FRAME, 0, FRAME):
            ahead = gaps + shift
            if (ahead >= 0).any():
                self.before[kind] = min(self.before[kind],
                                        int(ahead[ahead >= 0].min()))
            if (ahead < 0).any():
                self.after[kind] = min(self.after[kind],
                                       int(-ahead[ahead < 0].max()))


def count_meetings(globe):
    """Return how often two coasts of a line share a pixel in a turn."""
    meetings = 0
    for line in globe.shown_lines():
        for turn in range(STEPS):
            phases = [(c + turn + 64) % STEPS for c in globe.coasts[line]]
            places = [globe.places[line][p] for p in phases if p <= 128]
            meetings += len(places) - len(set(places))
    return meetings


def lateness(mode, number, sym):
    """Return where to lose how many T-states in a frame, or None."""
    if mode == 'steady':
        return None
    if mode == 'late':
        return sym['Race'], HOLD_UP
    return sym['Draw_Done'], number * 7 // 4 % 4


def start(sym, contended):
    """Return a Spectrum about to begin its first frame, and its Beam."""
    zx = Spectrum(sys.argv[1], sym['Program'], sym['Start'], contended)
    zx.run_to(sym['Main_Loop'])
    beam = Beam(zx)
    last = beam.run_frame()
    beam.show()
    return zx, beam, last


def test_late(sym, frames):
    """Make sure that the recorder notices what the memory hides."""
    globe = Globe()
    zx, beam, _ = start(sym, True)
    good, other, _ = start(sym, True)
    wrong_frames = 0
    for number in range(1, frames + 1):
        beam.run_frame((), lateness('late', number, sym))
        other.run_frame()
        shown = colours(*beam.show())
        other.show()
        wrong_frames += int((shown != globe.picture(number)).any())
        if (bytes(zx.mem[SCREEN:SCREEN_END])
                != bytes(good.mem[SCREEN:SCREEN_END])):
            sys.exit('FAIL: the late run has different memory')
    if wrong_frames < frames // 2:
        sys.exit(f'FAIL: only {wrong_frames} wrong pictures were noticed')
    print(f'PASS one line late on purpose: {wrong_frames} of {frames} '
          'pictures come out wrong, though the memory is right after each')


def main():
    """Run the program and report."""
    sym = read_symbols(sys.argv[2])
    frames, mode = int(sys.argv[3]), sys.argv[4]
    if mode == 'late':
        test_late(sym, frames)
        return
    globe = Globe()
    zx, beam, last = start(sym, mode != 'speccy')
    pixels = bytes(zx.mem[SCREEN:ATTRS])
    screen = None                       # with its colours, after one turn
    count = zx.words(sym['Frames'], 1)[0]
    marks, film, margins = [], [], Margins()
    wrong_frames = wrong_pixels = missed = turns = 0
    first_wrong = None
    for number in range(1, frames + 1):
        now = beam.run_frame([sym[name] for name in STAGES],
                             lateness(mode, number, sym))
        missed += now // FRAME - last // FRAME - 1
        last = now
        marks.append([beam.marks[sym[name]] for name in STAGES])
        margins.add(beam)
        shown = colours(*beam.show())
        wrong = shown != globe.picture(number)
        if wrong.any():
            wrong_frames += 1
            wrong_pixels += int(wrong.sum())
            if first_wrong is None:
                y, x = np.argwhere(wrong)[0]
                first_wrong = f'frame {number}, line {y}, pixel {x}'
        if number % STEPS == 0:
            turns += 1
            after = bytes(zx.mem[SCREEN:SCREEN_END])
            screen = screen or after
            if after != screen or after[:len(pixels)] != pixels:
                sys.exit(f'FAIL: the screen has changed after turn {turns}')
        if number <= STEPS:
            film.append(shown)
    counted = zx.words(sym['Frames'], 1)[0] - count & 0xFFFF
    marks = np.array(marks)
    ends = marks[:, -1]
    print(f'{mode}, {frames} frames: {missed} missed, {wrong_frames} wrong '
          f'frames, {wrong_pixels} wrong pixels')
    print(f'  a frame ends at: average {ends.mean():.0f} T, worst '
          f'{ends.max()} T, spare in the worst frame {FRAME - ends.max()} T '
          f'of {FRAME}')
    for i, name in enumerate(STAGES[:-1]):
        length = marks[:, i + 1] - marks[:, i]
        print(f'  {name:6} starts {marks[:, i].min():5}-'
              f'{marks[:, i].max():<5} takes {length.mean():7.0f} average, '
              f'{length.max():5} worst')
    for kind in ('pixels', 'colours'):
        print(f'  nearest writes, {kind}: {margins.after[kind]} T after the '
              f'beam, {margins.before[kind]} T before it')
    print(f'  the screen was the same, byte for byte, after each of {turns} '
          f'turns; coasts shared a pixel {count_meetings(globe)} times '
          'in a turn')
    if len(sys.argv) > 5:
        film.insert(0, film.pop())      # turn 256 is turn 0
        Path(sys.argv[5]).write_bytes(np.stack(film).tobytes())
    if missed or wrong_frames or counted != frames & 0xFFFF or not turns:
        sys.exit(f'FAIL: first wrong at {first_wrong}')
    print('  PASS')


if __name__ == '__main__':
    main()

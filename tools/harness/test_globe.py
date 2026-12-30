"""Check the Z80 globe against the Python model, frame by frame.

test_globe.py program.bin symbols frames steady|shaken|speccy|late
              [film.raw]

Every frame is drawn from what the video chip read while the beam moved,
so flicker, a torn line or a late write counts as wrong pixels.

steady  real 48K timing
shaken  the same, but every frame reaches its HALT 0 to 3 T late in turn,
        so the interrupt is answered in all four phases of the HALT
speccy  shaken, with the simpler timing of the Speccy emulator
late    a test of this test: drawing is held up until the beam is on the
        globe. The pictures must come out torn, though the memory is right
        at the end of every frame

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

HOLD_UP = 24000                         # T-states, for "late"


class Margins:
    """How close any write came to the TV beam, in T-states."""

    def __init__(self):
        self.after = self.before = FRAME
        self.where = 0, 0

    def add(self, beam, number):
        """Look at one frame's writes to the pixels."""
        data = np.array([w for w in beam.writes if w[1] < ATTRS])
        at = data[:, 1] - SCREEN
        y = at >> 5 & 0xC0 | at >> 2 & 0x38 | at >> 8 & 7
        ahead = beam.pixel_read[y, at & 31] - (data[:, 0] - beam.began)
        late = ahead < 0
        if late.any():
            self.after = min(self.after, int(-ahead[late].max()))
        ahead = np.where(late, FRAME, ahead)
        if ahead.min() < self.before:
            self.before = int(ahead.min())
            self.where = number, int(y[ahead.argmin()])


def memory_picture(zx):
    """Return the colours that the memory holds now, beam or no beam."""
    line = np.arange(192)
    rows = (line & 0xC0) << 5 | (line & 7) << 8 | (line & 0x38) << 2
    memory = np.frombuffer(bytes(zx.mem[SCREEN:SCREEN_END]), np.uint8)
    cells = np.arange(32)
    return colours(memory[rows[:, None] + cells],
                   memory[6144 + (line >> 3)[:, None] * 32 + cells])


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
        return sym['Draw'], HOLD_UP
    return sym['Draw_Done'], number * 7 // 4 % 4


def main():
    """Run the program and report."""
    sym = read_symbols(sys.argv[2])
    frames, mode = int(sys.argv[3]), sys.argv[4]
    zx = Spectrum(sys.argv[1], sym['Program'], sym['Start'],
                  mode != 'speccy')
    globe = Globe()
    zx.run_to(sym['Main_Loop'])
    beam = Beam(zx)
    last = beam.run_frame()
    beam.show()
    screen = bytes(zx.mem[SCREEN:SCREEN_END])
    count = zx.words(sym['Frames'], 1)[0]
    ends, film, margins = [], [], Margins()
    wrong_frames = wrong_pixels = bad_memory = missed = turns = 0
    first_wrong = None
    for number in range(1, frames + 1):
        now = beam.run_frame((sym['Draw_Done'],),
                             lateness(mode, number, sym))
        missed += now // FRAME - last // FRAME - 1
        last = now
        ends.append(beam.marks[sym['Draw_Done']])
        margins.add(beam, number)
        shown = colours(*beam.show())
        wanted = globe.picture(number)  # the first Draw makes turn 1
        wrong = shown != wanted
        if wrong.any():
            wrong_frames += 1
            wrong_pixels += int(wrong.sum())
            if first_wrong is None:
                y, x = np.argwhere(wrong)[0]
                first_wrong = f'frame {number}, line {y}, pixel {x}'
        if mode == 'late':
            bad_memory += int((memory_picture(zx) != wanted).any())
        if number % STEPS == 0:
            turns += 1
            if bytes(zx.mem[SCREEN:SCREEN_END]) != screen:
                sys.exit(f'FAIL: the screen has changed after turn {turns}')
        if number <= STEPS:
            film.append(shown)
    counted = zx.words(sym['Frames'], 1)[0] - count & 0xFFFF
    if mode == 'late':
        if bad_memory or wrong_frames < frames // 2:
            sys.exit(f'FAIL: the recorder saw {wrong_frames} torn pictures '
                     f'of {frames}, and {bad_memory} were bad in memory')
        print(f'PASS late on purpose: {wrong_frames} of {frames} pictures '
              'come out torn, though the memory looks right after each')
        return
    ends = np.array(ends)
    print(f'{mode}, {frames} frames: {missed} missed, {wrong_frames} wrong '
          f'frames, {wrong_pixels} wrong pixels')
    print(f'  work per frame: average {ends.mean():.0f} T, worst '
          f'{ends.max()} T (turn {ends.argmax() + 1}), spare in the worst '
          f'frame {FRAME - ends.max()} T of {FRAME}')
    print(f'  nearest write: {margins.before} T before the beam, in frame '
          f'{margins.where[0]} on line {margins.where[1]}; '
          + ('none after it' if margins.after == FRAME
             else f'{margins.after} T after it'))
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

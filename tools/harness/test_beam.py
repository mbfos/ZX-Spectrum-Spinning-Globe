"""Test the beam recorder with simple pictures whose answers are known.

test_beam.py beam_test.bin beam_test.sym

A small Z80 program changes six bytes at known moments. The answers are
worked out here from the published timing of a 48K Spectrum, on their
own, without using the recorder's code. The moment is moved through every
phase of the beam, and the picture has to change on the right TV line.
"""
import sys
from concurrent.futures import ProcessPoolExecutor

from beam import Beam
from spectrum import FRAME, Spectrum, read_symbols


def access_start(moment):
    """Return when a screen access that is ready at `moment` starts.

    From 14335, for 128 T of each line, the wait is 6 5 4 3 2 1 0 0.
    """
    past = moment - 14335
    if 0 <= past < 192 * 224 and past % 224 < 128:
        return moment + max(0, 6 - past % 8)
    return moment


def read_time(line, column, attribute):
    """Return when the video chip reads a byte of a strip."""
    return (14338 + 224 * line + 8 * (column // 2) + 2 * (column % 2)
            + attribute)


def check_strip(attrs, access, row, column, colour):
    """Check the eight lines of one strip. Return the first new line."""
    got = [int(v) for v in attrs[8 * row:8 * row + 8, column]]
    want = [colour if access < read_time(8 * row + i, column, 1) else 0
            for i in range(8)]
    if got != want:
        sys.exit(f'FAIL row {row} column {column}, write at {access}: '
                 f'shows {got}, not {want}')
    return want.count(0)


def try_place(place):
    """Try many moments around one strip. Return (cases, pictures)."""
    row, column = place
    sym = read_symbols(sys.argv[2])
    cases, results = 0, set()
    line = 8 * row + 3
    centre = (read_time(line, column, 1) - 100) // 26
    for passes in range(centre - 48, centre + 48):
        for pairs in range(8):          # 0 to 7 T earlier
            zx = Spectrum(sys.argv[1], sym['Start'], sym['Start'])
            zx.mem[sym['Slide']:sym['Slide'] + 2 * pairs] = (
                [0x3E, 0] * pairs)
            screen = 0x4000 | (line & 0xC0) << 5 | (
                line & 7) << 8 | (line & 0x38) << 2 | column
            for name, value in (
                    ('Wait_Count', passes), ('Pixel_At', screen),
                    ('Colour_At', 0x5800 + row * 32 + column),
                    ('Push_At', 0x5800 + row * 32 + column + 2)):
                at = sym[name] + 1
                zx.mem[at:at + 2] = value.to_bytes(2, 'little')
            at = sym['Word_At'] + 4     # one line below the first byte
            zx.mem[at:at + 2] = (screen + 256).to_bytes(2, 'little')
            beam = Beam(zx)
            beam.run_frame()        # up to the first interrupt
            beam.show()
            beam.run_frame((sym['Colour_At'],))
            pixels, attrs = beam.show()
            # each figure below follows from the instruction times
            colour = access_start(beam.marks[sym['Colour_At']] + 17)
            pixel = access_start(colour + 3 + 17)
            word = access_start(pixel + 3 + 20)
            word_high = access_start(word + 3)
            high = access_start(word_high + 3 + 25)
            low = access_start(high + 3)
            # the PUSH overwrites the first colour later on
            got = attrs[8 * row:8 * row + 8, column]
            want = []
            for i in range(8):
                read = read_time(8 * row + i, column, 1)
                want.append(0x20 if low < read else
                            0x38 if colour < read else 0)
            if [int(v) for v in got] != want:
                sys.exit(f'FAIL: {got} is not {want}')
            results.add(tuple(want))
            check_strip(attrs, high, row, column + 1, 0x10)
            shown = pixels[line, column] == 0xFF
            if shown != (pixel < read_time(line, column, 0)):
                sys.exit(f'FAIL pixel written at {pixel}')
            for x, when, byte in ((column, word, 0x7E),
                                  (column + 1, word_high, 0xFF)):
                early = when < read_time(line + 1, x, 0)
                if pixels[line + 1, x] != (byte if early else 0):
                    sys.exit(f'FAIL word written at {when}')
            if zx.time % FRAME >= 32:
                sys.exit('FAIL: the interrupt came late')
            cases += 1
    return cases, results


def main():
    """Test five places at once, each in its own process."""
    with ProcessPoolExecutor(5) as pool:
        done = list(pool.map(try_place, (
            (0, 0), (0, 1), (5, 9), (12, 22), (23, 30))))
    cases = sum(count for count, _ in done)
    results = set().union(*(pictures for _, pictures in done))
    print(f'PASS recorder: {cases} moments, {len(results)} different '
          'pictures, all as worked out by hand')


if __name__ == '__main__':
    main()

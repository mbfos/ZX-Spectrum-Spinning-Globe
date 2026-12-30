"""Draw what the TV really shows, not what memory holds at the end.

The video chip reads a pixel byte and an attribute for each 8-pixel strip
at a fixed moment in the frame. This module runs the Z80 one instruction
at a time, notes the moment of every write to the screen, and then draws
each strip with the bytes that were there when the chip read them.

Times are T-states after the interrupt, on a stock 48K. The chip's reads
come in groups of four (pixels, attribute, pixels, attribute), then four
T-states of rest, 16 groups per line. The first group starts at 14338.
Contention begins at 14335 and only lets the Z80 in during the rests, so
one T-state more or less in FIRST_READ changes nothing in line.

The Speccy emulator is simpler. It has no contention, and it draws a whole
TV line at one moment. A probe program run in Speccy 5.9 showed a write
that ended 14 T into a line, and missed one that ended 18 T into it. So
SPECCY_LINE is 16.
"""
import numpy as np

from spectrum import FRAME, PC, SP, T

FIRST_READ = 14338
LINE = 224
SCREEN, ATTRS, SCREEN_END = 0x4000, 0x5800, 0x5B00
INT_LENGTH = 32                         # the interrupt line stays low

_group = np.arange(32) // 2 * 8 + np.arange(32) % 2 * 2
PIXEL_READ = FIRST_READ + np.arange(192)[:, None] * LINE + _group
ATTR_READ = PIXEL_READ + 1
SPECCY_LINE = 16
SPECCY_READ = np.repeat(
    14336 + SPECCY_LINE + np.arange(192)[:, None] * LINE, 32, axis=1)

BC, DE, HL = 2, 4, 6                    # register numbers of high bytes
HALT, EI = 0x76, 0xFB
IFF = 26


def _delay(moment):
    """Return how long the video chip holds up a memory access."""
    moment = moment % FRAME - 14335
    if moment < 0 or moment % LINE >= 128 or moment >= 192 * LINE:
        return 0
    return (6, 5, 4, 3, 2, 1, 0, 0)[moment % 8]


def _pairs():
    """Return {opcode: how it writes} for the plain instructions.

    How: the kind of target, where its address is found, and how many
    T-states the instruction runs before its first write. Rarer ways to
    write (INC (HL), SET, EX (SP),HL) are left out: Beam.show stops with
    an error if a program uses one of them on the screen.
    """
    table = {op: ('at', HL, 4) for op in range(0x70, 0x78) if op != HALT}
    table |= {0x36: ('at', HL, 7), 0x02: ('at', BC, 4), 0x12: ('at', DE, 4),
              0x32: ('byte', 1, 10), 0x22: ('word', 1, 10)}
    table |= dict.fromkeys((0xC5, 0xD5, 0xE5, 0xF5), ('push', 0, 5))
    table |= dict.fromkeys((0xC7, 0xCF, 0xD7, 0xDF, 0xE7, 0xEF, 0xF7, 0xFF),
                           ('push', 0, 5))
    table[0xCD] = ('push', 0, 11)      # CALL
    return table


PLAIN = _pairs()
EXTENDED = {op: ('word', 2, 14) for op in (0x43, 0x53, 0x63, 0x73)}
EXTENDED |= {op: ('at', DE, 11) for op in (0xA0, 0xA8, 0xB0, 0xB8)}
INDEXED = {0xE5: ('push', 0, 9), 0x22: ('word', 2, 14)}


class Beam:
    """Run a Spectrum and remember when the screen was written."""

    def __init__(self, zx):
        self.zx = zx
        self.delay = _delay if zx.contended else lambda moment: 0
        self.pixel_read = PIXEL_READ if zx.contended else SPECCY_READ
        self.attr_read = ATTR_READ if zx.contended else SPECCY_READ
        self.began = zx.time - zx.time % FRAME
        self.pixels = np.frombuffer(
            bytes(zx.mem[SCREEN:ATTRS]), np.uint8).copy()
        self.attrs = np.frombuffer(
            bytes(zx.mem[ATTRS:SCREEN_END]), np.uint8).copy()
        self.writes = []                # (time in frame, address, byte)
        self.marks = {}                 # {address: times it was reached}

    def step(self):
        """Run one instruction. Return True if an interrupt followed it."""
        zx = self.zx
        reg, mem = zx.reg, zx.mem
        place, before = reg[PC], reg[T]
        opcode = mem[place]
        if opcode == HALT and reg[IFF] and place >= 0x8000:
            # Waiting takes 4 T at a time. Skip most of it at once.
            rest = (FRAME - before % FRAME) // 4 - 1
            if rest > 0:
                reg[T] += 4 * rest
        if opcode in (0xDD, 0xFD):
            how = INDEXED.get(mem[place + 1])
        elif opcode == 0xED:
            how = EXTENDED.get(mem[place + 1])
        else:
            how = PLAIN.get(opcode)
        targets = ()
        if how:
            kind, where, after = how
            if kind == 'at':
                targets = (reg[where] * 256 + reg[where + 1],)
            elif kind == 'push':
                targets = (reg[SP] - 1, reg[SP] - 2)
            else:
                at = mem[place + where] + mem[place + where + 1] * 256
                targets = (at, at + 1) if kind == 'word' else (at,)
            if not SCREEN <= targets[0] < SCREEN_END:
                targets = ()
        zx.cpu.run()
        if targets:
            moment = before + after
            for address in targets:
                moment += self.delay(moment)
                # the byte is in memory by the end of the second T-state
                self.writes.append((moment + 1, address, mem[address]))
                moment += 3
            if moment != reg[T] and how[2] != 11:
                raise RuntimeError(f'the clocks disagree at {place:04X}')
        if reg[IFF] and reg[T] % FRAME < INT_LENGTH and opcode != EI:
            zx.cpu.accept_interrupt(reg, mem, place)
            return True
        return False

    def run_frame(self, watch=(), late=None):
        """Run until the next interrupt. Return its time.

        `watch` holds addresses; self.marks gets the times within the
        frame at which each of them was reached. `late` is (address, T):
        lose that many T-states on reaching the address.
        """
        reg = self.zx.reg
        self.writes = []
        self.marks = {}
        self.began = reg[T] - reg[T] % FRAME
        watch = frozenset(watch)
        step = self.step
        limit = reg[T] + 2 * FRAME
        while not step():
            if late and reg[PC] == late[0]:
                reg[T] += late[1]
                late = None
            if reg[PC] in watch:
                self.marks.setdefault(reg[PC], reg[T] - self.began)
            if reg[T] > limit:
                raise RuntimeError('no interrupt for two frames')
        return reg[T]

    def show(self):
        """Return (pixel bytes, attributes) as read, 192 x 32 each.

        Call it once after each run_frame. It also checks that no write
        was overlooked: the bytes noted must add up to the real memory.
        """
        line = np.arange(192)
        rows = (line & 0xC0) << 5 | (line & 7) << 8 | (line & 0x38) << 2
        cells = np.arange(32)
        pixels = self.pixels[rows[:, None] + cells].copy()
        attrs = self.attrs[(line >> 3)[:, None] * 32 + cells].copy()
        if self.writes:
            data = np.array(self.writes)
            when = data[:, 0] - self.began
            where, value = data[:, 1], data[:, 2]
            low = where < ATTRS
            at = where[low] - SCREEN
            y = at >> 5 & 0xC0 | at >> 2 & 0x38 | at >> 8 & 7
            x = at & 31
            early = when[low] <= self.pixel_read[y, x]
            pixels[y[early], x[early]] = value[low][early]
            self.pixels[at] = value[low]
            at = where[~low] - ATTRS
            x = at & 31
            for i in range(8):
                y = (at >> 5) * 8 + i
                early = when[~low] <= self.attr_read[y, x]
                attrs[y[early], x[early]] = value[~low][early]
            self.attrs[at] = value[~low]
        memory = bytes(self.zx.mem[SCREEN:SCREEN_END])
        if self.pixels.tobytes() + self.attrs.tobytes() != memory:
            raise RuntimeError('a write to the screen was not recorded')
        return pixels, attrs


def colours(pixels, attrs):
    """Return the 192 x 256 Spectrum colours of a frame.

    They are 0-7, or 8-15 for the bright ones. Bright black is black.
    """
    bits = np.unpackbits(pixels, axis=1).astype(bool)
    ink = np.repeat(attrs & 7, 8, axis=1)
    paper = np.repeat(attrs >> 3 & 7, 8, axis=1)
    bright = np.repeat(attrs >> 3 & 8, 8, axis=1)
    colour = np.where(bits, ink, paper)
    return np.where(colour, colour | bright, 0).astype(np.uint8)

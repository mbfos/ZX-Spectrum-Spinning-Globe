"""Run assembled code in a cycle-counted 48K Spectrum.

Uses SkoolKit's simulator, with contended memory switched on as on a real
Spectrum, or off as in the Speccy emulator. This is emulation: nothing
here has been checked on a real machine.
"""
import re
from pathlib import Path

from skoolkit import ROM48, CCMIOSimulator, CSimulator, read_bin_file

FRAME = 69888
PC, SP, T = 24, 12, 25                  # register numbers


def read_symbols(path):
    """Return {label: address} from an sjasmplus symbol file."""
    text = Path(path).read_text()
    return {name: int(value, 16) for name, value in
            re.findall(r'^(\S+): EQU 0x([0-9A-F]+)', text, re.M)}


class Spectrum:
    """A 48K Spectrum with a program loaded and ready to start.

    The program can also be a whole 64K memory image, saved while the
    demo was playing, with its interrupts running. Without contention
    the Z80 always runs at full speed.
    """

    def __init__(self, binary, origin, start, contended=True):
        memory = [0] * 65536
        memory[:16384] = read_bin_file(ROM48)
        code = Path(binary).read_bytes()
        registers = {'PC': start, 'SP': 0x7FF0}
        state = {'iff': 0, 'im': 1, 'tstates': 0}
        if len(code) == 65536:
            origin = 0
            registers['I'], state = 0xFE, {'iff': 1, 'im': 2, 'tstates': 0}
        memory[origin:origin + len(code)] = code
        self.contended = contended
        if contended:
            self.cpu = CCMIOSimulator(memory, registers, state)
        else:
            self.cpu = CSimulator(memory, registers, state, {
                'fast_djnz': False, 'fast_ldir': False})
        self.mem = self.cpu.memory
        self.reg = self.cpu.registers

    @property
    def time(self):
        """Return T-states since the start."""
        return self.reg[T]

    def run_to(self, address):
        """Run, with interrupts, until PC reaches address."""
        self.cpu.run(self.reg[PC], address, True)
        return self.time

    def words(self, address, count):
        """Return signed 16-bit words from memory."""
        raw = bytes(self.mem[address:address + 2 * count])
        return [int.from_bytes(raw[i:i + 2], 'little', signed=True)
                for i in range(0, len(raw), 2)]

    def screen(self, border=0):
        """Return the display file, attributes and border colour."""
        return bytes(self.mem[0x4000:0x5B00]) + bytes((border,))

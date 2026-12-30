"""Load the finished tape as a real Spectrum would, then watch it.

test_tape.py program.bin symbols tape

The ROM's own loader reads the tape and BASIC starts the program. The
first frames must match the Python model, as the TV would show them.
"""
import contextlib
import io
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools' / 'globe'))

from skoolkit import CCMIOSimulator, tap2sna  # noqa: E402
from skoolkit.snapshot import Snapshot  # noqa: E402

from beam import Beam, colours  # noqa: E402
from globe_model import Globe  # noqa: E402
from spectrum import Spectrum, read_symbols  # noqa: E402

WATCHED = 256                           # frames


def load_tape(tape, program, origin, start):
    """Return a Spectrum that has just loaded the tape."""
    home = os.getcwd()
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, 'demo.tap').write_bytes(tape.read_bytes())
        os.chdir(folder)                # it takes C: for a web address
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                tap2sna.main(['--start', str(start), 'demo.tap', 'demo.z80'])
            state = Snapshot.get('demo.z80')
        finally:
            os.chdir(home)
    zx = Spectrum(program, origin, start)
    memory = list(zx.mem[:16384]) + list(state.ram(-1))
    zx.cpu = CCMIOSimulator(
        memory, {'PC': state.pc, 'SP': state.sp, 'I': state.i,
                 'R': state.r, 'IX': state.ix, 'IY': state.iy},
        {'iff': state.iff1, 'im': state.im, 'tstates': state.tstates})
    zx.mem, zx.reg = zx.cpu.memory, zx.cpu.registers
    code = Path(program).read_bytes()
    if bytes(zx.mem[origin:origin + len(code)]) != code:
        sys.exit('FAIL: the tape did not load correctly')
    return zx


def main():
    """Load, run and compare."""
    sym = read_symbols(sys.argv[2])
    zx = load_tape(Path(sys.argv[3]), sys.argv[1], sym['Program'],
                   sym['Start'])
    zx.run_to(sym['Main_Loop'])
    beam = Beam(zx)
    beam.run_frame()
    beam.show()
    globe = Globe()
    for number in range(1, WATCHED + 1):
        beam.run_frame()
        if (colours(*beam.show()) != globe.picture(number)).any():
            sys.exit(f'FAIL: frame {number} after loading looks wrong')
    print(f'PASS tape: loads, and the first {WATCHED} frames '
          'look right')


if __name__ == '__main__':
    main()

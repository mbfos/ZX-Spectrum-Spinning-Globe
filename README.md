# Spinning globe

A solid Earth, 112 pixels across, turns in front of the stars at 50 frames per
second on a stock 48K ZX Spectrum. One turn takes 256 frames, 5.1 seconds. There
is no sound and nothing to press.

**Where it stands: part 1, the proof of speed.** It runs the mock-up's map at
full speed. The map still has the mock-up's faults: land is cut off in square
steps near the edge, and there are stray one-line spikes.

**Tested in emulation only.** Nothing here has run on a real Spectrum. How
smooth the movement feels has to be judged by eye, on a 50 Hz screen.

## Build and run

```powershell
powershell -ExecutionPolicy Bypass -File build.ps1 -Run
```

This makes the tables, assembles, runs every test, and makes the tape and the
GIFs, in about 12 seconds. It stops at the first error, warning or failed test.
`-Run` opens the tape in Speccy.

| Output in `builds` | What it is |
|---|---|
| `spinning-globe.tap` | The demo |
| `spinning-globe.gif` | One turn, as the TV shows it |
| `compare.gif`, `compare.png` | The mock-up and the Z80 side by side |

It needs sjasmplus, Python 3.12 with NumPy and SkoolKit, a Python with Pillow
(3.14 here) and `bin2tap.exe`, at the paths at the top of `build.ps1`.

## How it works

The globe stands upright, so every TV line is one latitude, and a coast that
crosses it only slides along it. Nothing is redrawn. In each frame, and for each
coast in sight, a table gives the pixels between its old and its new place, and
the program flips those. Everything else stays on the screen.

- **Two coasts meeting** cannot leave a mark. The order of flips does not
  matter, and two flips of the same pixel cancel out.
- **Coming in and going out** needs no special case. A coast starts on the
  globe's edge without changing a pixel, and ends on the other edge.
- **One screen byte per move.** A coast moves 0, 1 or 2 pixels. If two pixels
  would lie in different bytes, it takes the second one a frame later. That is
  the only difference from the mock-up: 0.9 pixels a frame on average, 6 at most.
- **No tearing.** The interrupt comes when the beam has long left the globe.
  Drawing starts then, from the top line down, and every line is finished before
  the beam comes back to it.

**Worked out live:** the turning. Each frame, the place of every coast is found
from the map and the turn, and its pixels are flipped.

**Prepared on the PC:** the map as a list of coasts per line, the table of moves
for each of 48 half-widths (the shape of the sphere), the stars, and the globe's
picture at turn 0, which the turning starts from.

## Measured figures

T means T-states: the Z80 runs 3.5 million a second, 69,888 in each TV frame.
Each column is 3,328 frames in a row, 13 turns.

| | Real 48K timing | Speccy timing |
|---|---|---|
| Work per frame, average | 21,229 T | 21,111 T |
| Work per frame, worst | 25,288 T (36%) | 25,064 T |
| Spare in the worst frame | 44,600 T (64%) | 44,824 T |
| Missed frames | 0 | 0 |
| Pixels that differ from the Python model | 0 | 0 |
| Nearest write before the beam arrives | 19,408 T | 19,536 T |

The Speccy emulator has no contended memory and draws each TV line at one
moment, so it is tested separately. A third run of 3,328 frames reached its HALT
up to 3 T late, in turn, and made no difference (25,289 T at worst).

| Memory | Bytes |
|---|---|
| Whole program, 0x8000 to 0xD8FF | 22,784 |
| of which moves | 12,288 |
| of which map, as unrolled code | 8,316 |
| of which picture at turn 0, colours and stars | 1,962 |
| Still free below the stack, from 0xD900 | 9,456 |

## The budget on paper

`tools/globe/budget.py` adds up the instruction times for every frame of a turn,
without running anything. Speccy timing agrees with it to the T-state.

| | As in the mock-up | Land right to the edge |
|---|---|---|
| Coasts stored | 432 | 468 |
| In sight, at most | 287 | 310 |
| Moving, at most | 196 | 235 |
| Work, average | 21,111 T | 23,729 T |
| Work, worst | 25,064 T | 28,151 T |
| Worst, with the longest wait at every screen access | 27,416 T | 30,971 T |
| Map and moves | 20,604 bytes | 23,432 bytes |

The left column leaves out the 22 lines where the mock-up can show no land. The
right one draws them all. It does not include changing any colours at the edge.

A coast costs 21 T behind the globe, 48 T if it stays on its pixel and 80 T if it
moves, plus 21 T for each line.

## The tests

The harness runs the Z80 one instruction at a time with contended memory and
notes when each byte of the screen is written. Then it draws every 8-pixel strip
with the bytes the video chip fetched at that moment. So flicker and tearing show
up as wrong pixels. It began as the recorder of the `endless-floor` project.

| Test | What it checks |
|---|---|
| `test_beam.py` | The recorder: 3,840 write times around the beam, with answers worked out from the published timing |
| `test_globe.py ... late` | The recorder again: the globe drawn too late on purpose. 332 of 512 pictures come out torn, though the memory looks right after each |
| `compare_mock_up.py` | The Python model against the mock-up |
| `test_globe.py` | Every frame against the model, and the whole screen against the start after each turn |
| `test_tape.py` | The tape loads through the ROM, and the first turn is right |

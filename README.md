# Spinning globe

A solid Earth, 112 pixels across, turns in front of the stars at 50 frames per
second on a stock 48K ZX Spectrum. One turn takes 256 frames, 5.1 seconds. There
is no sound and nothing to press.

**Where it stands: land reaches the edge of the globe, and the map is clean.** The
map is hand-drawn from general knowledge, with no outside map data. Where a coast
crosses the very edge, a one-line stripe can still show for a moment,
about once in every four frames.
Sulawesi and the Philippines are left out, because there is no time left for them.

**Tested in emulation only.** Nothing here has run on a real Spectrum. How
smooth the movement feels has to be judged by eye, on a 50 Hz screen.

## Try it

Load `builds/spinning-globe.tap` in an emulator set to a 48K Spectrum.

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
| `map-before-after.gif`, `.png` | The globe with the mock-up's map, and as it is now |

It needs sjasmplus, Python 3.12 with NumPy and SkoolKit, a Python with Pillow
(3.14 here) and `bin2tap.exe`, at the paths at the top of `build.ps1`.

To only assemble the code, sjasmplus is enough. The files in `src/gen` are made by
`tools/globe/make_globe_tables.py`, and are kept here so that this works:

```
sjasmplus --inc=src/gen src/spinning_globe.asm
```

This writes `builds/spinning-globe.bin`, which loads and starts at 28672. Commit
`src/gen` and the tape again after any change to the map or the tables.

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
  a small difference from the mock-up: inside the edge, and with the mock-up's map,
  1.8 pixels a frame change one frame earlier or later.
- **No spikes.** When the map is made, land or sea that is only one line high is
  taken out, and so are pieces narrower than 4 of the 256 map columns, or 3 south of
  20 degrees north. The islands there need it.
- **Few nicks and stripes.** On the PC, coasts are nudged by at most 2 map columns
  so that neighbouring lines step together. This leaves five bumps in the map that
  are one line high, but only 1 or 2 columns wide. At the edge, the points that
  decide the colours are chosen together with the lines above and below. See
  `tools/globe/smoothing.py`.
- **Land at the edge.** A cell of 8 x 8 pixels holds two colours, but at the edge
  of the globe there are three: black, blue and green. So the program changes the
  colours of the edge cells on every TV line, just ahead of the beam. Then the
  choice between green and blue is made for a strip of 8 x 1 pixels.
- **No tearing.** Every line is drawn while the beam is somewhere else.

One frame, in T-states after the interrupt:

| Part | Starts at | Takes |
|---|---|---|
| Lower: move the coasts on lines 112 to 151. Always the same time | 80 | 13,582 |
| Border: move the coasts on lines 102 to 111. Always the same time | 13,662 | 9,428 |
| Race: look up and write the edge colours, 224 T for each line. Lines 62 to 65 are moved here too, for the next frame | 23,090 | 25,001 |
| Upper: move the coasts on the other lines from 40 to 101, for the next frame | 48,091 | 21,014 at worst |
| Reset: put back the colours a frame starts with | 69,105 at the latest | 240 |

In the Border part, the beam is drawing the sky above the globe. The video chip
slows down the screen memory during each line's picture, by an amount that differs
between machines. So the program moves two coasts in each line's border instead,
where nothing gets in the way, and stays in step for the race. It does the same on
17 lines in the race that have no colours to change.

The edge colours are written after a line's picture and before the next one. The
video chip never holds up the Z80 then, so the race keeps in step without help.

**Worked out live:** the turning. Each frame, the place of every coast is found
from the map and the turn, and its pixels are flipped. The edge colours are looked
up in the map, line by line, as the beam goes down.

**Prepared on the PC:** the map, as a list of coasts per line and as a bitmap for
the edge; the table of moves for each of 50 half-widths (the shape of the sphere, with the
almost equal lines in the middle sharing tables);
which point of the globe decides the colour of each edge strip; the order of the
colour changes; the stars; and the first picture, which the turning starts from.

## Measured figures

T means T-states: the Z80 runs 3.5 million a second, 69,888 in each TV frame.
Each column is 3,328 frames in a row, 13 turns.

| | Real 48K timing | Speccy timing |
|---|---|---|
| A frame's work ends at, average | 66,943 T | 66,718 T |
| A frame's work ends at, worst | 69,344 T (99%) | 69,071 T |
| Spare at the end of the worst frame | 544 T | 817 T |
| Missed frames | 0 | 0 |
| Pixels that differ from the Python model | 0 | 0 |
| Nearest colour change after the beam has read the old one | 42 T | 117 T |
| Nearest colour change before the beam reads the new one | 102 T | 54 T |

The Speccy emulator has no contended memory and draws each TV line at one
moment, so it is tested separately. A third run of 3,328 frames reached its HALT
up to 3 T late, in turn, and made no difference (69,346 T at worst).

| Wrong pixels per frame, against a globe without colour limits | Average | Most |
|---|---|---|
| No land in edge cells, as in the mock-up | 607 | 822 |
| Colours changed on every line | 63 | 153 |

| Nicks, per frame | Average | Most |
|---|---|---|
| Pixels unlike both the one above and the one below, before smoothing | 20.3 | 69 |
| The same now | 8.7 | 24 |
| Lines with such a stripe at least 3 pixels wide, before smoothing | 1.41 | 11 |
| The same now | 0.29 | 3 |

| Memory | Bytes |
|---|---|
| Fast memory used, 0x8000 to 0xFBFF | 31,744 |
| of which moves | 12,800 |
| of which map, as code (652 coasts) | 10,920 |
| of which bitmap of the map | 3,584 |
| of which race with the beam, without its coasts | 3,887 |
| Fast memory still free below the stack | 496 |
| Slow memory, only used at the start, 0x7000 to 0x7FFF | 4,096 |

`tools/globe/budget.py` adds up the instruction times for every frame of a turn,
without running anything. It agrees with Speccy timing, to within the 3 T it can
take the HALT to notice the interrupt.

## The tests

The harness runs the Z80 one instruction at a time with contended memory and
notes when each byte of the screen is written. Then it draws every 8-pixel strip
with the bytes the video chip fetched at that moment. So flicker and tearing show
up as wrong pixels. It began as the recorder of the `endless-floor` project.

| Test | What it checks |
|---|---|
| `test_beam.py` | The recorder: 3,840 write times around the beam, with answers worked out from the published timing |
| `test_globe.py ... late` | The recorder again: the race one TV line late on purpose. All 512 pictures come out wrong, though the memory is right after each |
| `compare_mock_up.py` | The Python model against the mock-up |
| `test_globe.py` | Every frame against the model, and the whole screen after each turn |
| `test_tape.py` | The tape loads through the ROM, and the first turn is right |

## Who did what

[mbfos](https://github.com/mbfos) set the goals and the limits, chose between the mock-ups and judged
the results by eye. Claude, Anthropic's AI model, wrote the code, the tests and
this page.

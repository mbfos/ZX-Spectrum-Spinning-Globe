# Project: ZX Spectrum Z80 Assembly



## Coding rules

- Output ONLY complete, ready-to-assemble .asm files. Never snippets unless asked.

- Do not narrate reasoning. No "First I need to...", no "Let me think about...".

- Do not ask clarifying questions. Make a decision and write the code.

- When fixing a bug, add ONE comment line explaining it, then fix it. No prose.

- Never write pseudocode. Write real Z80 assembly (sjasmplus syntax).

- If something is uncertain, pick the simpler option and implement it.

- For any complex math (sine tables, cosine tables, fixed-point scaling,
  screen address calculations, etc.) write a Python script to compute the
  values. build.ps1 runs it, and the .asm files include the result.
  Do not calculate by hand or approximate.



## Python table workflow

- tools/globe/make_globe_tables.py writes the tables to src/gen, from the
  reference model in tools/globe/globe_model.py. Change the model first and
  look at its frames, then change the Z80.
  To regenerate everything: powershell -ExecutionPolicy Bypass -File build.ps1

- Follow PEP 8. Use the math module or NumPy

- Output format: 16 values per DEFB line with a comment showing the index range



## Project context

- Assembler: sjasmplus

- Target: ZX Spectrum 48K, one load, no sound, a steady 50 fps

- Entry point: ORG 0x7000 (src/spinning_globe.asm). 0x7000-0x7FFF only holds
  what runs once at the start; the main loop is at 0x8000

- Output: builds/spinning-globe.bin, builds/spinning-globe.tap

- Interrupt mode: IM 2 (counts frames), only ever met in HALT. It leaves
  interrupts off and may change HL

- Screen base: 0x4000, attributes: 0x5800. Both are contended: keep code,
  tables and the stack at 0x8000 or above

- Stack: 0xFDF0 (0xFDFD-0xFF00 holds the interrupt jump and table)



## Rules of the drawing

- Coasts are moved by flipping pixels, so one missed or doubled flip stays on
  the screen for ever. Every coast must be taken through every phase once

- A move never reaches into a second screen byte (coast_places sees to it)

- The race with the beam depends on exact timing. From the interrupt to the end
  of Race every path must take the same time, and nothing there may touch the
  screen while the video chip is reading it. The generator works out the pauses
  from the instruction times in macros.asm: change both together

- Time and memory are nearly full. After any change to the map in land_clean.py,
  check the worst frame and Program_End. land.py is only the mock-up's old map

- Each line must be finished before the beam gets there. The screen memory at
  the end of a frame does not show what the TV showed: judge pictures only
  through tools/harness/beam.py

- The tape must draw correctly in Speccy too. It has no contended memory and
  draws each TV line at one moment

"""Write the tables of the globe for the Z80 into a folder.

make_globe_tables.py src/gen

config.asm       sizes, and the colours
moves.asm        for each half-width and phase: which byte a coast changes,
                 and which of its pixels, on its way to the next phase
coasts.asm       the map: one LINE or COAST macro for each line and coast
start.asm        the globe at turn 0, its colours, and the stars
"""
import sys
from pathlib import Path

from globe_model import (GREEN, LEFT_CELL, LINES, SEA, TOP, WIDE_CELLS,
                         Globe)

HALF_TURN = 128
SKY_ATTR = 0x07                         # white stars on black
EDGE_ATTR = 0x40 | SEA & 7              # bright: sea on black sky
GLOBE_ATTR = 0x40 | (SEA & 7) << 3 | GREEN & 7      # land on sea


def screen_address(x, y):
    """Return the address of the screen byte that holds a pixel."""
    return (0x4000 | (y & 0xC0) << 5 | (y & 7) << 8 | (y & 0x38) << 2
            | x >> 3)


def table_page(line):
    """Return the number of a line's page. Mirrored lines share it."""
    return min(line, LINES - 1 - line) - 8


def line_moves(globe, line):
    """Return (columns, masks): what to flip after phases 0 to 127.

    Column 0 means that the coast stays on the same pixel, or that its
    pixel is in a cell which shows no land.
    """
    places = globe.places[line]
    full = globe.full_cells[(TOP + line) // 8]
    columns, masks = [], []
    for old, new in zip(places, places[1:]):
        column, mask = 0, 0
        if new > old and full[old // 8]:
            if old // 8 != (new - 1) // 8:
                raise ValueError('a move reaches into a second byte')
            column = old // 8
            mask = sum(0x80 >> x % 8 for x in range(old, new))
        columns.append(column)
        masks.append(mask)
    return columns, masks


def rows(directive, values, digits=2):
    """Return assembler lines with 16 values each and their index range."""
    lines = []
    for at in range(0, len(values), 16):
        part = values[at:at + 16]
        text = ', '.join(f'0x{value:0{digits}X}' for value in part)
        lines.append(f'        {directive}    {text}'
                     f'  ; {at}-{at + len(part) - 1}')
    return lines


def make_moves(globe):
    """Return moves.asm: a 256-byte page for each half-width."""
    lines = ['; Page n belongs to globe lines n + 8 and 103 - n. Bytes 0-127',
             '; are screen columns, or 0 for no move. Bytes 128-255 are the',
             '; pixels to flip.']
    for page in range(LINES // 2 - 8):
        columns, masks = line_moves(globe, page + 8)
        lines += [f'; page {page}'] + rows('DEFB', columns + masks)
    return lines


def make_coasts(globe):
    """Return coasts.asm: the map as macros, from the top line down."""
    lines = ['; Each LINE sets the table page and the screen line. The',
             '; COASTs after it are the map columns where land begins or',
             '; ends on that line.']
    for line in globe.shown_lines():
        address = screen_address(0, TOP + line)
        lines.append(f'        LINE    {table_page(line)}, 0x{address:04X}'
                     f'      ; TV line {TOP + line}')
        lines += [f'        COAST   {coast}' for coast in globe.coasts[line]]
    return lines


def make_start(globe):
    """Return start.asm: the first picture, its colours and the stars."""
    picture = globe.picture(0)
    pixels, attrs = [], []
    cells = range(LEFT_CELL, LEFT_CELL + WIDE_CELLS)
    for y in range(TOP, TOP + LINES):
        for cell in cells:
            ink = GREEN if globe.full_cells[y // 8, cell] else SEA
            strip = picture[y, cell * 8:cell * 8 + 8]
            pixels.append(sum(0x80 >> i for i in range(8)
                              if strip[i] == ink))
    for row in range(TOP // 8, (TOP + LINES) // 8):
        for cell in cells:
            attrs.append(GLOBE_ATTR if globe.full_cells[row, cell] else
                         EDGE_ATTR if globe.globe_cells[row, cell] else
                         SKY_ATTR)
    lines = ['Start_Pixels:                   ; 112 lines of 14 bytes']
    lines += rows('DEFB', pixels)
    lines += ['Start_Attrs:                    ; 14 rows of 14 cells']
    lines += rows('DEFB', attrs)
    lines += ['Star_List:                      ; address, pixel']
    stars = {}
    for x, y in globe.stars:
        address = screen_address(x, y)
        stars[address] = stars.get(address, 0) | 0x80 >> x % 8
    for address, bits in stars.items():
        lines += [f'        DEFW    0x{address:04X}',
                  f'        DEFB    0x{bits:02X}']
    return lines, len(stars)


def main():
    """Write the four files."""
    folder = Path(sys.argv[1])
    globe = Globe()
    start, stars = make_start(globe)
    config = {
        'GLOBE_LEFT': LEFT_CELL, 'GLOBE_TOP': TOP, 'GLOBE_LINES': LINES,
        'GLOBE_CELLS': WIDE_CELLS, 'MOVE_PAGES': LINES // 2 - 8,
        'STARS': stars, 'SKY_ATTR': SKY_ATTR}
    files = {
        'config': [f'{name:15} EQU {value}'
                   for name, value in config.items()],
        'moves': make_moves(globe), 'coasts': make_coasts(globe),
        'start': start}
    for name, lines in files.items():
        text = '\n'.join(['; Made by make_globe_tables.py. Do not edit.']
                         + lines) + '\n'
        (folder / f'{name}.asm').write_text(text, newline='\n')
    print(f'tables: {HALF_TURN * 2 * (LINES // 2 - 8)} bytes of moves, '
          f'{sum(len(globe.coasts[n]) for n in globe.shown_lines())} coasts '
          f'on {len(globe.shown_lines())} lines, {stars} star bytes')


if __name__ == '__main__':
    main()

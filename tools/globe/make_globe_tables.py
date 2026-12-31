"""Write the tables of the globe for the Z80 into a folder.

make_globe_tables.py src/gen

config.asm       sizes, colours and the length of one wait
moves.asm        for each half-width and phase: which byte a coast changes,
                 and which of its pixels, on its way to the next phase
lower.asm        the map as LINE and EVEN_COAST macros, for the lines that
                 are drawn before the beam comes, in a fixed time
upper.asm        the same with COAST, for the lines drawn after the beam
race.asm         the colours of the edge, line by line, in step with the beam
border.asm       the lines above those, two coasts for each TV line that the
                 beam draws before it gets to the globe
reset.asm        colours to put back for the next frame
map.asm          one bit for each map column and line, to look up the edge
start.asm        the first picture, its colours, and the stars
"""
import sys
from pathlib import Path

import numpy as np

from globe_model import (GREEN, LEFT_CELL, LINES, SEA, STEPS, TOP,
                         WIDE_CELLS, Globe, shape_line)

SHAPES = sorted({shape_line(line) for line in range(LINES)})

SKY_ATTR = 0x07                         # white stars on black
SEA_ATTR = 0x40 | SEA & 7               # bright: sea on black sky
LAND_ATTR = 0x40 | GREEN & 7            # land on black sky
GLOBE_ATTR = 0x40 | (SEA & 7) << 3 | GREEN & 7      # land on sea

# T-states, counted from the interrupt
PICTURE, TV_LINE = 14336, 224           # the first line, and one line
# From the interrupt to the first coast: 2 T on average until HALT notices
# it, 19 to answer it, JP 10, counting 16 + 6 + 16, RET 10, phase 10 + 7
BEGIN = 2 + 19 + 10 + 38 + 10 + 17
SAFE = 60                               # stop this long before the picture
WRITE_AT = 124      # when the colours of the next line start to be written,
                    # after the start of a line. The picture ends at 128 and
                    # the first byte is written 10 T later
LINE_COST, EVEN_COST = 21, 79           # the macros in macros.asm
HIDDEN_COST, SEEN_COST = 21, 69
TO_SCREEN = 58      # an even coast touches the screen after this long. Two
                    # in a row take 97 T from the first touch to the last.
BORDER_AT = 123     # when the first does so, after the start of a line. The
                    # chip lets the Z80 in from 125 to 222, and the start of
                    # a frame can be 2 T early or 1 T late
BORDER_END = 4 + 10                     # INC C, LD DE
EARLY_FROM = 88     # from this TV line on, coasts are moved during the race
PAUSES = {38: 'PAUSE38', 21: 'PAUSE21', 7: 'LD      L, 0', 4: 'NOP'}
PAUSE_BYTES = {38: 2, 21: 2, 7: 2, 4: 1}


def screen_address(x, y):
    """Return the address of the screen byte that holds a pixel."""
    return (0x4000 | (y & 0xC0) << 5 | (y & 7) << 8 | (y & 0x38) << 2
            | x >> 3)


def table_page(line):
    """Return the number of the page with a line's moves."""
    return SHAPES.index(shape_line(line))


def line_moves(globe, line):
    """Return (columns, masks): what to flip after phases 0 to 127.

    Column 0 means that the coast stays on the same pixel, or that its
    pixel is in a strip at the globe's edge. Every coast behind the globe
    is taken for one at phase 0, so that phase must not move.
    """
    places = globe.places[line]
    full = globe.full_strips[TOP + line]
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
    if columns[0]:
        raise ValueError(f'line {line}: a coast moves at phase 0')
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
    lines = ['; Bytes 0-127 of a page are screen columns, or 0 for no move.',
             '; Bytes 128-255 are the pixels to flip.']
    for page, line in enumerate(SHAPES):
        columns, masks = line_moves(globe, line)
        lines += [f'; page {page}'] + rows('DEFB', columns + masks)
    return lines


def lower_cost(globe, split):
    """Return the T-states of the coasts from line `split` down."""
    return sum(LINE_COST + EVEN_COST * len(globe.coasts[line])
               for line in globe.shown_lines() if line >= split)


def find_split(globe):
    """Return the first of the lines that are drawn before the beam.

    As many as can be finished before the video chip begins to get in the
    way, because the time they take must not vary.
    """
    return min(line for line in range(LINES)
               if BEGIN + lower_cost(globe, line) <= PICTURE - SAFE)


def find_border(globe, split):
    """Return the first line that is drawn in the border's time.

    A line always has an even number of coasts, so they come in pairs.
    """
    first, room = split, TOP - 1
    while room >= len(globe.coasts[first - 1]) // 2:
        first -= 1
        room -= len(globe.coasts[first]) // 2
    return first


def coast_pairs(globe, lines):
    """Return [(line, instructions, T-states to the first screen access)].

    Each entry moves two coasts of one line.
    """
    pairs = []
    for line in lines:
        coasts = globe.coasts[line]
        for i in range(0, len(coasts), 2):
            work = [line_macro(line)] if i == 0 else []
            work += [f'        EVEN_COAST {coast}'
                     for coast in coasts[i:i + 2]]
            pairs.append((line, work,
                          TO_SCREEN + (LINE_COST if i == 0 else 0)))
    return pairs


def make_border(globe, first, split, race_begins):
    """Return border.asm: two coasts for each line above the globe.

    Everything takes a fixed time, and the screen is only touched while
    the beam is in the border. The last pause ends as the race begins.
    """
    lines = []
    now = BEGIN + lower_cost(globe, split)
    pairs = coast_pairs(globe, range(first, split))
    for tv_line, (_, work, ticks) in enumerate(pairs):
        begin = PICTURE + TV_LINE * tv_line + BORDER_AT - ticks
        lines += [f'; while the beam is on TV line {tv_line}']
        lines += pause(begin - now) + work
        now = begin + ticks - TO_SCREEN + 2 * EVEN_COST
    return lines + pause(race_begins - BORDER_END - now)


def upper_cost(globe, lines):
    """Return the T-states of COAST lines, for each turn."""
    total = np.zeros(STEPS, int)
    for line in lines:
        total += LINE_COST + HIDDEN_COST * len(globe.coasts[line])
        for coast in globe.coasts[line]:
            phase = (coast + np.arange(1, STEPS + 1) + 64) % STEPS
            total += (SEEN_COST - HIDDEN_COST) * (phase < 128)
    return total


def find_early(globe, border):
    """Return the lines to move during the race: those that help most.

    They are neighbours, and well above EARLY_FROM.
    """
    room = make_race(globe)['idle']
    upper = [line for line in globe.shown_lines() if line < border]
    whole = upper_cost(globe, upper)
    best = whole.max(), []
    for i in range(len(upper)):
        for j in range(i + 1, len(upper) + 1):
            run = upper[i:j]
            size = sum(len(globe.coasts[line]) // 2 for line in run)
            if size > room or TOP + run[-1] >= EARLY_FROM - 8:
                break
            best = min(best, ((whole - upper_cost(globe, run)).max(), run))
    return best[1]


def line_macro(line):
    """Return the LINE macro of a globe line."""
    return (f'        LINE    {table_page(line)}, '
            f'0x{screen_address(0, TOP + line):04X}      '
            f'; TV line {TOP + line}')


def make_coasts(globe, wanted, macro):
    """Return the map of some lines as macros, from the top line down."""
    lines = ['; Each LINE sets the table page and the screen line. The',
             '; coasts after it are the map columns where land begins or',
             '; ends on that line.']
    for line in globe.shown_lines():
        if line in wanted:
            lines.append(line_macro(line))
            lines += [f'        {macro} {coast}'
                      for coast in globe.coasts[line]]
    return lines


def pause(ticks):
    """Return instructions that take exactly this long, in few bytes."""
    if ticks < 0:
        raise ValueError('there is no time left')
    best = {0: (0, [])}
    for total in range(4, ticks + 1):
        options = [(best[total - t][0] + size, best[total - t][1] + [t])
                   for t, size in PAUSE_BYTES.items() if total - t in best]
        if options:
            best[total] = min(options)
    return [f'        {PAUSES[t]}' for t in best[ticks][1]]


def strip_state(globe, line, cell):
    """Return 'sky', 'edge' or 'full' for a strip of a globe line."""
    if globe.full_strips[TOP + line, cell]:
        return 'full'
    return 'edge' if globe.edge_strips[TOP + line, cell] else 'sky'


def make_race(globe, early=()):
    """Return a dictionary with the race and what belongs to it.

    race   race.asm. The colours for a line are looked up while the beam
           draws the line before. They are written after its picture and
           before the next one, when the video chip never holds up the
           Z80. So each line takes exactly as long as the beam does.
    reset  reset.asm, attrs the colours a frame starts with
    begin, end  T-states of the race
    idle   how many lines have no colours to write. On those, two coasts
           each are moved, as in the border above the globe. They belong
           to the lines in `early`. Only idle lines from EARLY_FROM on
           count: the beam has passed the lines of `early` by then
    """
    cells = range(LEFT_CELL, LEFT_CELL + WIDE_CELLS)
    first = {}                          # colours by (cell row, cell)
    for row in range(TOP // 8, (TOP + LINES) // 8):
        for cell in cells:
            state = strip_state(globe, row * 8 - TOP, cell)
            ever = globe.globe_cells[row, cell]
            first[row, cell] = (GLOBE_ATTR if state == 'full' else
                                SEA_ATTR if ever else SKY_ATTR)
    held = dict(first)
    pairs = coast_pairs(globe, early)
    race, idle, start, now = [], 0, None, None
    page, ready = None, True            # what H holds; if DE is as for EDGE
    last = None                         # the line LINE was last used for
    for line in range(LINES):
        row, bit = (TOP + line) // 8, 1 << line % 8
        before = PICTURE + TV_LINE * (TOP + line - 1)   # the line before
        edges = [cell for cell in cells if (line, cell) in globe.edges]
        full = [cell for cell in cells
                if strip_state(globe, line, cell) == 'full'
                and held[row, cell] != GLOBE_ATTR]
        if not edges and not full:
            if TOP + line < EARLY_FROM:
                continue
            idle += 1
            if pairs:
                coast_line, work, ticks = pairs.pop(0)
                if last != coast_line and 'LINE' not in work[0]:
                    # the colours have used the registers since
                    work = [line_macro(coast_line)] + work
                    ticks += LINE_COST
                last = coast_line
                begin = before + BORDER_AT - ticks
                race += [f'; while the beam is on TV line {TOP + line - 1}']
                race += pause(begin - now) + work
                now = begin + ticks - TO_SCREEN + 2 * EVEN_COST
                page, ready = None, False
            continue
        work, ticks, last = [], 0, None
        if edges and not ready:
            work.append('        LD      DE, 5 * 256 + SEA_ATTR')
            ticks += 10
            ready = True
        if edges and page != line // 8:
            page = line // 8
            work.append(f'        LD      H, HIGH Map + {page}')
            ticks += 7
        for i, cell in enumerate(edges):
            work.append(f'        EDGE    {globe.edges[line, cell]}, {bit}')
            ticks += 48
            if i == 0 and len(edges) == 2:
                work.append('        LD      B, A')
                ticks += 4
        write, writing = [], 0
        for i, cell in enumerate(reversed(edges)):
            if i:
                write.append('        LD      A, B')
                writing += 4
            write.append(f'        LD      ({attr_address(row, cell)}), A')
            writing += 13
            held[row, cell] = 'edge'
        if full:
            write.append('        LD      A, GLOBE_ATTR')
            writing += 7
        for cell in full:
            write.append(f'        LD      ({attr_address(row, cell)}), A')
            writing += 13
            held[row, cell] = GLOBE_ATTR
        begin = before + WRITE_AT - ticks
        race.append(f'; for TV line {TOP + line}')
        if start is None:
            start = begin
        else:
            race += pause(begin - now)
        race += work + write
        now = begin + ticks + writing
    if pairs:
        raise ValueError('too many coasts for the race')
    # a cell with its first strip in the sky, or in full, must be ready
    reset = []
    for value, name in ((GLOBE_ATTR, 'GLOBE_ATTR'), (SEA_ATTR, 'SEA_ATTR')):
        wanted = [place for place in first
                  if first[place] == value
                  and held[place] not in (value, 'edge' if value == SEA_ATTR
                                          else None)
                  and strip_state(globe, place[0] * 8 - TOP, place[1])
                  != 'edge']
        reset += [f'        LD      A, {name}'] + [
            f'        LD      ({attr_address(*place)}), A'
            for place in wanted]
    return {'race': race, 'reset': reset, 'attrs': list(first.values()),
            'begin': start, 'end': now, 'idle': idle}


def attr_address(row, cell):
    """Return the address of a cell's colours, as text."""
    return f'0x{0x5800 + row * 32 + cell:04X}'


def make_map(globe):
    """Return map.asm: page n holds globe lines 8n to 8n + 7."""
    lines = ['; Byte: map column. Bit 0: the top line of the eight.']
    for page in range(LINES // 8):
        land = globe.land[page * 8:page * 8 + 8]
        lines += rows('DEFB', [
            sum(1 << i for i in range(8) if land[i, column])
            for column in range(STEPS)])
    return lines


def make_start(globe, split, attrs):
    """Return start.asm: the first picture, its colours and the stars.

    The upper lines are one step ahead, as they are after every frame.
    """
    pictures = globe.picture(1), globe.picture(0)
    pixels = []
    cells = range(LEFT_CELL, LEFT_CELL + WIDE_CELLS)
    for y in range(TOP, TOP + LINES):
        picture = pictures[y - TOP >= split]
        for cell in cells:
            strip = picture[y, cell * 8:cell * 8 + 8]
            full = globe.full_strips[y, cell]
            pixels.append(sum(0x80 >> i for i in range(8) if (
                strip[i] == GREEN if full else strip[i] != 0)))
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
    """Write the files."""
    folder = Path(sys.argv[1])
    globe = Globe()
    split = find_split(globe)
    border = find_border(globe, split)
    early = find_early(globe, border)
    race = make_race(globe, early)
    start, stars = make_start(globe, border, race['attrs'])
    config = {
        'GLOBE_LEFT': LEFT_CELL, 'GLOBE_TOP': TOP, 'GLOBE_LINES': LINES,
        'GLOBE_CELLS': WIDE_CELLS, 'MOVE_PAGES': len(SHAPES),
        'MAP_PAGES': LINES // 8, 'STARS': stars, 'SKY_ATTR': SKY_ATTR,
        'SEA_ATTR': SEA_ATTR, 'LAND_ATTR': LAND_ATTR,
        'GLOBE_ATTR': GLOBE_ATTR}
    files = {
        'config': [f'{name:15} EQU {value}'
                   for name, value in config.items()],
        'moves': make_moves(globe),
        'lower': make_coasts(globe, range(split, LINES), 'EVEN_COAST'),
        'border': make_border(globe, border, split, race['begin']),
        'race': race['race'], 'reset': race['reset'], 'map': make_map(globe),
        'upper': make_coasts(
            globe, [n for n in range(border) if n not in early], 'COAST  '),
        'start': start}
    for name, lines in files.items():
        text = '\n'.join(['; Made by make_globe_tables.py. Do not edit.']
                         + lines) + '\n'
        (folder / f'{name}.asm').write_text(text, newline='\n')
    print(f'tables: {STEPS * len(SHAPES)} bytes of moves, '
          f'{sum(len(globe.coasts[n]) for n in globe.shown_lines())} coasts '
          f'on {len(globe.shown_lines())} lines, lines from {TOP + border} '
          f'down before the beam, lines '
          f'{TOP + early[0]} to {TOP + early[-1]} during the race')


if __name__ == '__main__':
    main()

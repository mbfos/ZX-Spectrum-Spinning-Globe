"""Turn recorded frames into GIF files (needs Pillow).

images.py film output.gif film.raw
    One film, as a full TV picture at twice the size.
images.py compare output.gif sheet.png label film ...
    Any number of films side by side, all in step, and a sheet of still
    pictures. A film that ends in .gif is read as the mock-up was made.
    A shorter film repeats until the longest one ends.
images.py closeup output.gif sheet.png label film ...
    The globe alone, three times its size, two films to a row.
images.py unpack mock_up.gif film.raw
    The mock-up as a film, so that other programs can read it.

A film holds 192 x 256 bytes per frame, each a Spectrum colour: 0-7, or
8-15 for the bright ones. Frames last 20 ms, the same as on a Spectrum.
"""
import sys

from PIL import Image, ImageDraw, ImageFont, ImageSequence

WIDTH, HEIGHT = 256, 192
SIZE = WIDTH * HEIGHT
CAPTION = 22                            # pixels above each picture
GREY = 16
PALETTE = [(255 if n & 8 else 205) * (n >> bit & 1)
           for n in range(16) for bit in (1, 2, 0)]
PALETTE += [190] * 3


def load(path):
    """Return the frames of a film as palette images."""
    with open(path, 'rb') as file:
        data = file.read()
    frames = []
    for at in range(0, len(data), SIZE):
        image = Image.frombytes('P', (WIDTH, HEIGHT), data[at:at + SIZE])
        image.putpalette(PALETTE)
        frames.append(image)
    return frames


def load_mock_up(path):
    """Return the mock-up GIF (320 x 240 TV, doubled) the same way."""
    source = Image.new('P', (1, 1))
    source.putpalette(PALETTE)
    frames = []
    for frame in ImageSequence.Iterator(Image.open(path)):
        small = frame.convert('RGB').resize((320, 240), Image.NEAREST)
        small = small.crop((32, 24, 32 + WIDTH, 24 + HEIGHT))
        frames.append(small.quantize(palette=source, dither=0))
    return frames


def save(path, frames):
    """Save a looping GIF at 50 frames per second."""
    frames[0].save(path, save_all=True, append_images=frames[1:],
                   duration=20, loop=0, optimize=False)


def film(output, source):
    """Make a GIF of one film with a black border."""
    frames = []
    for frame in load(source):
        canvas = Image.new('P', (640, 480))
        canvas.putpalette(PALETTE)
        canvas.paste(frame.resize((512, 384), Image.NEAREST), (64, 48))
        frames.append(canvas)
    save(output, frames)


def compare(output, sheet_path, pairs):
    """Make a side-by-side GIF and a sheet of six still pictures."""
    films = []
    for label, path in zip(pairs[::2], pairs[1::2]):
        reader = load_mock_up if path.endswith('.gif') else load
        films.append((label, reader(path)))
    count = max(len(frames) for _, frames in films)
    if any(count % len(frames) for _, frames in films):
        sys.exit('FAIL: the films do not fit together')
    wide, high = 2 * WIDTH, 2 * HEIGHT
    font = ImageFont.load_default(14)
    base = Image.new('P', (wide * len(films), high + CAPTION))
    base.putpalette(PALETTE)
    for i, (label, _) in enumerate(films):
        ImageDraw.Draw(base).text((i * wide + 8, 2), label, GREY, font)
    canvases = []
    for number in range(count):
        canvas = base.copy()
        for i, (_, frames) in enumerate(films):
            part = frames[number % len(frames)]
            canvas.paste(part.resize((wide, high), Image.NEAREST),
                         (i * wide, CAPTION))
        canvases.append(canvas)
    save(output, canvases)
    sheet = Image.new('RGB', (2 * base.width, 3 * base.height))
    for i in range(6):
        sheet.paste(canvases[i * count // 6 + 10].convert('RGB'),
                    (i % 2 * base.width, i // 2 * base.height))
    sheet.save(sheet_path)


def closeup(output, sheet_path, pairs):
    """Make a GIF of the globe in several films, and a sheet of stills."""
    box, size = (60, 28, 196, 164), 3 * 136
    films = [load(path) for path in pairs[1::2]]
    font = ImageFont.load_default(18)
    high = size + CAPTION
    canvases = []
    for number in range(len(films[0])):
        canvas = Image.new('P', (2 * size, (len(films) + 1) // 2 * high))
        canvas.putpalette(PALETTE)
        for i, frames in enumerate(films):
            at = i % 2 * size, i // 2 * high
            part = frames[number].crop(box).resize((size, size),
                                                   Image.NEAREST)
            canvas.paste(part, (at[0], at[1] + CAPTION))
            ImageDraw.Draw(canvas).text((at[0] + 6, at[1]), pairs[2 * i],
                                        GREY, font)
        canvases.append(canvas)
    save(output, canvases)
    sheet = Image.new('RGB', (2 * canvases[0].width, canvases[0].height))
    for i, number in enumerate((110, 190)):
        sheet.paste(canvases[number].convert('RGB'),
                    (i * canvases[0].width, 0))
    sheet.save(sheet_path)


def unpack(source, output):
    """Write the mock-up GIF as a film."""
    with open(output, 'wb') as file:
        for frame in load_mock_up(source):
            # black has two numbers, 0 and 8, and Pillow may use either
            file.write(frame.tobytes().replace(b'\x08', b'\x00'))


if __name__ == '__main__':
    if sys.argv[1] == 'film':
        film(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == 'unpack':
        unpack(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == 'closeup':
        closeup(*sys.argv[2:4], sys.argv[4:])
    else:
        compare(*sys.argv[2:4], sys.argv[4:])

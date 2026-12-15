'''Small black and white PNG plotter, standard library only.

Used by the toy illustration on synthetic data only when matplotlib cannot be
imported. It draws the same panels with a 5 by 7 pixel font.
'''

import struct
import zlib

WIDTH, HEIGHT = 900, 504
TOP, BOTTOM = 92, 420                       # plot area, in pixels
SIDES = [(85, 425), (535, 875)]             # left and right edge per panel
DASHES = {'-': (1, 0), '--': (8, 5), ':': (2, 4)}   # pixels on, pixels off

# Seven rows per character, two hex digits per row, five bits per row.
FONT = {
    'A': '0E11111F111111', 'B': '1E11111E11111E', 'C': '0E11101010110E',
    'D': '1E11111111111E', 'E': '1F10101E10101F', 'F': '1F10101E101010',
    'G': '0E11101711110F', 'H': '1111111F111111', 'I': '0E04040404040E',
    'J': '0702020202120C', 'K': '11121418141211', 'L': '1010101010101F',
    'M': '111B1515111111', 'N': '11111915131111', 'O': '0E11111111110E',
    'P': '1E11111E101010', 'Q': '0E11111115120D', 'R': '1E11111E141211',
    'S': '0F10100E01011E', 'T': '1F040404040404', 'U': '1111111111110E',
    'V': '11111111110A04', 'W': '1111111515150A', 'X': '11110A040A1111',
    'Y': '11110A04040404', 'Z': '1F01020408101F',
    '0': '0E11131519110E', '1': '040C040404040E', '2': '0E11010204081F',
    '3': '1F02040201110E', '4': '02060A121F0202', '5': '1F101E0101110E',
    '6': '0608101E11110E', '7': '1F010204080808', '8': '0E11110E11110E',
    '9': '0E11110F01020C', '.': '00000000000C0C', ',': '000000000C0408',
    '(': '02040808080402', ')': '08040202020408', '-': '0000001F000000',
    ':': '000C0C000C0C00', ' ': '00000000000000',
}


class Canvas:
    '''Greyscale pixel grid, white at the start.'''

    def __init__(self):
        self.rows = [bytearray([255] * WIDTH) for _ in range(HEIGHT)]

    def box(self, x, y, w, h, shade=0):
        '''Fill a rectangle, clipped to the canvas.'''
        for row in range(max(0, y), min(HEIGHT, y + h)):
            for col in range(max(0, x), min(WIDTH, x + w)):
                self.rows[row][col] = shade

    def line(self, x0, y0, x1, y1, dash='-', thick=2):
        on, off = DASHES[dash]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            if i % (on + off) < on:
                self.box(round(x0 + (x1 - x0) * i / steps),
                         round(y0 + (y1 - y0) * i / steps), thick, thick)

    def text(self, x, y, message, upright=False, scale=2):
        '''Write text from (x, y). With upright=True it runs up the page.'''
        for index, char in enumerate(message.upper()):
            glyph = FONT.get(char, FONT[' '])
            for r in range(7):
                bits = int(glyph[2 * r:2 * r + 2], 16)
                for c in range(5):
                    if bits & (16 >> c):
                        along = (6 * index + c) * scale
                        across = r * scale
                        if upright:
                            self.box(x + across, y - along, scale, scale)
                        else:
                            self.box(x + along, y + across, scale, scale)

    def marker(self, x, y, kind):
        if kind == 's':
            self.box(x - 4, y - 4, 9, 9)
        elif kind == 'o':
            for dy in range(-6, 7):
                for dx in range(-6, 7):
                    distance = dx * dx + dy * dy
                    if distance <= 36:
                        shade = 0 if distance >= 16 else 255
                        self.box(x + dx, y + dy, 1, 1, shade)
        else:
            self.line(x - 6, y + 5, x + 6, y + 5)
            self.line(x - 6, y + 5, x, y - 6)
            self.line(x + 6, y + 5, x, y - 6)

    def save(self, path):
        '''Write the canvas as an 8 bit greyscale PNG.'''
        def chunk(tag, data):
            check = zlib.crc32(tag + data) & 0xFFFFFFFF
            return (struct.pack('>I', len(data)) + tag + data
                    + struct.pack('>I', check))

        header = struct.pack('>IIBBBBB', WIDTH, HEIGHT, 8, 0, 0, 0, 0)
        pixels = b''.join(bytes(1) + bytes(row) for row in self.rows)
        with open(path, 'wb') as handle:
            handle.write(bytes([137, 80, 78, 71, 13, 10, 26, 10]))
            handle.write(chunk(b'IHDR', header))
            handle.write(chunk(b'IDAT', zlib.compress(pixels, 9)))
            handle.write(chunk(b'IEND', b''))


def centred(canvas, middle, y, message):
    '''Write text centred on a horizontal position.'''
    canvas.text(middle - 6 * len(message), y, message)


def draw_panel(canvas, left, right, panel):
    x_low, x_high = panel['xlim']
    y_low, y_high = panel['ylim']

    def to_x(value):
        return round(left + (value - x_low) / (x_high - x_low)
                     * (right - left))

    def to_y(value):
        return round(BOTTOM - (value - y_low) / (y_high - y_low)
                     * (BOTTOM - TOP))

    canvas.line(left, BOTTOM, right, BOTTOM)
    canvas.line(left, TOP, left, BOTTOM)
    for value in panel['xticks']:
        canvas.line(to_x(value), BOTTOM, to_x(value), BOTTOM + 6)
        centred(canvas, to_x(value), BOTTOM + 12, '%g' % value)
    for value in panel['yticks']:
        label = '%g' % value
        canvas.line(left - 6, to_y(value), left, to_y(value))
        canvas.text(left - 8 - 12 * len(label), to_y(value) - 7, label)

    middle = (left + right) // 2
    centred(canvas, middle, TOP - 32, panel['title'])
    centred(canvas, middle, BOTTOM + 42, panel['xlabel'])
    canvas.text(left - 80, (TOP + BOTTOM) // 2 + 6 * len(panel['ylabel']),
                panel['ylabel'], upright=True)

    legend_y = TOP + 6
    for item in panel['series']:
        line = [(to_x(x), to_y(y)) for x, y in zip(item['x'], item['line_y'])]
        for start, end in zip(line, line[1:]):
            canvas.line(start[0], start[1], end[0], end[1], item['dash'])
        for x, y in zip(item['x'], item['y']):
            canvas.marker(to_x(x), to_y(y), item['marker'])
        if item['label']:
            canvas.marker(left + 18, legend_y + 7, item['marker'])
            canvas.text(left + 32, legend_y, item['label'])
            legend_y += 22
    for x, y, message in panel['notes']:
        canvas.text(to_x(x) + 8, to_y(y) - 20, message)


def draw(path, title, panels):
    '''Draw a title and two panels side by side, then save a PNG.'''
    canvas = Canvas()
    centred(canvas, WIDTH // 2, 18, title)
    for (left, right), panel in zip(SIDES, panels):
        draw_panel(canvas, left, right, panel)
    canvas.save(path)

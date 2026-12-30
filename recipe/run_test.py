"""Decode an EAN-13 and a QR code (the latter goes through iconv)."""

import ctypes
import os
import sys

if sys.platform == "win32":
    path = os.path.join(os.environ["LIBRARY_BIN"], "zbar-0.dll")
else:
    ext = "dylib" if sys.platform == "darwin" else "so"
    path = os.path.join(os.environ["PREFIX"], "lib", f"libzbar.{ext}")
zbar = ctypes.CDLL(path)


def func(name, restype, *argtypes):
    f = getattr(zbar, name)
    f.restype, f.argtypes = restype, argtypes
    return f


ptr, uint = ctypes.c_void_p, ctypes.c_uint
scanner_create = func("zbar_image_scanner_create", ptr)
scanner_destroy = func("zbar_image_scanner_destroy", None, ptr)
scan_image = func("zbar_scan_image", ctypes.c_int, ptr, ptr)
image_create = func("zbar_image_create", ptr)
image_destroy = func("zbar_image_destroy", None, ptr)
set_format = func("zbar_image_set_format", None, ptr, ctypes.c_ulong)
set_size = func("zbar_image_set_size", None, ptr, uint, uint)
set_data = func("zbar_image_set_data", None, ptr, ptr, ctypes.c_ulong, ptr)
first_symbol = func("zbar_image_first_symbol", ptr, ptr)
get_type = func("zbar_symbol_get_type", ctypes.c_int, ptr)
get_name = func("zbar_get_symbol_name", ctypes.c_char_p, ctypes.c_int)
get_data = func("zbar_symbol_get_data", ctypes.c_char_p, ptr)


def decode(rows, scale=4, margin=10):
    """Scan rows of "#" (black) and "." (white) modules."""
    width = len(rows[0]) + 2 * margin
    blank = ["." * width] * margin
    rows = blank + ["." * margin + r + "." * margin for r in rows] + blank
    pixels = b"".join(
        b"".join((b"\0" if c == "#" else b"\xff") * scale for c in row) * scale
        for row in rows
    )
    scanner, image = scanner_create(), image_create()
    set_format(image, int.from_bytes(b"Y800", "little"))
    set_size(image, width * scale, len(rows) * scale)
    set_data(image, pixels, len(pixels), None)
    count = scan_image(scanner, image)
    assert count == 1, f"expected 1 symbol, got {count}"
    symbol = first_symbol(image)
    result = get_name(get_type(symbol)).decode(), get_data(symbol).decode("utf-8")
    image_destroy(image)
    scanner_destroy(scanner)
    return result


def ean13(digits):
    left = "0001101 0011001 0010011 0111101 0100011 0110001 0101111 0111011 0110111 0001011".split()
    parity = "LLLLLL LLGLGG LLGGLG LLGGGL LGLLGG LGGLLG LGGGLL LGLGLG LGLGGL LGGLGL".split()
    flip = str.maketrans("01", "10")
    bits = "101"
    for digit, p in zip(digits[1:7], parity[int(digits[0])]):
        code = left[int(digit)]
        bits += code if p == "L" else code.translate(flip)[::-1]
    bits += "01010"
    for digit in digits[7:]:
        bits += left[int(digit)].translate(flip)
    return (bits + "101").replace("1", "#").replace("0", ".")


QR_TEXT = "conda-forge zbar \u00e9"
QR_ROWS = """
#######...#...#...#######
#.....#..###...#..#.....#
#.###.#..##.##.##.#.###.#
#.###.#.#.##......#.###.#
#.###.#...##.##.#.#.###.#
#.....#.#.#.#.....#.....#
#######.#.#.#.#.#.#######
........####...#.........
.##...#......###..##.#...
.#.#...#...#.#.##.##.##.#
...#..#.##..#..#..##.#..#
##.#.#..##...#...##..#.##
.#######..##.#.##.#..#...
..####.##...##.##.##.#..#
##.#####.#..#.###.#..##.#
.......#..#..#.#.#.###.##
###...#..#...#.#######.##
........#..##.#.#...#...#
#######....#..#.#.#.#.#.#
#.....#..#.######...#...#
#.###.#..#.###.#######.##
#.###.#...##.##.#...####.
#.###.#.####.#.#.#..#.###
#.....#.#...#..##...##...
#######....#.#..###.##..#
""".split()

result = decode([ean13("4006381333931")] * 40)
assert result == ("EAN-13", "4006381333931"), result
result = decode(QR_ROWS)
assert result == ("QR-Code", QR_TEXT), result
print("decoded EAN-13 and QR code with", path)

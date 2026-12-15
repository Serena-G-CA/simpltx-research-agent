"""Bounded PNG structure and raster-stream validation."""
import struct
import zlib

SIGNATURE = b"\x89PNG\r\n\x1a\n"
_CRITICAL = {b"IHDR", b"PLTE", b"IDAT", b"IEND"}
_DEPTHS = {0:(1,2,4,8,16), 2:(8,16), 3:(1,2,4,8), 4:(8,16), 6:(8,16)}
_CHANNELS = {0:1, 2:3, 3:1, 4:2, 6:4}


def png_dimensions(data, *, max_bytes=8_000_000, max_pixels=16_000_000,
                   max_decoded_bytes=64_000_000, max_dimension=None):
    """Return (width, height) for a safe, non-interlaced PNG; otherwise None."""
    limits = (max_bytes, max_pixels, max_decoded_bytes)
    if any(type(value) is not int or value <= 0 for value in limits):
        raise ValueError("PNG limits must be positive integers")
    if max_dimension is not None and (type(max_dimension) is not int or max_dimension <= 0):
        raise ValueError("max_dimension must be a positive integer")
    if (not isinstance(data, bytes) or len(data) < 33 or len(data) > max_bytes
            or not data.startswith(SIGNATURE)):
        return None

    offset = len(SIGNATURE)
    width = height = row_bytes = expected = color = depth = 0
    header = palette = image_data = data_closed = False
    compressed = bytearray()

    while offset + 12 <= len(data):
        size = struct.unpack_from(">I", data, offset)[0]
        end = offset + 12 + size
        if size > max_bytes or end > len(data):
            return None
        kind = data[offset+4:offset+8]
        payload = data[offset+8:offset+8+size]
        crc = struct.unpack_from(">I", data, offset+8+size)[0]
        if (len(kind) != 4 or not kind.isalpha() or not 65 <= kind[2] <= 90
                or zlib.crc32(kind+payload) & 0xffffffff != crc):
            return None

        if not header:
            if kind != b"IHDR" or size != 13:
                return None
            width, height, depth, color = struct.unpack_from(">IIBB", payload)
            if (not width or not height or width*height > max_pixels
                    or (max_dimension is not None and max(width, height) > max_dimension)
                    or depth not in _DEPTHS.get(color, ())
                    or payload[10:13] != b"\x00\x00\x00"):
                return None
            row_bytes = (width*_CHANNELS[color]*depth + 7)//8
            expected = (row_bytes+1)*height
            if expected > max_decoded_bytes:
                return None
            header = True
        elif kind == b"IHDR":
            return None

        # Unknown critical chunks cannot be safely interpreted by this checker.
        if 65 <= kind[0] <= 90 and kind not in _CRITICAL:
            return None

        if kind == b"PLTE":
            if (palette or image_data or color in (0,4) or not 3 <= size <= 768
                    or size % 3 or (color == 3 and size//3 > 1 << depth)):
                return None
            palette = True

        if image_data and kind not in (b"IDAT", b"IEND"):
            data_closed = True
        if kind == b"IDAT":
            if data_closed or (color == 3 and not palette):
                return None
            image_data = True
            compressed.extend(payload)
            if len(compressed) > max_bytes:
                return None

        if kind == b"IEND":
            if size != 0 or not image_data or end != len(data):
                return None
            try:
                decoder = zlib.decompressobj()
                pixels = decoder.decompress(compressed, expected+1)
            except zlib.error:
                return None
            valid = (len(pixels) == expected and decoder.eof
                     and not decoder.unused_data and not decoder.unconsumed_tail
                     and all(pixels[i] <= 4 for i in range(0, expected, row_bytes+1)))
            return (width, height) if valid else None

        offset = end
    return None

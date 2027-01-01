import base64
import struct


def get_jpeg_size(data: bytes) -> tuple[int, int]:
    if len(data) < 4 or data[0:2] != b"\xFF\xD8":
        raise ValueError("Invalid JPEG header")

    i = 2
    n = len(data)
    while i < n - 1:
        if data[i] != 0xFF:
            i += 1
            continue
        while i < n and data[i] == 0xFF:
            i += 1
        if i >= n:
            break
        marker = data[i]
        i += 1

        # Standalone markers without length
        if marker in (0xD8, 0xD9) or (0xD0 <= marker <= 0xD7):
            continue
        # Start of Scan: stop scanning markers
        if marker == 0xDA:
            break

        if i + 2 > n:
            break
        length = struct.unpack(">H", data[i : i + 2])[0]
        if marker in (0xC0, 0xC1, 0xC2, 0xC3):
            if i + 7 > n:
                break
            h, w = struct.unpack(">HH", data[i + 3 : i + 7])
            return w, h
        i += length

    raise ValueError("Could not find JPEG dimensions (SOF marker)")


def wrap_image_as_svg(image_path: str, svg_path: str) -> None:
    with open(image_path, "rb") as f:
        raw = f.read()
    w, h = get_jpeg_size(raw)
    b64 = base64.b64encode(raw).decode("ascii")
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">\n'
        f'  <image href="data:image/jpeg;base64,{b64}" x="0" y="0" width="{w}" height="{h}"/>\n'
        f'</svg>\n'
    )
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(svg)


wrap_image_as_svg("images.jpg", "mart-banner-1.svg")
wrap_image_as_svg("radiant-mart.jpg", "mart-banner-2.svg")
print("Generated pure-image mart-banner-1.svg and mart-banner-2.svg")

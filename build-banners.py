import base64
import struct

def get_jpeg_size(data: bytes) -> tuple[int, int]:
    i = 2
    while i < len(data):
        while data[i] == 0xFF:
            i += 1
        marker = data[i]
        i += 1
        if marker in (0xC0, 0xC1, 0xC2, 0xC3):
            h, w = struct.unpack(">HH", data[i + 3 : i + 7])
            return w, h
        length = struct.unpack(">H", data[i : i + 2])[0]
        i += length
    raise ValueError("Invalid JPEG file")

def wrap_image_as_svg(image_path: str, svg_path: str) -> None:
    with open(image_path, "rb") as f:
        raw = f.read()
    w, h = get_jpeg_size(raw)
    b64 = base64.b64encode(raw).decode("ascii")
    svg = (
        f'<svg xmlns="http://w3.org" viewBox="0 0 {w} {h}" width="{w}" height="{h}">\n'
        f'  <image href="data:image/jpeg;base64,{b64}" x="0" y="0" width="{w}" height="{h}"/>\n'
        f'</svg>\n'
    )
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(svg)

wrap_image_as_svg("images.jpg", "mart-banner-1.svg")
wrap_image_as_svg("radiant-mart.jpg", "mart-banner-2.svg")
print("Generated pure-image mart-banner-1.svg and mart-banner-2.svg")

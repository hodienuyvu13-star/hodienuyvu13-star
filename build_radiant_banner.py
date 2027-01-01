import base64
import io
from PIL import Image, ImageDraw, ImageFilter

def to_b64(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")

def bitcrush(im: Image.Image, pixel_size: int = 3, colors: int = 48) -> Image.Image:
    w, h = im.size
    small = (max(1, w // pixel_size), max(1, h // pixel_size))
    if im.mode == "RGBA":
        r, g, b, a = im.split()
        rgb = Image.merge("RGB", (r, g, b)).resize(small, Image.Resampling.BILINEAR)
        rgb = rgb.quantize(colors=colors, method=Image.Quantize.MEDIANCUT).convert("RGB")
        rgb = rgb.resize((w, h), Image.Resampling.NEAREST)
        a = a.resize(small, Image.Resampling.BILINEAR).resize((w, h), Image.Resampling.NEAREST)
        r2, g2, b2 = rgb.split()
        return Image.merge("RGBA", (r2, g2, b2, a))
    rgb = im.convert("RGB").resize(small, Image.Resampling.BILINEAR)
    rgb = rgb.quantize(colors=colors, method=Image.Quantize.MEDIANCUT).convert("RGB")
    return rgb.resize((w, h), Image.Resampling.NEAREST)

def cut_mart(img: Image.Image, box: tuple, blur: int = 12):
    W, H = img.size
    x1, y1, x2, y2 = int(box[0] * W), int(box[1] * H), int(box[2] * W), int(box[3] * H)
    crop = img.crop((x1, y1, x2, y2)).convert("RGBA")
    mask = Image.new("L", crop.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((blur, blur, crop.width - blur, crop.height - blur), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(blur))
    crop.putalpha(mask)
    return bitcrush(crop, pixel_size=3, colors=48), x1, y1, x2 - x1, y2 - y1

src = Image.open("radiant-mart.jpg").convert("RGB")
W, H = src.size

# 1. 8-bit bitcrushed full background
bg_8bit = bitcrush(src, pixel_size=3, colors=48)

# 2. Cut & tween the 3 Marts directly from the original artwork (keeping fedoras & antlers)
sun_mart, sx, sy, sw, sh = cut_mart(src, (0.20, 0.02, 0.82, 0.46), blur=14)
blue_mart, bx, by, bw, bh = cut_mart(src, (0.23, 0.52, 0.50, 0.78), blur=10)
pink_mart, px, py, pw, ph = cut_mart(src, (0.47, 0.68, 0.78, 0.97), blur=12)

svg = f'''<svg xmlns="http://w3.org" viewBox="0 0 {W} {H}" width="{W}" height="{H}" shape-rendering="crispEdges">
  <defs>
    <pattern id="crt" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="2" fill="#000000" fill-opacity="0.22"/>
      <rect width="1" height="4" fill="#4ade80" fill-opacity="0.04"/>
    </pattern>
  </defs>

  <!-- 8-Bit Bitcrushed Original Backdrop -->
  <image href="data:image/png;base64,{to_b64(bg_8bit)}" x="0" y="0" width="{W}" height="{H}"/>

  <!-- Tweened Radiant Sun Mart (From Original Art) -->
  <g>
    <animateTransform attributeName="transform" type="translate" values="0,0; 0,-6; 0,0" dur="4.2s" repeatCount="indefinite"/>
    <image href="data:image/png;base64,{to_b64(sun_mart)}" x="{sx}" y="{sy}" width="{sw}" height="{sh}"/>
  </g>

  <!-- Tweened Blue Mart with Fedora (From Original Art) -->
  <g>
    <animateTransform attributeName="transform" type="translate" values="0,0; 0,-4; 0,0" dur="3.4s" repeatCount="indefinite"/>
    <image href="data:image/png;base64,{to_b64(blue_mart)}" x="{bx}" y="{by}" width="{bw}" height="{bh}"/>
  </g>

  <!-- Tweened Magenta Mart with Fedora (From Original Art) -->
  <g>
    <animateTransform attributeName="transform" type="translate" values="0,0; 0,-5; 0,0" dur="3.9s" repeatCount="indefinite"/>
    <image href="data:image/png;base64,{to_b64(pink_mart)}" x="{px}" y="{py}" width="{pw}" height="{ph}"/>
  </g>

  <!-- 8-Bit Mini Mart Sprite with Black Fedora, White Band & Antlers -->
  <g>
    <animateTransform attributeName="transform" type="translate" values="60,260; 150,245; 90,275; 60,260" dur="6s" repeatCount="indefinite"/>
    <rect x="-2" y="-8" width="2" height="6" fill="#1e293b"/>
    <rect x="18" y="-8" width="2" height="6" fill="#1e293b"/>
    <rect x="2" y="-8" width="14" height="5" fill="#0f172a"/>
    <rect x="2" y="-4" width="14" height="2" fill="#f8fafc"/>
    <rect x="0" y="-2" width="18" height="2" fill="#090d1f"/>
    <rect x="1" y="0" width="16" height="14" fill="#38bdf8"/>
    <rect x="4" y="5" width="2" height="2" fill="#090d1f"/>
    <rect x="12" y="5" width="2" height="2" fill="#090d1f"/>
    <rect x="7" y="8" width="4" height="3" fill="#f472b6"/>
  </g>

  <!-- 8-Bit Arcade HUD & Scanlines -->
  <rect x="10" y="10" width="248" height="18" fill="#090d1f" fill-opacity="0.82" stroke="#fde047" stroke-width="2"/>
  <text x="16" y="22" font-family="monospace" font-size="10" font-weight="bold" fill="#fef08a">BLESSING: RADIANT MART</text>
  <rect x="{W - 154}" y="10" width="144" height="18" fill="#090d1f" fill-opacity="0.82" stroke="#4ade80" stroke-width="2"/>
  <text x="{W - 148}" y="22" font-family="monospace" font-size="10" font-weight="bold" fill="#4ade80">@hodienuyvu13-star</text>

  <rect width="{W}" height="{H}" fill="url(#crt)"/>
  <rect x="2" y="2" width="{W - 4}" height="{H - 4}" fill="none" stroke="#fde047" stroke-width="4"/>
</svg>'''

with open("mart-banner-2.svg", "w", encoding="utf-8") as f:
    f.write(svg)
print("Generated 8-bit tweened mart-banner-2.svg")

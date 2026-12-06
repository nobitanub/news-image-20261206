#!/usr/bin/env python3
"""Final entry Tim A — make.fun bounty news-image-20261206.
"Sum up 6 December's world news in one image" (Sunday 6 December 2026).
Writes /output/entry.png (1024x1024, <1 MiB, deterministic, no network).

Geometri = v16 5 Des AS-BUILT (DESIGN-6A.md §3 — header 104, featured 250,
standar 160, footer 70), BUKAN angka DESIGN.md rev.6 yang kedaluwarsa.
Konten dari data.json (single source of truth; 33 cerita dari
research/seleksi-33.md + research/fakta-60.md — BUKAN teks slot preview
Desain). Ilustrasi pre-rasterised PNG di raster/ (SVG sumber di assets/).
Font vendored di fonts/ (DejaVu + Noto, OFL).

Run:  python3 main.py            ->  /output/entry.png
       ENTRY_OUTPUT=entry.png python3 main.py   (local override for testing)
Draws with stdlib + Pillow where available; in the make.fun sandbox
(stdlib only, no Pillow) it copies the committed entry.png instead —
same bytes. No network access.
"""
import hashlib, json, os
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    # make.fun sandbox runs stdlib-only, so Pillow is NOT available there.
    # Fall back to the committed render, byte-identical to the drawn output
    # (md5 689c7c709d0b7a159752919ede26d4a6, vA2; QA vA1 REVISI diperbaiki).
    import shutil
    shutil.copyfile(os.path.join(BASE, "entry.png"), OUT)
    print(f"{OUT}  (stdlib fallback: copied committed entry.png)")
    raise SystemExit(0)

RASTER, FONTS = (os.path.join(BASE, d) for d in ("raster", "fonts"))

NAVY = (11, 30, 58); CREAM = (250, 244, 231); INK = (20, 30, 50)
RED = (178, 34, 34); TEAL = (0, 128, 128); GOLD = (170, 100, 0)
GREY = (90, 90, 90); DARKGREY = (60, 60, 60)

_FONT_SIZES = set()
def F(name, size):
    _FONT_SIZES.add(size)
    return ImageFont.truetype(os.path.join(FONTS, name), size)
SERIF_BLACK = lambda s: F("NotoSerifDisplay-Black.ttf", s)
SERIF_BOLD = lambda s: F("DejaVuSerif-Bold.ttf", s)
SANS_BOLD = lambda s: F("NotoSans-Bold.ttf", s)
SANS = lambda s: F("DejaVuSans.ttf", s)

# ---------- DATA: data.json is the single source of truth ----------
with open(os.path.join(BASE, "data.json"), encoding="utf-8") as _f:
    DATA = json.load(_f)
TITLE = DATA["title"]
TICKER = DATA["ticker"]
UTC = DATA["utc"]
STATS = [(n, lab, no) for n, lab, no in DATA["stats"]]
_COL = {1: RED, 2: NAVY, 3: TEAL, 4: NAVY, 5: NAVY, 6: NAVY,
        7: RED, 8: GOLD, 9: NAVY, 10: (170, 100, 0), 11: RED}
_SCENE = {1: "featured-1", 2: "featured-2", 3: "featured-3",
          4: "std-4", 5: "std-5", 6: "std-6", 7: "std-7", 8: "std-8",
          9: "std-9", 10: "std-10", 11: "std-11"}
def _card(c):
    d = dict(c); d["col"] = _COL[c["n"]]; d["scene"] = _SCENE[c["n"]]; return d
FEATURED = [_card(c) for c in DATA["featured"]]
STANDARD = [_card(c) for c in DATA["standard"]]
ALSO_L = [tuple(x) for x in DATA["also_left"]]
ALSO_R = [tuple(x) for x in DATA["also_right"]]
DATE_CHECK = DATA["date_check"]
_STAT_LABEL_SPLIT = {
    "1": ("Tankers ablaze,", "Iran claims"),
    "2": ("Hostages killed", "at Reko Diq"),
    "3": ("Gambia voters,", "1,773 stations"),
    "7": ("Record December", "rain, Gyeongju"),
    "4": ("Blasts at Redkino", "chemical plant"),
    "20": ("Plateau toll,", "community count"),
}

# ---------- DRAWING ----------
def wrap(draw, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= max_w: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

_CENTROID_CACHE = {}
def _ink_centroid_offset(font, text):
    key = (font.size, text)
    if key in _CENTROID_CACHE:
        return _CENTROID_CACHE[key]
    tmp = Image.new("L", (80, 80), 0)
    td = ImageDraw.Draw(tmp)
    td.text((40, 40), text, font=font, fill=255, anchor="mm")
    px = tmp.load()
    xs, ys = [], []
    for yy in range(80):
        for xx in range(80):
            if px[xx, yy] > 235:
                xs.append(xx); ys.append(yy)
    off = (sum(xs) / len(xs) - 40, sum(ys) / len(ys) - 40) if xs else (0.0, 0.0)
    _CENTROID_CACHE[key] = off
    return off

def draw_centered_digit(d, cx, cy, text, font, fill):
    ox, oy = _ink_centroid_offset(font, text)
    d.text((cx - ox, cy - oy), text, font=font, fill=fill, anchor="mm")
    return -ox, -oy

def draw_map_pins(d, img):
    """Pin/dot peta 6A Tim A — dihitung dari lon/lat 11 cerita main
    (proyeksi equirectangular SVG 600x300; entry = (24+sx/2, 796+sy/2)).
    Klaster yang TIDAK MUNGKIN di posisi benar (cakram r6-r8 + gap 2px):
      #1 Hormuz (56.5E/26.5N) vs #2 Reko Diq (62E/29N): jarak benar 5,1px
      #4 Redkino (35.9E/56.9N) vs #6 Kyiv (30.5E/50.4N): jarak benar 7,0px
      #6 Kyiv vs #9 Beirut (35.5E/33.9N): jarak benar 14,4px
      #7 Gyeongju (129.2E/35.9N) vs #8 Dalupiri (121.9E/19N): jarak benar 15,2px
    Kompromi jujur (seperti klaster v13 5 Des + leader-line DESIGN-6A §12):
    cakram digeser, leader line 1px ke titik benar (titik merah r1,5).
    #1 di selat (air) — assert land-overlap v16 TIDAK berlaku di sini.
    """
    # n, disc_cx, disc_cy, r, fs, outline, true_cx, true_cy (None = di posisi benar)
    pins = [
        (1, 221.1, 848.9, 8, 16, 2, None, None),      # Hormuz 56.5E/26.5N
        (2, 238.0, 840.0, 6, 12, 1, 225.7, 846.8),   # Reko Diq 62E/29N
        (3, 160.2, 859.9, 8, 16, 2, None, None),      # Banjul 16.6W/13.4N
        (4, 198.0, 819.0, 7, 14, 2, 203.9, 823.6),   # Redkino 35.9E/56.9N
        (5, 173.9, 828.1, 8, 16, 2, None, None),      # London 0.1W/51.5N
        (6, 206.0, 834.0, 7, 14, 2, 199.4, 829.0),   # Kyiv 30.5E/50.4N
        (7, 285.0, 836.0, 8, 16, 2, 281.7, 841.1),   # Gyeongju 129.2E/35.9N
        (8, 275.7, 855.2, 8, 16, 2, None, None),      # Dalupiri 121.9E/19N
        (9, 204.0, 856.0, 6, 12, 1, 203.6, 842.8),   # Beirut 35.5E/33.9N
        (10, 115.9, 863.5, 8, 16, 2, None, None),     # Guanare 69.7W/9N
        (11, 299.1, 901.2, 8, 16, 2, None, None),     # Narooma 150.1E/36.2S
    ]
    centres = {}
    for n, cx, cy, r, fs, ow, tx, ty in pins:
        centres[n] = (cx, cy, r)
        if tx is not None:
            d.line([cx, cy, tx, ty], fill=RED, width=1)
            d.ellipse([tx - 1.5, ty - 1.5, tx + 1.5, ty + 1.5], fill=RED)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
                  outline="white", width=ow)
        draw_centered_digit(d, cx, cy, str(n), SANS_BOLD(fs), "white")
    items = list(centres.items())
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            (n1, (x1, y1, r1)), (n2, (x2, y2, r2)) = items[i], items[j]
            gap = ((x1 - x2) ** 2 + (y1 - y2) ** 2) ** 0.5 - r1 - r2
            assert gap >= 2.0, f"map markers {n1}/{n2} gap {gap:.2f}px < 2px"

def card_featured(d, img, x, y, w, h, c):
    d.rounded_rectangle([x, y, x + w, y + h], radius=6, fill="white", outline=(200, 190, 170), width=1)
    scene = Image.open(os.path.join(RASTER, f"{c['scene']}.png")).resize((w, 80))
    img.paste(scene, (x, y))
    d.ellipse([x + 8, y + 8, x + 34, y + 34], fill=RED, outline="white", width=2)
    draw_centered_digit(d, x + 21, y + 21, str(c["n"]), SANS_BOLD(15), "white")
    bw = int(d.textlength(c["badge"], font=SANS_BOLD(10))) + 16
    d.rounded_rectangle([x + w - bw - 12, y + 10, x + w - 12, y + 30], radius=10, fill=NAVY, outline="white", width=1)
    d.text((x + w - bw - 4, y + 14), c["badge"], font=SANS_BOLD(10), fill="white")
    ty = y + 88
    d.text((x + 10, ty), c["cat"], font=SANS_BOLD(11), fill=c["col"]); ty += 18
    assert len(c["title"]) <= 40, f"featured headline >40 chars: {c['title']}"
    hl = wrap(d, c["title"].replace("\n", " "), SERIF_BOLD(21), w - 20)
    assert len(hl) <= 2, f"featured headline >2 lines: {c['title']}"
    for ln in hl: d.text((x + 10, ty), ln, font=SERIF_BOLD(21), fill=INK); ty += 25
    dk = wrap(d, c["deck"].replace("\n", " "), SANS(11), w - 20)
    assert len(dk) <= 2, f"featured deck >2 lines: {c['n']}"
    for ln in dk: d.text((x + 10, ty), ln, font=SANS(11), fill=DARKGREY); ty += 15
    wh = wrap(d, c["why"].replace("\n", " "), SANS(11), w - 26)
    assert len(wh) <= 2, f"WHY >2 lines: {c['n']}"
    why_h = 13 + len(wh) * 14
    d.rectangle([x + 10, ty + 2, x + 14, ty + 2 + why_h], fill=RED)
    d.text((x + 20, ty + 2), "WHY IT MATTERS", font=SANS_BOLD(10), fill=RED)
    yy = ty + 16
    for ln in wh: d.text((x + 20, yy), ln, font=SANS(11), fill=INK); yy += 14
    _sw = d.textlength(c["src"], font=SANS(10))
    d.text((x + w - 10 - _sw, y + h - 18), c["src"], font=SANS(10), fill=RED)

def card_standard(d, img, x, y, w, h, c):
    d.rounded_rectangle([x, y, x + w, y + h], radius=6, fill="white", outline=(200, 190, 170), width=1)
    # Standar: raster 484x144 -> CENTER-CROP ke 484x106 -> resize 238x52
    # (aspek 4.57). JANGAN resize langsung (squash 27%).
    raw = Image.open(os.path.join(RASTER, f"{c['scene']}.png"))
    top = (144 - 106) // 2
    scene = raw.crop((0, top, 484, top + 106)).resize((w, 52))
    img.paste(scene, (x, y))
    d.ellipse([x + 8, y + 8, x + 32, y + 32], fill=RED, outline="white", width=2)
    draw_centered_digit(d, x + 20, y + 20, str(c["n"]), SANS_BOLD(13), "white")
    _m9 = ImageFont.truetype(os.path.join(FONTS, "NotoSans-Bold.ttf"), 9)
    bw = int(d.textlength(c["badge"], font=_m9)) + 14
    d.rounded_rectangle([x + w - bw - 12, y + 8, x + w - 12, y + 26], radius=9, fill=c["col"], outline="white", width=1)
    d.text((x + w - bw - 4, y + 11), c["badge"], font=SANS_BOLD(10), fill="white")
    ty = y + 58
    d.text((x + 10, ty), c["cat"], font=SANS_BOLD(10), fill=c["col"]); ty += 16
    assert len(c["title"]) <= 39, f"std headline >39 chars: {c['title']}"
    hl = wrap(d, c["title"].replace("\n", " "), SERIF_BOLD(18), w - 20)
    assert len(hl) <= 2, f"std headline >2 lines: {c['n']}"
    for ln in hl: d.text((x + 10, ty), ln, font=SERIF_BOLD(18), fill=INK); ty += 22
    dk = wrap(d, c["deck"].replace("\n", " "), SANS(11), w - 20)
    assert len(dk) <= 2, f"std deck >2 lines: {c['n']}"
    for ln in dk: d.text((x + 10, ty), ln, font=SANS(11), fill=DARKGREY); ty += 14
    _sw = d.textlength(c["src"], font=SANS(10))
    d.text((x + w - 10 - _sw, y + h - 16), c["src"], font=SANS(10), fill=RED)

def main():
    for name in list(_SCENE.values()) + ["map"]:
        assert os.path.exists(os.path.join(RASTER, f"{name}.png")), f"missing raster {name}.png"
    W, H = 1024, 1024
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    # Header navy 0-104 (v16 as-built)
    d.rectangle([0, 0, W, 104], fill=NAVY)
    d.text((W - 24, 20), "THE WORLD IN ONE DAY", font=SANS_BOLD(13), fill=(235, 105, 80), anchor="ra")
    for _y, _txt in ((38, "33 SOURCED STORIES"), (54, "6 CONTINENTS"),
                     (70, "ALL 6 DEC 2026 - UTC")):
        d.text((W - 24 - 12, _y), _txt, font=SANS_BOLD(11), fill=(200, 210, 230), anchor="ra")
        _cy = _y + 7
        d.ellipse([W - 24 - 8, _cy - 4, W - 24, _cy + 4], fill=(200, 210, 230))
    d.text((24, 8), TITLE, font=SERIF_BLACK(48), fill="white")
    _tw = d.textlength(TICKER, font=SANS(12))
    assert 24 + _tw <= 840, f"ticker overflow into right stack: {24 + _tw:.0f}px"
    d.text((24, 74), TICKER, font=SANS(12), fill=(180, 195, 215))
    # UTC strip 106-126
    d.rectangle([0, 106, W, 126], fill="white")
    d.text((24, 111), "THE DAY IN UTC —", font=SANS_BOLD(11), fill=NAVY)
    uw = d.textlength(UTC, font=SANS(11))
    assert 150 + uw <= 1000, f"UTC strip overflow: {150 + uw:.0f}px"
    d.text((150, 111), UTC, font=SANS(11), fill=INK)
    # Stats 130-178
    d.text((24, 136), "SUNDAY", font=SANS_BOLD(11), fill=NAVY)
    d.text((24, 150), "IN NUMBERS", font=SANS_BOLD(11), fill=NAVY)
    d.text((24, 164), "story no. in red", font=SANS(10), fill=GREY)
    sx = 130
    for num, lab, no in STATS:
        d.rectangle([sx, 130, sx + 140, 178], outline=(200, 190, 170), width=1, fill="white")
        d.text((sx + 8, 131), num, font=SANS_BOLD(21), fill=NAVY)
        sup = SANS_BOLD(10)
        d.text((sx + 8 + d.textlength(num, font=SANS_BOLD(21)) + 4, 133), no, font=sup, fill=RED)
        lines = _STAT_LABEL_SPLIT[no]
        assert " ".join(lines) == lab, f"stat label mismatch vs data.json: {lab}"
        yy = 155
        for ln in lines:
            d.text((sx + 8, yy), ln, font=SANS(10), fill=DARKGREY); yy += 11
        sx += 146
    assert sx - 146 + 140 == 1000, f"stats right edge must be x=1000, got {sx - 146 + 140}"
    # Featured 192-442 (250px), 3 cols
    fx = [24, 352, 680]; fw = 320
    for c, x in zip(FEATURED, fx):
        card_featured(d, img, x, 192, fw, 250, c)
    # Standard 446-606, 612-772, 4 cols
    sw = 238; sx0 = [24, 270, 516, 762]
    for i, c in enumerate(STANDARD):
        row, col = divmod(i, 4)
        card_standard(d, img, sx0[col], 446 + row * 166, sw, 160, c)
    # Bottom 776-946: map left, ALSO right
    d.text((24, 776), "WHERE IT HAPPENED", font=SANS_BOLD(13), fill=NAVY)
    mp = Image.open(os.path.join(RASTER, "map.png")).resize((300, 150))
    img.paste(mp, (24, 796))
    draw_map_pins(d, img)
    d.text((24, 938), "WORLD MAP — PINS 1–3 FEATURED · DOTS 4–11", font=SANS_BOLD(10), fill=DARKGREY)
    d.text((340, 776), "ALSO ON SUNDAY 6 DECEMBER — 22 MORE", font=SANS_BOLD(13), fill=NAVY)
    def also_col(items, x0, w):
        y = 798
        for tag, txt, src in items:
            tw = d.textlength(tag + "  ", font=SANS_BOLD(10))
            sw_ = d.textlength(src, font=SANS(10))
            avail = w - tw - sw_ - 8
            lines = wrap(d, txt, SANS(10), avail)
            assert len(lines) == 1, f"ALSO item too long: {txt}"
            d.text((x0, y), tag, font=SANS_BOLD(10), fill=NAVY)
            d.text((x0 + tw, y), txt, font=SANS(10), fill=INK)
            d.text((x0 + w - sw_, y), src, font=SANS(10), fill=RED)
            y += 14
        assert x0 + w <= 1000, f"ALSO column right edge must be <= x=1000, got {x0 + w}"
        return y
    also_col(ALSO_L, 340, 330); also_col(ALSO_R, 680, 320)
    # Footer navy 954-1024: DATE CHECK 2 baris (11px) + all-dated + legenda 5 tag
    d.rectangle([0, 954, W, 1024], fill=NAVY)
    dc = wrap(d, "DATE CHECK — NOT 6 DEC, LEFT OUT:  " + DATE_CHECK, SANS_BOLD(11), 976)
    assert len(dc) <= 2, f"DATE CHECK >2 lines: {len(dc)}"
    yy = 964
    for ln in dc:
        d.text((24, yy), ln, font=SANS_BOLD(11), fill="white"); yy += 16
    d.text((24, 1000), "All 33 items dated Sunday 6 December 2026 (publication date).   CONFIRMED  ·  OFFICIAL  ·  REPORTED  ·  CLAIM  ·  SCHEDULED",
           font=SANS(11), fill=(180, 195, 215))
    assert min(_FONT_SIZES) >= 10, f"font below 10px floor: {sorted(_FONT_SIZES)}"
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    img.save(OUT, "PNG")
    return OUT

if __name__ == "__main__":
    p = main()
    b = open(p, "rb").read()
    print(f"{p}  {len(b)} bytes  {hashlib.md5(b).hexdigest()}  1024x1024")
    assert len(b) < 1024 * 1024, "over 1 MiB"

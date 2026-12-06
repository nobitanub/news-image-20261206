#!/usr/bin/env python3
"""Final entry Tim A vA8 — make.fun bounty news-image-20261206.
"Sum up 6 December's world news in one image" (Sunday 6 December 2026).
Writes /output/entry.png (1024x1024, <1 MiB, deterministic, no network).

vA8 = revisi DESAIN dari vA7 (isi/berita/font isi/penomoran TIDAK berubah;
data.json identik vA3-final, md5 82f34b3cf142e20ab6a9f2cf0ebd64f4).
Koreksi nobi 6 Des 19:26 atas kesalahan vA7 (hanya blok oranye kanan header):
1. DOT dipindah ke x988-1000 (r6): tepi kanan dot TEPAT di x1000 =
   tepi kanan area konten (kotak stats, kartu featured, kolom ALSO semua
   berakhir x1000) — dot SIMETRIS dengan obyek di bawah, BUKAN nempel
   tepi gambar (jarak dot ke tepi gambar 23px). cy tetap 27/57/87.
2. Teks di dalam blok KEMBALI HITAM (seperti vA6; kontras 9,00:1 vs
   oranye), tetap rata kanan, tepi kanan tinta x976 (gap 12px ke dot).
3. Blok oranye TETAP setinggi penuh header (y0-104) dan PENUH ke tepi
   kanan (x1023). CATATAN GEOMETRI: garis terlebar 217px berakhir
   tinta x976 -> tinta mulai ~x761, jadi box TIDAK BISA tetap x770
   (teks keluar 9px ke navy); box dilebarkan ke kiri jadi x747 supaya
   padding kiri dalam blok tetap ~14px seperti vA7.
Geometri header baru: eyebrow y=6, judul y=16 (ink 31-79), ticker y=84
(ink ~87-99, clearance 5px dari tepi bawah header); kotak oranye x0 = 747,
gap 36px dari ticker yang berakhir x=711.
Geometri = vA2 AS-BUILT (header 104, featured 250, standar 160,
footer 70) kecuali header di atas. Konten dari data.json.
Ilustrasi pre-rasterised PNG di raster/ (SVG sumber di assets/).
Font vendored di fonts/ (Noto Serif Bold/Regular + Noto Sans, OFL).
Ilustrasi pre-rasterised PNG di raster/ (SVG sumber di assets/).
Font vendored di fonts/ (Noto Serif Bold/Regular + Noto Sans, OFL).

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
    # (md5 vA8 c410273b8d7be1b7d4598d1c78dac6d0; vA7 adalah 84c1626dbf06019f969571952bb87adc).
    import shutil
    shutil.copyfile(os.path.join(BASE, "entry.png"), OUT)
    print(f"{OUT}  (stdlib fallback: copied committed entry.png)")
    raise SystemExit(0)

RASTER, FONTS = (os.path.join(BASE, d) for d in ("raster", "fonts"))

NAVY = (11, 30, 58); CREAM = (250, 244, 231); INK = (20, 30, 50)
RED = (178, 34, 34); TEAL = (0, 128, 128); GOLD = (170, 100, 0)
GREEN = (46, 125, 50)
GREY = (90, 90, 90); DARKGREY = (60, 60, 60)
# Kotak header vA8: oranye + teks HITAM (kembali seperti vA6 — koreksi
# nobi 19:26; putih-vs-oranye vA7 hanya 2,33:1, gagal AA).
# Hitam-vs-oranye #FF8C00 = 9,00:1, lolos AA 4,5:1.
BOX_FILL = (255, 140, 0); BOX_TEXT = (0, 0, 0)
ORANGE = (255, 140, 0)

_FONT_SIZES = set()
def F(name, size):
    _FONT_SIZES.add(size)
    return ImageFont.truetype(os.path.join(FONTS, name), size)
SERIF_BLACK = lambda s: F("NotoSerifDisplay-Black.ttf", s)
SERIF_BOLD = lambda s: F("NotoSerif-Bold.ttf", s)
SERIF = lambda s: F("NotoSerif-Regular.ttf", s)
SANS_BOLD = lambda s: F("NotoSans-Bold.ttf", s)
SANS = lambda s: F("NotoSans-Regular.ttf", s)

# ---------- WARNA NOMOR 1–33 (vA4) ----------
# 33 warna unik; tiap nomor punya warnanya sendiri. Dihasilkan golden-angle
# + hill-climb: kontras vs putih min 4,51:1, jarak ΔE antar-warna min 11,6.
# #1 tetap merah gelap (brand). Dipakai badge kartu, dot ALSO, pin peta,
# dan superscript stat (yang merujuk nomor cerita).
_NUMCOL = [
    (144, 14, 25), (14, 131, 42), (79, 14, 144), (135, 109, 13),
    (13, 124, 135), (195, 34, 135), (73, 129, 24), (64, 38, 190),
    (193, 37, 28), (25, 107, 71), (122, 14, 144), (119, 119, 15),
    (14, 90, 144), (195, 34, 81), (20, 107, 34), (49, 28, 205),
    (160, 106, 28), (22, 126, 113), (144, 14, 122), (46, 94, 6),
    (14, 46, 144), (160, 48, 12), (13, 124, 67), (135, 34, 195),
    (120, 91, 26), (24, 125, 157), (144, 14, 79), (31, 132, 7),
    (26, 14, 144), (144, 63, 14), (14, 135, 96), (189, 34, 195),
    (97, 125, 12),
]

# ---------- DATA: data.json is the single source of truth ----------
with open(os.path.join(BASE, "data.json"), encoding="utf-8") as _f:
    DATA = json.load(_f)
TITLE = DATA["title"]
TICKER = DATA["ticker"]
UTC = DATA["utc"]
STATS = [(n, lab, no) for n, lab, no in DATA["stats"]]
_COL = {1: RED, 2: NAVY, 3: RED, 4: TEAL, 5: NAVY, 6: NAVY,
        7: RED, 8: NAVY, 9: GREEN, 10: GREEN, 11: RED}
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
    "4": ("Gambia voters,", "1,773 stations"),
    "14": ("Record December", "rain, Gyeongju"),
    "12": ("Blasts at Redkino", "chemical plant"),
    "32": ("Plateau toll,", "community count"),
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
    """Pin/dot peta vA4 — posisi sama seperti vA3 (DESIGN-vA3.md §6.3);
    isi cakram kini warna nomor ceritanya (_NUMCOL), bukan merah semua.
    #1 Hormuz TEPAT di titik benar perairan selat (56.5E/26.5N).
    5 cakram r6 digeser + leader line 1px ke titik benar (titik r1,5
    warna nomor yang sama). Gap terkecil #9/#10 = 3,3px; assert >= 2px.
    """
    # n, disc_cx, disc_cy, r, fs, outline, true_cx, true_cy (None = di posisi benar)
    pins = [
        (1, 221.1, 848.9, 8, 16, 2, None, None),      # Hormuz 56.5E/26.5N
        (2, 240.0, 838.0, 6, 12, 1, 225.7, 846.8),   # Reko Diq 62E/29N
        (3, 92.5, 845.1, 8, 16, 2, None, None),       # Fort Hood 97.8W/31.1N
        (4, 160.2, 859.9, 8, 16, 2, None, None),      # Banjul 16.6W/13.4N
        (5, 186.0, 842.0, 6, 12, 1, 202.8, 844.8),   # Gaza City 34.5E/31.5N
        (6, 228.0, 868.0, 6, 12, 1, 221.0, 850.1),   # F-16/Fujairah 56.35E/25.12N
        (7, 273.9, 848.3, 8, 16, 2, None, None),      # Fuding 119.9E/27.3N
        (8, 216.0, 830.0, 6, 12, 1, 203.4, 844.5),   # Jerusalem 35.2E/31.8N
        (9, 156.0, 820.0, 6, 12, 1, 173.8, 828.1),   # London 0.19W/51.48N
        (10, 172.1, 826.4, 8, 16, 2, None, None),     # Manchester 2.24W/53.48N
        (11, 199.4, 829.0, 7, 14, 2, None, None),     # Kyiv 30.5E/50.4N
    ]
    centres = {}
    for n, cx, cy, r, fs, ow, tx, ty in pins:
        centres[n] = (cx, cy, r)
        col = _NUMCOL[n - 1]
        if tx is not None:
            d.line([cx, cy, tx, ty], fill=col, width=1)
            d.ellipse([tx - 1.5, ty - 1.5, tx + 1.5, ty + 1.5], fill=col)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col,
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
    d.ellipse([x + 8, y + 8, x + 34, y + 34], fill=_NUMCOL[c["n"] - 1], outline="white", width=2)
    draw_centered_digit(d, x + 21, y + 21, str(c["n"]), SANS_BOLD(15), "white")
    bw = int(d.textlength(c["badge"], font=SERIF_BOLD(10))) + 16
    d.rounded_rectangle([x + w - bw - 12, y + 10, x + w - 12, y + 30], radius=10, fill=NAVY, outline="white", width=1)
    d.text((x + w - bw - 4, y + 14), c["badge"], font=SERIF_BOLD(10), fill="white")
    ty = y + 88
    d.text((x + 10, ty), c["cat"], font=SERIF_BOLD(11), fill=c["col"]); ty += 18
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
    d.text((x + 20, ty + 2), "WHY IT MATTERS", font=SERIF_BOLD(10), fill=RED)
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
    d.ellipse([x + 8, y + 8, x + 32, y + 32], fill=_NUMCOL[c["n"] - 1], outline="white", width=2)
    draw_centered_digit(d, x + 20, y + 20, str(c["n"]), SANS_BOLD(13), "white")
    bw = int(d.textlength(c["badge"], font=SERIF_BOLD(10))) + 14
    d.rounded_rectangle([x + w - bw - 12, y + 8, x + w - 12, y + 26], radius=9, fill=c["col"], outline="white", width=1)
    d.text((x + w - bw - 4, y + 11), c["badge"], font=SERIF_BOLD(10), fill="white")
    ty = y + 58
    d.text((x + 10, ty), c["cat"], font=SERIF_BOLD(10), fill=c["col"]); ty += 16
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
    assert len(_NUMCOL) == 33 and len(set(_NUMCOL)) == 33, "palette must be 33 unique colors"
    W, H = 1024, 1024
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    # Header navy 0-104 (v16 as-built); vA6: eyebrow oranye di atas judul,
    # "6 December 2026" oranye, ticker Noto Sans, kotak oranye kanan
    # TINGGI PENUH header (y 0-104, sudut siku), 3 baris 20px.
    d.rectangle([0, 0, W, 104], fill=NAVY)
    _stack = ["33 SOURCED STORIES", "6 CONTINENTS", "ALL 6 DEC 2026 - UTC"]
    _sw = max(d.textlength(t, font=SERIF_BOLD(20)) for t in _stack)
    # vA8 (koreksi nobi 19:26 atas kesalahan vA7): dot BUKAN nempel tepi
    # gambar — dot SIMETRIS dengan obyek di bawah yang ada di dalam area
    # konten: tepi kanan dot TEPAT di x1000 (= tepi kanan area konten:
    # kotak stats, kartu featured, kolom ALSO semua berakhir x1000).
    # Dot x988-1000 (r6), cy tetap tengah tinta tiap baris (27/57/87);
    # jarak dot ke tepi gambar 23px. Teks KEMBALI HITAM (vA6, kontras
    # 9,00:1 vs oranye), tetap rata kanan, tepi kanan tinta x976 (gap
    # 12px ke dot) — anchor "ra" x978 (side bearing ~2px seperti vA7).
    # CATATAN GEOMETRI: garis terlebar "33 SOURCED STORIES" 217px;
    # tinta berakhir x976 -> tinta mulai ~x761. Box TIDAK BISA tetap
    # x770 (teks akan keluar 9px ke navy); box dilebarkan ke kiri jadi
    # x747 supaya padding kiri dalam blok tetap ~14px seperti vA7.
    # Blok tetap setinggi penuh header (y0-104) dan PENUH ke tepi kanan
    # (x1023). Font 20px, 3 baris, _y 12/42/72 TETAP.
    _text_ra = 978
    _box_x0 = _text_ra - int(_sw) - 14  # 978 - 217 - 14 = 747
    d.rectangle([_box_x0, 0, 1023, 104], fill=BOX_FILL)
    for _i, _txt in enumerate(_stack):
        _y = 12 + _i * 30
        d.text((_text_ra, _y), _txt, font=SERIF_BOLD(20), fill=BOX_TEXT, anchor="ra")
        # Dot SIMETRIS (koreksi nobi 19:19, diperbaiki 19:26): cy = tengah
        # vertikal TINTA baris (26,5/56,5/86,5 -> bulat terdekat 27/57/87,
        # selisih 0,5px seragam di ketiga baris); x988-1000, tepi kanan
        # dot = tepi kanan area konten x1000.
        _cy = _y + 15
        d.ellipse([988, _cy - 6, 1000, _cy + 6], fill=BOX_TEXT)
    # Eyebrow oranye rata kiri + judul dua warna ("Sunday " putih,
    # "6 December 2026" oranye #FF8C00, kontras 7,14:1 vs navy).
    d.text((24, 6), "THE WORLD IN ONE DAY", font=SERIF_BOLD(12), fill=ORANGE)
    _title_pre, _title_or = "Sunday ", "6 December 2026"
    assert TITLE == _title_pre + _title_or, f"title changed vs data.json: {TITLE!r}"
    d.text((24, 16), _title_pre, font=SERIF_BOLD(48), fill="white")
    d.text((24 + d.textlength(_title_pre, font=SERIF_BOLD(48)), 16),
           _title_or, font=SERIF_BOLD(48), fill=ORANGE)
    _tw = d.textlength(TICKER, font=SANS_BOLD(12))
    assert 24 + _tw <= _box_x0 - 8, f"ticker overflow into header box: {24 + _tw:.0f}px > {_box_x0 - 8}"
    d.text((24, 84), TICKER, font=SANS_BOLD(12), fill=(180, 195, 215))
    # UTC strip 106-126
    d.rectangle([0, 106, W, 126], fill="white")
    d.text((24, 111), "THE DAY IN UTC —", font=SERIF_BOLD(11), fill=NAVY)
    uw = d.textlength(UTC, font=SANS(11))
    assert 150 + uw <= 1000, f"UTC strip overflow: {150 + uw:.0f}px"
    d.text((150, 111), UTC, font=SANS(11), fill=INK)
    # Stats 130-186 (vA5, nobi 17:58: kotak stats +8px (48→56px), gap ke
    # featured 14→6px; teks dipusatkan vertikal — vA4 tinta label baris 2
    # menembus tepi bawah kotak (ink 180 > 178). Ukur tinta: angka bold 21
    # ink +8..+23, sup bold 10 ink +3..+11, label sans 10 ink +3..+14.
    # Blok merah vA6 [24,130,124,186]: tepi kiri 16->24 (flush margin
    # kiri); teks di-center BERDASARKAN TINTA — anchor "ma" memusatkan
    # advance width, dan bearing serif membuat tinta SUNDAY bergeser
    # 1,5px (ink 52-93, pad 28/31); ink-centering memberi padding
    # kiri-kanan SAMA per baris (SUNDAY 29,5/29,5, IN NUMBERS 16/16,
    # story no. 8/8). Y teks tetap (ink vertikal 139-177, padding 9/9).
    d.rounded_rectangle([24, 130, 124, 186], radius=4, fill=RED)
    def _redline(_y, _text, _font):
        _bb = d.textbbox((0, 0), _text, font=_font)
        _cx = (_bb[0] + _bb[2]) / 2
        d.text((74 - _cx, _y), _text, font=_font, fill="white")
    _redline(135, "SUNDAY", SERIF_BOLD(11))
    _redline(149, "IN NUMBERS", SERIF_BOLD(11))
    _redline(163, "story no. in colour", SANS(10))
    sx = 130
    for num, lab, no in STATS:
        d.rectangle([sx, 130, sx + 140, 186], outline=(200, 190, 170), width=1, fill="white")
        d.text((sx + 8, 131), num, font=SANS_BOLD(21), fill=NAVY)
        sup = SANS_BOLD(10)
        d.text((sx + 8 + d.textlength(num, font=SANS_BOLD(21)) + 4, 133), no, font=sup, fill=_NUMCOL[int(no) - 1])
        lines = _STAT_LABEL_SPLIT[no]
        assert " ".join(lines) == lab, f"stat label mismatch vs data.json: {lab}"
        yy = 156
        for ln in lines:
            d.text((sx + 8, yy), ln, font=SANS(10), fill=DARKGREY); yy += 11
        sx += 146
    assert sx - 146 + 140 == 1000, f"stats right edge must be x=1000, got {sx - 146 + 140}"
    # vA5: kotak stats 56px (130–186), gap ke featured 192-186=6px; tinta
    # stat: sup paling atas 136 (padding 6), label baris 2 paling bawah 181
    # (padding 5) — tidak ada tinta yang menyentuh/menembus tepi kotak.
    # Featured 192-442 (250px), 3 cols
    fx = [24, 352, 680]; fw = 320
    for c, x in zip(FEATURED, fx):
        card_featured(d, img, x, 192, fw, 250, c)
    # Standard 446-606, 612-772, 4 cols
    sw = 238; sx0 = [24, 270, 516, 762]
    for i, c in enumerate(STANDARD):
        row, col = divmod(i, 4)
        card_standard(d, img, sx0[col], 446 + row * 166, sw, 160, c)
    # Bottom 776-946: map left, ALSO right (nomor 12–33, dot warna unik)
    d.text((24, 776), "WHERE IT HAPPENED", font=SERIF_BOLD(13), fill=NAVY)
    mp = Image.open(os.path.join(RASTER, "map.png")).resize((300, 150))
    img.paste(mp, (24, 796))
    draw_map_pins(d, img)
    d.text((24, 938), "WORLD MAP — PINS 1–3 FEATURED · DOTS 4–11", font=SERIF_BOLD(10), fill=DARKGREY)
    d.text((330, 776), "ALSO ON SUNDAY 6 DECEMBER — 22 MORE", font=SERIF_BOLD(13), fill=NAVY)
    def also_col(items, x0, w, start_no):
        y = 798
        for k, (tag, txt, src) in enumerate(items):
            no = start_no + k
            col = _NUMCOL[no - 1]
            # Dot nomor: cakram r6 warna unik + digit putih 10px di tengah.
            d.ellipse([x0, y - 1, x0 + 12, y + 11], fill=col, outline="white", width=1)
            draw_centered_digit(d, x0 + 6, y + 5, str(no), SANS_BOLD(10), "white")
            tx0 = x0 + 15
            tw = d.textlength(tag + " ", font=SANS_BOLD(10))
            sw_ = d.textlength(src, font=SANS(10))
            avail = w - 15 - tw - sw_ - 2
            lines = wrap(d, txt, SERIF(10), avail)
            assert len(lines) == 1, f"ALSO item too long: {txt}"
            d.text((tx0, y), tag, font=SANS_BOLD(10), fill=NAVY)
            d.text((tx0 + tw, y), txt, font=SERIF(10), fill=INK)
            d.text((x0 + w - sw_, y), src, font=SANS(10), fill=RED)
            y += 14
        assert x0 + w <= 1000, f"ALSO column right edge must be <= x=1000, got {x0 + w}"
        return y
    also_col(ALSO_L, 330, 318, 12); also_col(ALSO_R, 672, 328, 23)
    # vA5 (nobi 18:01): gap antar-kolom ALSO 2px → 24px. Kolom kiri
    # dipersempit 340→318 (slack terketat 23,1px, PHILIPPINES); kolom kanan
    # TIDAK diubah (x0=672, w=328 — baris SOUTH SUDAN hanya slack 5,7px).
    # Gap tinta antar-kolom sebelum: 2–4px (min 2px, baris PENTAGON).
    # Footer navy 954-1024: DATE CHECK 2 baris (11px) + all-dated + legenda
    # berdefinisi (DESIGN-vA3.md §7.5 — 174 karakter, muat 976px; fallback
    # yang sudah disetujui bila assert lebar gagal: hapus " (publication date)").
    d.rectangle([0, 954, W, 1024], fill=NAVY)
    dc = wrap(d, "DATE CHECK — NOT 6 DEC, LEFT OUT:  " + DATE_CHECK, SERIF_BOLD(11), 976)
    assert len(dc) <= 2, f"DATE CHECK >2 lines: {len(dc)}"
    yy = 964
    for ln in dc:
        d.text((24, yy), ln, font=SERIF_BOLD(11), fill="white"); yy += 16
    _foot3 = ("All 33 items dated Sunday 6 December 2026 (publication date).   "
              "CONFIRMED = several outlets · OFFICIAL = from the authority · "
              "REPORTED = one outlet · CLAIM = unverified claim")
    if d.textlength(_foot3, font=SANS(11)) > 976:
        _foot3 = ("All 33 items dated Sunday 6 December 2026.   "
                  "CONFIRMED = several outlets · OFFICIAL = from the authority · "
                  "REPORTED = one outlet · CLAIM = unverified claim")
    assert d.textlength(_foot3, font=SANS(11)) <= 976, \
        f"footer line 3 overflow: {d.textlength(_foot3, font=SANS(11)):.0f}px"
    d.text((24, 1000), _foot3, font=SANS(11), fill=(180, 195, 215))
    assert min(_FONT_SIZES) >= 10, f"font below 10px floor: {sorted(_FONT_SIZES)}"
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    img.save(OUT, "PNG")
    return OUT

if __name__ == "__main__":
    p = main()
    b = open(p, "rb").read()
    print(f"{p}  {len(b)} bytes  {hashlib.md5(b).hexdigest()}  1024x1024")
    assert len(b) < 1024 * 1024, "over 1 MiB"

#!/usr/bin/env python3
"""Final entry Tim A vA15 — make.fun bounty news-image-20261206.
"Sum up 6 December's world news in one image" (Sunday 6 December 2026).
Writes /output/entry.png (1024x1024, <1 MiB, deterministic, no network).

vA15 = REVISI LANGSUNG atas vA14 (perintah nobi, 7 Des 2026):
HANYA dua scene featured digambar ulang dengan konsep baru yang HIDUP
(manusia beraksi, cahaya hangat + bayangan, detail kaya, ada momen —
bukan diagram datar):
(1) FEATURED #1 Eisenkot: ruang sidang Knesset yang ramai saat voting —
    anggota berdiri, tangan terangkat, sorot lampu hangat; papan tally
    di dinding belakang "47 / 61 TO GOVERN" (dulu: gedung Knesset +
    menorah + batang 47/61).
(2) FEATURED #3 Wall Street: lantai bursa malam yang sibuk — trader
    menunjuk layar, ticker tape berjalan, bel pembukaan, jam dunia
    NEW YORK 21:00 / TOKYO 09:00, papan "80 -> 115 HRS" (dulu: jam
    besar 23/5 + grafik naik).
Teks/angka/layout TIDAK berubah; data.json byte-identik
data-vA14.json; geometri, crop band scene (0,70,634,234) -> (320,83),
dan semua file lain byte-identik vA14.
HANYA build file gambar — TIDAK submit, TIDAK push/commit.
Geometri vA15 (= vA14): header 0-92, UTC 94-108, stats 112-154,
featured 160-348 (188), standar 354-804 (146, gap 6), judul bawah 804,
peta+ALSO 820-952, DATE CHECK 956-998, footer 1000-1024.
Konten dari data.json. Ilustrasi pre-rasterised PNG di raster/
(SVG sumber di assets/). Font vendored di fonts/ (Noto, OFL).
Run:  python3 main.py            ->  /output/entry.png
       ENTRY_OUTPUT=entry.png python3 main.py   (local override)
Draws with stdlib + Pillow where available; in the make.fun sandbox
(stdlib only, no Pillow) it copies the committed entry.png instead.
No network access.
"""
import hashlib, json, os
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    # make.fun sandbox runs stdlib-only, so Pillow is NOT available there.
    # Fall back to the committed render, byte-identical to the drawn output.
    # (md5 vA15 a2cd46044ccb91b1a2c03c8de8b3f7cb).
    import shutil
    shutil.copyfile(os.path.join(BASE, "entry.png"), OUT)
    print(f"{OUT}  (stdlib fallback: copied committed entry.png)")
    raise SystemExit(0)

RASTER, FONTS = (os.path.join(BASE, d) for d in ("raster", "fonts"))

NAVY = (11, 30, 58); CREAM = (250, 244, 231); INK = (20, 30, 50)
RED = (178, 34, 34); TEAL = (0, 128, 128); GOLD = (170, 100, 0)
GREEN = (46, 125, 50)
GREY = (90, 90, 90); DARKGREY = (60, 60, 60)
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
SANS_ITALIC = lambda s: F("NotoSans-Italic.ttf", s)

# ---------- WARNA NOMOR 1–34 (vA4, 33 warna + 1) ----------
# 33 warna unik vA4 (kontras vs putih min 4,51:1); #34 = warna ke-34 baru
# (117, 14, 144) — jarak dari tetangga terdekat dicek di bawah.
_NUMCOL = [
    (144, 14, 25), (14, 131, 42), (79, 14, 144), (135, 109, 13),
    (13, 124, 135), (195, 34, 135), (73, 129, 24), (64, 38, 190),
    (193, 37, 28), (25, 107, 71), (122, 14, 144), (119, 119, 15),
    (14, 90, 144), (195, 34, 81), (20, 107, 34), (49, 28, 205),
    (160, 106, 28), (22, 126, 113), (144, 14, 122), (46, 94, 6),
    (14, 46, 144), (160, 48, 12), (13, 124, 67), (135, 34, 195),
    (120, 91, 26), (24, 125, 157), (144, 14, 79), (31, 132, 7),
    (26, 14, 144), (144, 63, 14), (14, 135, 96), (189, 34, 195),
    (97, 125, 12), (117, 14, 144),
]

# ---------- DATA: data.json is the single source of truth ----------
with open(os.path.join(BASE, "data.json"), encoding="utf-8") as _f:
    DATA = json.load(_f)
TITLE = DATA["title"]
TICKER = DATA["ticker"]
UTC = DATA["utc"]
EYEBROW = DATA["eyebrow"]
STATS = [(n, lab, no) for n, lab, no in DATA["stats"]]
_COL = {1: RED, 2: NAVY, 3: RED, 4: RED, 5: NAVY, 6: GREEN, 7: TEAL,
        8: TEAL, 9: NAVY, 10: RED, 11: RED, 12: TEAL, 13: NAVY, 14: TEAL,
        15: RED}
_SCENE = {1: "featured-1", 2: "featured-2", 3: "featured-3",
          4: "std-4", 5: "std-5", 6: "std-6", 7: "std-7", 8: "std-8",
          9: "std-9", 10: "std-10", 11: "std-11", 12: "std-12",
          13: "std-13", 14: "std-14", 15: "std-15"}
def _card(c):
    d = dict(c); d["col"] = _COL[c["n"]]; d["scene"] = _SCENE[c["n"]]; return d
FEATURED = [_card(c) for c in DATA["featured"]]
STANDARD = [_card(c) for c in DATA["standard"]]
ALSO_L = [tuple(x) for x in DATA["also_left"]]
ALSO_R = [tuple(x) for x in DATA["also_right"]]
DATE_CHECK = DATA["date_check"]
_STAT_LABEL_SPLIT = {
    "4": ("Tankers ablaze,", "Iran claims"),
    "2": ("Barrow wins", "3rd term"),
    "8": ("Tents flooded,", "Gaza storms"),
    "3": ("Hours a day US", "stocks trade"),
    "1": ("Yashar seats =", "Likud seats"),
    "6": ("Verstappen's", "winning margin"),
}
_CAT_SHORT = {
    "M-EAST — STRAIT OF HORMUZ": "M-EAST — HORMUZ",
    "AFRICA — THE GAMBIA": "AFRICA — GAMBIA",
    "EUROPE — NORTH CYPRUS": "EUROPE — CYPRUS",
    "AUSTRALIA — SOUTH AUSTRALIA": "AUSTRALIA — S. AUSTRALIA",
}
_CAT_SHORT2 = {
    "AUSTRALIA — S. AUSTRALIA": "AUSTRALIA — SA",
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

def cat_src_row(d, x, y, w, cat, src, cat_font, col):
    """Baris region (vA11, diwarisi vA14): label kiri + sumber italic merah
    kanan, SATU BARIS. Coba berurutan (label penuh, sumber penuh) ->
    (label pendek, sumber penuh) -> (label pendek, sumber pertama) ->
    (label pendek-2, sumber pertama) -> (region saja, sumber pertama);
    pakai yang pertama muat; assert ada yang muat. Data TIDAK diubah."""
    first_src = src.split(" · ")[0]
    short = _CAT_SHORT.get(cat, cat)
    short2 = _CAT_SHORT2.get(short, short)
    cands = [(cat, src), (short, src), (short, first_src),
             (short2, first_src), (cat.split(" — ")[0], first_src)]
    cat_txt, src_txt = cands[-1]
    for ct, st in cands:
        if d.textlength(ct, font=cat_font) + d.textlength(st, font=SANS_ITALIC(10)) + 8 <= w - 20:
            cat_txt, src_txt = ct, st
            break
    assert d.textlength(cat_txt, font=cat_font) + d.textlength(src_txt, font=SANS_ITALIC(10)) + 8 <= w - 20, \
        f"cat+src overflow: {cat_txt!r} + {src_txt!r}"
    sw = d.textlength(src_txt, font=SANS_ITALIC(10))
    d.text((x + 10, y), cat_txt, font=cat_font, fill=col)
    d.text((x + w - 10 - sw, y), src_txt, font=SANS_ITALIC(10), fill=RED)
    return cat_txt

# Peta tampil (24,820) 264x132 (aspek 2:1, sama dengan map.svg 600x300).
# Proyeksi: x = 156 + 0.7333*lon; y = 886 - 0.7333*lat.
# Pin MERAH (178,34,34) bernomor putih, kontras vs peta terang.
def draw_map_pins(d, img):
    """Pin 1-15 = semua cerita bergambar. Disc digeser + leader line 1px
    ke titik benar bila cluster bertumpuk; titik benar = dot r1,5 merah.
    #1 Jerusalem 35.2E/31.8N; #2 Banjul 16.6W/13.4N; #3 New York 74W/40.7N;
    #4 Hormuz 56.5E/26.5N; #5 Gaza 34.5E/31.5N; #6 Abu Dhabi 54.4E/24.5N;
    #7 Geneva 6.1E/46.2N; #8 Rome 12.45E/41.9N; #9 Doha 51.5E/25.3N;
    #10 Beirut 35.5E/33.9N; #11 Fujian 119.9E/27.3N; #12 Gyeongju 129.2E/35.8N;
    #13 Leh 77.6E/34.2N; #14 Azores 25.7W/37.8N; #15 Roxby Downs 136.9E/30.6S
    (BOM resmi 6 Des: tertinggi SA 46,4C — vA13 salah pakai kota pesisir).
    Label: BANJUL, GAZA, ISRAEL, HORMUZ (9px bold navy + stroke putih).
    Inset Timur Tengah (24,902)-(138,950): skema 6 titik (1,4,5,6,9,10).
    """
    pins = [
        (1, 190.0, 850.0, 6, 12, 181.8, 862.7),   # Jerusalem
        (2, 143.8, 876.2, 6, 12, None, None),     # Banjul (on point)
        (3, 101.7, 856.2, 6, 12, None, None),     # New York (on point)
        (4, 204.0, 854.0, 6, 12, 197.4, 866.6),   # Hormuz
        (5, 170.0, 872.0, 6, 12, 181.3, 862.9),   # Gaza
        (6, 200.0, 878.0, 6, 12, 195.9, 868.0),   # Abu Dhabi
        (7, 146.0, 838.0, 6, 12, 160.5, 852.1),   # Geneva
        (8, 170.0, 832.0, 6, 12, 165.1, 855.3),   # Rome
        (9, 186.0, 880.0, 6, 12, 193.8, 867.5),   # Doha
        (10, 174.0, 848.0, 6, 12, 182.0, 861.1),  # Beirut
        (11, 243.9, 866.0, 6, 12, None, None),    # Fujian (on point)
        (12, 256.0, 852.0, 6, 12, 250.7, 859.8),  # Gyeongju
        (13, 224.0, 846.0, 6, 12, 212.9, 860.9),  # Leh
        (14, 128.0, 850.0, 6, 12, 137.2, 858.3),  # Azores
        (15, 256.4, 908.4, 6, 12, None, None),    # Roxby Downs (on point)
    ]
    centres = {}
    for n, cx, cy, r, fs, tx, ty in pins:
        centres[n] = (cx, cy, r)
        if tx is not None:
            d.line([cx, cy, tx, ty], fill=RED, width=1)
            d.ellipse([tx - 1.5, ty - 1.5, tx + 1.5, ty + 1.5], fill=RED)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
                  outline="white", width=2)
        draw_centered_digit(d, cx, cy, str(n), SANS_BOLD(fs), "white")
    items = list(centres.items())
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            (n1, (x1, y1, r1)), (n2, (x2, y2, r2)) = items[i], items[j]
            gap = ((x1 - x2) ** 2 + (y1 - y2) ** 2) ** 0.5 - r1 - r2
            assert gap >= 2.0, f"map markers {n1}/{n2} gap {gap:.2f}px < 2px"
    # Label tempat kunci (stroke putih supaya terbaca di atas peta).
    lab_font = SANS_BOLD(9)
    for txt, (lx, ly) in [("BANJUL", (104, 888)), ("GAZA", (148, 856)),
                          ("ISRAEL", (186, 832)), ("HORMUZ", (206, 890))]:
        d.text((lx, ly), txt, font=lab_font, fill=NAVY,
               stroke_width=2, stroke_fill="white")
    # Inset Timur Tengah: panel putih (24,902)-(138,950), skema 6 titik.
    d.rectangle([24, 902, 138, 950], fill="white", outline=NAVY, width=1)
    d.rectangle([26, 904, 136, 948], fill=(247, 234, 208), outline=None)
    d.text((30, 906), "MIDEAST ZOOM", font=SANS_BOLD(8), fill=NAVY)
    d.polygon([(36, 946), (36, 926), (60, 918), (90, 918), (118, 926),
               (132, 936), (132, 946)], fill=(233, 220, 192))
    d.polygon([(96, 918), (118, 926), (132, 936), (132, 946), (96, 946)],
              fill=(180, 210, 225))
    inset = {1: (58, 934), 5: (50, 940), 10: (62, 926),
             4: (112, 926), 9: (98, 938), 6: (106, 942)}
    for n, (ix, iy) in inset.items():
        d.ellipse([ix - 5, iy - 5, ix + 5, iy + 5], fill=RED,
                  outline="white", width=1)
        draw_centered_digit(d, ix, iy, str(n), SANS_BOLD(8), "white")

def card_featured(d, img, x, y, w, h, c):
    # vA15: 3 kartu featured sebaris (320x188). Scene crop (0,70,634,234)
    # -> resize (320,83): ilustrasi +30% vs vA13 (64px), aspek terjaga
    # (crop band diperlebar ke bawah, tanpa stretch). Banner chip overlay
    # di bawah scene (y+61..81). Baris region y+89; judul 18px <=2 baris;
    # deck TEPAT 2 baris 10px; WHY label y+160, teks WHY 1 baris y+172
    # (WHY naik 4px vs vA13; gap deck->WHY ~12px, dulu ~35px).
    d.rounded_rectangle([x, y, x + w, y + h], radius=6, fill="white", outline=(200, 190, 170), width=1)
    raw = Image.open(os.path.join(RASTER, f"{c['scene']}.png"))
    scene = raw.crop((0, 70, 634, 234)).resize((w, 83))
    img.paste(scene, (x, y))
    d.ellipse([x + 8, y + 8, x + 34, y + 34], fill=_NUMCOL[c["n"] - 1], outline="white", width=2)
    draw_centered_digit(d, x + 21, y + 21, str(c["n"]), SANS_BOLD(15), "white")
    bw = int(d.textlength(c["badge"], font=SERIF_BOLD(10))) + 16
    d.rounded_rectangle([x + w - bw - 12, y + 10, x + w - 12, y + 30], radius=10, fill=NAVY, outline="white", width=1)
    d.text((x + w - bw - 4, y + 14), c["badge"], font=SERIF_BOLD(10), fill="white")
    _bw = int(d.textlength(c["banner"], font=SERIF_BOLD(11))) + 16
    d.rounded_rectangle([x + 8, y + 61, x + 8 + _bw, y + 81], radius=4, fill=NAVY, outline="white", width=1)
    d.text((x + 16, y + 65), c["banner"], font=SERIF_BOLD(11), fill=(255, 215, 106))
    ty = y + 89
    cat_src_row(d, x, ty, w, c["cat"], c["src"], SERIF_BOLD(11), c["col"]); ty += 16
    hl = wrap(d, c["title"].replace("\n", " "), SERIF_BOLD(18), w - 20)
    assert len(hl) <= 2, f"featured headline >2 lines: {c['title']}"
    for ln in hl: d.text((x + 10, ty), ln, font=SERIF_BOLD(18), fill=INK); ty += 20
    dk = wrap(d, c["deck"].replace("\n", " "), SANS(10), w - 20)
    assert len(dk) == 2, f"featured deck must be exactly 2 lines (vA15): {c['n']} got {len(dk)}: {dk}"
    for ln in dk: d.text((x + 10, ty), ln, font=SANS(10), fill=DARKGREY); ty += 13
    assert ty <= y + 158, f"featured deck collides with WHY: {c['n']} ty={ty}"
    d.rectangle([x + 10, y + 160, x + 14, y + 183], fill=RED)
    d.text((x + 20, y + 160), "WHY IT MATTERS", font=SERIF_BOLD(10), fill=RED)
    wh = wrap(d, c["why"].replace("\n", " "), SANS(11), w - 26)
    assert len(wh) <= 1, f"WHY >1 line: {c['n']}"
    d.text((x + 20, y + 172), wh[0], font=SANS(11), fill=INK)

def card_standard(d, img, x, y, w, h, c):
    # vA15: kartu standar 238x146 (4 kolom x 3 baris). Scene crop
    # (0,25,484,160) -> resize (238,62). Baris region y+66; judul 16px
    # TEPAT 1 baris (gaya spanduk pendek); deck TEPAT 2 baris 10px;
    # WHY 1 baris y+126: "WHY:" merah + teks.
    d.rounded_rectangle([x, y, x + w, y + h], radius=6, fill="white", outline=(200, 190, 170), width=1)
    raw = Image.open(os.path.join(RASTER, f"{c['scene']}.png"))
    scene = raw.crop((0, 25, 484, 160)).resize((w, 62))
    img.paste(scene, (x, y))
    d.ellipse([x + 8, y + 8, x + 30, y + 30], fill=_NUMCOL[c["n"] - 1], outline="white", width=2)
    draw_centered_digit(d, x + 19, y + 19, str(c["n"]), SANS_BOLD(13), "white")
    bw = int(d.textlength(c["badge"], font=SERIF_BOLD(10))) + 14
    d.rounded_rectangle([x + w - bw - 12, y + 8, x + w - 12, y + 26], radius=9, fill=c["col"], outline="white", width=1)
    d.text((x + w - bw - 4, y + 11), c["badge"], font=SERIF_BOLD(10), fill="white")
    ty = y + 66
    cat_src_row(d, x, ty, w, c["cat"], c["src"], SERIF_BOLD(10), c["col"]); ty += 14
    hl = wrap(d, c["title"].replace("\n", " "), SERIF_BOLD(16), w - 20)
    assert len(hl) == 1, f"std headline must be exactly 1 line (vA15): {c['n']} got {len(hl)}: {hl}"
    d.text((x + 10, ty), hl[0], font=SERIF_BOLD(16), fill=INK); ty += 17
    dk = wrap(d, c["deck"].replace("\n", " "), SANS(10), w - 20)
    assert len(dk) == 2, f"std deck must be exactly 2 lines (vA15): {c['n']} got {len(dk)}: {dk}"
    for ln in dk: d.text((x + 10, ty), ln, font=SANS(10), fill=DARKGREY); ty += 12
    why_txt = "WHY: " + c["why"]
    wl = wrap(d, why_txt, SANS(10), w - 20)
    assert len(wl) == 1, f"std WHY must be 1 line: {c['n']} got {wl}"
    pw = d.textlength("WHY: ", font=SANS_BOLD(10))
    d.text((x + 10, y + 126), "WHY: ", font=SANS_BOLD(10), fill=RED)
    d.text((x + 10 + pw, y + 126), c["why"], font=SANS(10), fill=INK)

def main():
    for name in list(_SCENE.values()) + ["map"]:
        assert os.path.exists(os.path.join(RASTER, f"{name}.png")), f"missing raster {name}.png"
    assert len(_NUMCOL) == 34 and len(set(_NUMCOL)) == 34, "palette must be 34 unique colors"
    assert len(FEATURED) == 3 and len(STANDARD) == 12, "must be 3 featured + 12 standard"
    assert len(ALSO_L) + len(ALSO_R) == 19, "must be 19 ALSO"
    W, H = 1024, 1024
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    # Header navy 0-92; kotak oranye kanan TINGGI PENUH, 3 baris 18px,
    # teks HITAM (kontras 9,00:1 vs oranye), dot SIMETRIS tepi kanan
    # konten x1000 (koreksi nobi 19:26, diwarisi vA12).
    d.rectangle([0, 0, W, 92], fill=NAVY)
    _stack = ["34 SOURCED STORIES", "6 CONTINENTS", "ALL 6 DEC 2026 - UTC"]
    _sw = max(d.textlength(t, font=SERIF_BOLD(18)) for t in _stack)
    _text_ra = 978
    _box_x0 = _text_ra - int(_sw) - 14
    d.rectangle([_box_x0, 0, 1023, 92], fill=BOX_FILL)
    for _i, _txt in enumerate(_stack):
        _y = 6 + _i * 28
        d.text((_text_ra, _y), _txt, font=SERIF_BOLD(18), fill=BOX_TEXT, anchor="ra")
        _cy = _y + 13
        d.ellipse([988, _cy - 6, 1000, _cy + 6], fill=BOX_TEXT)
    _eb_full = EYEBROW
    _eb_short = ("THE WORLD ON ONE PAGE \u2022 EVERY ITEM DATED SUNDAY 6 DECEMBER 2026 "
                 "\u2022 6 CONTINENTS, IN ANY TIME ZONE")
    _eb = _eb_full
    if d.textlength(_eb, font=SERIF_BOLD(12)) > _box_x0 - 8 - 24:
        _eb = _eb_short
    assert d.textlength(_eb, font=SERIF_BOLD(12)) <= _box_x0 - 8 - 24, \
        f"eyebrow overflow even short: {d.textlength(_eb, font=SERIF_BOLD(12)):.0f}px"
    d.text((24, 4), _eb, font=SERIF_BOLD(12), fill=ORANGE)
    _title_pre, _title_or = "Sunday ", "6 December 2026"
    assert TITLE == _title_pre + _title_or, f"title changed vs data.json: {TITLE!r}"
    d.text((24, 10), _title_pre, font=SERIF_BOLD(44), fill="white")
    d.text((24 + d.textlength(_title_pre, font=SERIF_BOLD(44)), 10),
           _title_or, font=SERIF_BOLD(44), fill=ORANGE)
    _tw = d.textlength(TICKER, font=SANS_BOLD(12))
    assert 24 + _tw <= _box_x0 - 8, f"ticker overflow into header box: {24 + _tw:.0f}px > {_box_x0 - 8}"
    d.text((24, 72), TICKER, font=SANS_BOLD(12), fill=(180, 195, 215))
    # UTC strip 94-108 (teks y98)
    d.rectangle([0, 94, W, 108], fill="white")
    d.text((24, 98), "THE DAY IN UTC —", font=SERIF_BOLD(11), fill=NAVY)
    uw = d.textlength(UTC, font=SANS(11))
    assert 150 + uw <= 1000, f"UTC strip overflow: {150 + uw:.0f}px"
    d.text((150, 98), UTC, font=SANS(11), fill=INK)
    # Stats 112-154 (42px): blok merah [24,112,124,154]; angka 18px +
    # label 2 baris 10px (leading 9px); sup nomor cerita warna nomor.
    # vA15: isi digeser ke atas (angka y113->110, label y135/145->128/137)
    # karena di vA13 tinta label baris-2 tembus 3-5px ke bawah tepi bawah
    # kotak (157-159 vs tepi 154); kini tinta terbawah <=151 (gap >=3px).
    d.rounded_rectangle([24, 112, 124, 154], radius=4, fill=RED)
    def _redline(_y, _text, _font):
        _bb = d.textbbox((0, 0), _text, font=_font)
        _cx = (_bb[0] + _bb[2]) / 2
        d.text((74 - _cx, _y), _text, font=_font, fill="white")
    _redline(113, "SUNDAY", SERIF_BOLD(11))
    _redline(125, "IN NUMBERS", SERIF_BOLD(11))
    _redline(135, "story no. in colour", SANS(10))
    sx = 130
    for num, lab, no in STATS:
        d.rectangle([sx, 112, sx + 140, 154], outline=(200, 190, 170), width=1, fill="white")
        d.text((sx + 8, 110), num, font=SANS_BOLD(18), fill=NAVY)
        sup = SANS_BOLD(10)
        d.text((sx + 8 + d.textlength(num, font=SANS_BOLD(18)) + 4, 112), no, font=sup, fill=_NUMCOL[int(no) - 1])
        lines = _STAT_LABEL_SPLIT[no]
        assert " ".join(lines) == lab, f"stat label mismatch vs data.json: {lab}"
        yy = 128
        for ln in lines:
            d.text((sx + 8, yy), ln, font=SANS(10), fill=DARKGREY); yy += 9
        sx += 146
    assert sx - 146 + 140 == 1000, f"stats right edge must be x=1000, got {sx - 146 + 140}"
    # Featured vA15: 160-348 (188px), 3 kolom x 320 (gap 8)
    fx = [24, 352, 680]; fw = 320
    for c, x in zip(FEATURED, fx):
        card_featured(d, img, x, 160, fw, 188, c)
    # Standard vA15: 354-804 (146px, gap 6), 4 kolom; 3 baris x 4
    sw = 238; sx0 = [24, 270, 516, 762]
    for i, c in enumerate(STANDARD):
        row, col = divmod(i, 4)
        card_standard(d, img, sx0[col], 354 + row * 152, sw, 146, c)
    # Bottom vA15 804-952: peta kiri (264x132 di y820), ALSO kanan
    # dalam kontainer PUTIH [300,820,1000,952]; judul di luar kontainer.
    d.text((24, 804), "WHERE IT HAPPENED — PINS 1–15", font=SERIF_BOLD(13), fill=NAVY)
    mp = Image.open(os.path.join(RASTER, "map.png")).resize((264, 132))
    img.paste(mp, (24, 820))
    draw_map_pins(d, img)
    d.rounded_rectangle([300, 820, 1000, 952], radius=6, fill="white", outline=(200, 190, 170), width=1)
    d.text((300, 804), "ALSO ON SUNDAY 6 DECEMBER — 19 MORE", font=SERIF_BOLD(13), fill=NAVY)
    def also_col(items, x0, w, start_no):
        y = 828
        for k, (tag, txt, src) in enumerate(items):
            no = start_no + k
            nw = d.textlength(str(no), font=SANS_BOLD(11))
            d.text((x0, y), str(no), font=SANS_BOLD(11), fill=_NUMCOL[no - 1])
            tx0 = x0 + nw + 4
            tw = d.textlength(tag + " ", font=SANS_BOLD(11))
            sw_ = d.textlength(src, font=SANS(10))
            avail = w - (nw + 4) - tw - sw_ - 2
            lines = wrap(d, txt, SERIF(11), avail)
            assert len(lines) == 1, f"ALSO item too long: {txt} -> {lines}"
            d.text((tx0, y), tag, font=SANS_BOLD(11), fill=INK)
            d.text((tx0 + tw, y), txt, font=SERIF(11), fill=INK)
            d.text((x0 + w - sw_, y), src, font=SANS(10), fill=RED)
            y += 12
        assert x0 + w <= 992, f"ALSO column right edge must be <= x=992, got {x0 + w}"
        return y
    also_col(ALSO_L, 310, 330, 16); also_col(ALSO_R, 656, 336, 26)
    # DATE CHECK: strip ORANYE menonjol 956-998 (bukan footer navy kecil):
    # 2 baris item + 1 baris legenda HOW SURE lengkap.
    d.rectangle([0, 956, W, 998], fill=ORANGE)
    dc = wrap(d, "DATE CHECK — NOT 6 DEC, LEFT OUT:  " + DATE_CHECK, SERIF_BOLD(11), 976)
    assert len(dc) <= 2, f"DATE CHECK >2 lines: {len(dc)}"
    yy = 960
    for ln in dc:
        d.text((24, yy), ln, font=SERIF_BOLD(11), fill="black"); yy += 13
    _legend = ("HOW SURE — CONFIRMED = several outlets · OFFICIAL = authority · "
               "REPORTED = one outlet · CLAIM = unverified claim")
    assert d.textlength(_legend, font=SANS_BOLD(10)) <= 976, \
        f"legend overflow: {d.textlength(_legend, font=SANS_BOLD(10)):.0f}px"
    d.text((24, 986), _legend, font=SANS_BOLD(10), fill="black")
    # Footer navy 1000-1024: satu baris.
    d.rectangle([0, 1000, W, 1024], fill=NAVY)
    d.text((24, 1006), "All 34 items dated Sunday 6 December 2026.", font=SANS(11), fill=(180, 195, 215))
    assert min(_FONT_SIZES) >= 8, f"font below 8px floor: {sorted(_FONT_SIZES)}"
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    img.save(OUT, "PNG")
    return OUT

if __name__ == "__main__":
    p = main()
    b = open(p, "rb").read()
    print(f"{p}  {len(b)} bytes  {hashlib.md5(b).hexdigest()}  1024x1024")
    assert len(b) < 1024 * 1024, "over 1 MiB"

#!/usr/bin/env python3
"""Final entry Tim A vA12 — make.fun bounty news-image-20261206.
"Sum up 6 December's world news in one image" (Sunday 6 December 2026).
Writes /output/entry.png (1024x1024, <1 MiB, deterministic, no network).

vA12 = REBUILD dari vA11 + perintah nobi: (1) gap deck-WHY kartu featured
1-4 diisi dengan cara (a) — deck featured diperpanjang 1 kalimat narasi
dari Fakta terverifikasi, tepat 3 baris di keempat kartu (WHY tetap
1 baris, kartu tetap 245px, layout vertikal lain tak berubah); (2) baris
ALSO tanpa disc nomor — nomor teks merah terang (255,120,110), tag region
oranye #FF8C00 (kontras 7,14:1 vs navy), isi krem, sumber merah terang;
(3) nit audit vA11: scene #13 "CEDUNA" -> "ROXBY DOWNS" + pin peta #13
pindah ke Roxby Downs (136,9E/30,6S); separator ribuan stats "227.642"
-> "227,642" (koma, seperti deck #11). HANYA build file gambar — TIDAK
submit, TIDAK push/commit.
- Featured 4 (238x245): deck 3 baris 10px (y+155..~194), WHY y+207/221.
- Standar 10 (192x162): tidak berubah. Bottom 771-949: peta + ALSO
  simetris, kontainer navy [330,791,1000,949], judul ALSO di luar.
- Peta: pin 1-14; pin 13 = Roxby Downs (proyeksi vA11:
  x = 174 + 0.8333*lon, y = 862.91 - 0.7996*lat -> 288.1, 887.4);
  pin 14 = Sydney, disc digeser (308,898) + leader.
- File vA11 TIDAK disentuh: data data.json, raster raster/,
  aset assets/.
Geometri vA12 (= vA11): header 104, UTC 106-124, stats 128-180, featured
186-431 (245), standar 437-599/605-767 (162), bottom 771-949,
footer 954. Konten dari data.json. Ilustrasi pre-rasterised PNG
di raster/ (SVG sumber di assets/). Font vendored di
fonts/ (Noto, OFL).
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
    # Fall back to the committed render, byte-identical to the drawn output
    # (md5 vA12 1d28150db1b20e7f0d9dd87a7e00dc28).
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
SANS_ITALIC = lambda s: F("NotoSans-Italic.ttf", s)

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
EYEBROW = DATA["eyebrow"]
STATS = [(n, lab, no) for n, lab, no in DATA["stats"]]
# vA11: n12 = Plateau (badge merah); n13 = heatwave (badge merah);
# n14 = Meta (badge navy). Badge #13/#14 baru di vA11 (diwarisi vA12).
_COL = {1: RED, 2: NAVY, 3: RED, 4: TEAL, 5: NAVY, 6: GREEN, 7: RED,
        8: TEAL, 9: RED, 10: TEAL, 11: NAVY, 12: RED, 13: RED, 14: NAVY}
_SCENE = {1: "featured-1", 2: "featured-2", 3: "featured-3", 4: "featured-4",
          5: "std-5", 6: "std-6", 7: "std-7", 8: "std-8", 9: "std-9",
          10: "std-10", 11: "std-11", 12: "std-12", 13: "std-13", 14: "std-14"}
def _card(c):
    d = dict(c); d["col"] = _COL[c["n"]]; d["scene"] = _SCENE[c["n"]]; return d
FEATURED = [_card(c) for c in DATA["featured"]]
STANDARD = [_card(c) for c in DATA["standard"]]
ALSO_L = [tuple(x) for x in DATA["also_left"]]
ALSO_R = [tuple(x) for x in DATA["also_right"]]
DATE_CHECK = DATA["date_check"]
_STAT_LABEL_SPLIT = {
    "1": ("Tankers ablaze,", "Iran claims"),
    "5": ("Ladakh turnout,", "Congress win"),
    "10": ("Record December", "rain, Gyeongju"),
    "11": ("N. Cyprus voters,", "double polls"),
    "9": ("Killed in Fujian", "tunnel fire"),
    "6": ("Hours a day US", "stocks trade"),
}
# ---------- LABEL REGION: PENDEKKAN TAMPILAN BILA BARIS TAK MUAT ----------
# vA11 (diwarisi vA12): label region + sumber sebaris, SATU ATURAN untuk semua kartu
# (lihat cat_src_row): bila meluber dari lebar tersedia (w-20),
# pendekkan label dulu (pola sama: buang qualifier tengah), lalu
# sumber ke outlet pertama. Diukur vA10 (NotoSerif-Bold 11px):
# "M-EAST — STRAIT OF HORMUZ" (173,2px) + "AFP · TBS News" (71,3px) =
# 244,5px > 218px tersedia; "AFRICA — THE GAMBIA" + "IEC · Lonestar Post"
# = 220,7px > 218px. Dipendekkan HANYA di tampilan (data TIDAK diubah).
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
    """Baris region vA11 (diwarisi vA12): label kiri + sumber italic merah ujung kanan,
    SATU BARIS. SATU ATURAN tampilan untuk semua kartu (lebar tersedia
    w-20): coba berurutan (label penuh, sumber penuh) -> (label pendek,
    sumber penuh) -> (label pendek, sumber pertama) -> (label pendek-2,
    sumber pertama) -> (region saja, sumber pertama); pakai yang pertama
    muat; assert ada yang muat. Data TIDAK diubah."""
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

def draw_map_pins(d, img):
    """Pin peta vA12 — peta tampil (24,791) 300x158.
    Proyeksi vA11 (display_x = 174 + 0.8333*lon;
    display_y = 862.91 - 0.7996*lat). Pin 1-14 = semua cerita bergambar.
    Pin 13 = Roxby Downs/South Australia (136.9E/30.6S -> x 288.1,
    y 887.4) — vA12: pindah dari Ceduna (133.7E/32.1S), kota 46C yang
    terkonfirmasi Guardian; titik di daratan SA (77/81 piksel darat
    di 9x9), gap ke disc pin 14 (308,898) = 8,6px.
    Pin 14 = Sydney (151.2E/33.9S -> x 300.0, y 890.0): titik asli hanya
    ~15px dari pin 13 (lama) / ~22px dari pin 13 (baru), jadi disc
    digeser ke (308,898) + leader line.
    Cluster Hormuz (#1/#7) dan Gaza/Yerusalem/Siprus (#2/#3/#11)
    digeser + leader line 1px ke titik benar (titik r1,5 warna nomor
    yang sama); leader #2/#3 hampir sejajar tapi tidak bersilangan,
    leader #11 dirutekan dari bawah-kiri agar tidak menabrak #7/#12.
    #1 Hormuz 56.5E/26.5N; #7 Corsair = titik Hormuz sama.
    """
    # n, disc_cx, disc_cy, r, fs, outline, true_cx, true_cy (None = di posisi benar)
    pins = [
        (1, 221.1, 841.7, 8, 16, 2, None, None),      # Hormuz 56.5E/26.5N
        (2, 190.0, 825.0, 6, 12, 1, 202.8, 837.7),   # Gaza City 34.5E/31.5N
        (3, 208.0, 821.0, 6, 12, 1, 203.3, 837.5),   # Jerusalem 35.2E/31.8N
        (4, 160.2, 852.2, 8, 16, 2, None, None),      # Banjul 16.6W/13.4N
        (5, 238.7, 835.6, 6, 12, 1, None, None),      # Leh/Ladakh 77.6E/34.2N
        (6, 112.3, 830.4, 6, 12, 1, None, None),      # New York 74W/40.7N
        (7, 206.0, 854.0, 6, 12, 1, 221.1, 841.7),   # Corsair/Hormuz
        (8, 140.0, 824.0, 6, 12, 1, 152.6, 832.7),   # Azores 25.7W/37.8N
        (9, 273.9, 841.1, 8, 16, 2, None, None),      # Ningde/Fujian 119.9E/27.3N
        (10, 292.0, 824.0, 7, 14, 2, 281.7, 834.3),  # Gyeongju 129.2E/35.8N
        (11, 194.0, 868.0, 7, 14, 2, 201.8, 834.8),  # Nicosia 33.4E/35.2N
        (12, 181.4, 855.0, 7, 14, 2, None, None),     # Jos/Plateau 8.9E/9.9N
        (13, 288.1, 887.4, 7, 14, 2, None, None),     # Roxby Downs 136.9E/30.6S
        (14, 308.0, 898.0, 7, 14, 2, 300.0, 890.0),  # Sydney 151.2E/33.9S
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
    # vA12: 4 kartu featured sebaris (238x245). Scene 634x234
    # -> resize (238,87). Banner angka mini = chip overlay navy/teks emas
    # di bawah ilustrasi: chip di (x+8, y+65)-(.., y+85), di tepi bawah
    # scene (scene berakhir y+87); number circle (berakhir y+34) &
    # badge pill (y+10..30) tetap di atas.
    # Baris region y+93: label kiri + sumber italic merah kanan, SATU
    # BARIS. WHY label y+207 / teks y+221 (h 245); deck 10px TEPAT
    # 3 BARIS (vA12, cara (a): 1 kalimat narasi tambahan dari Fakta —
    # mengisi gap ~29px antara deck 2 baris dan WHY yang dicatat QA
    # vA10/vA11; deck 3 baris berakhir ~y+194, gap ke WHY tinggal ~13px).
    # WHY tetap 1 baris. Posisi WHY absolut supaya konsisten.
    d.rounded_rectangle([x, y, x + w, y + h], radius=6, fill="white", outline=(200, 190, 170), width=1)
    scene = Image.open(os.path.join(RASTER, f"{c['scene']}.png")).resize((w, 87))
    img.paste(scene, (x, y))
    d.ellipse([x + 8, y + 8, x + 34, y + 34], fill=_NUMCOL[c["n"] - 1], outline="white", width=2)
    draw_centered_digit(d, x + 21, y + 21, str(c["n"]), SANS_BOLD(15), "white")
    bw = int(d.textlength(c["badge"], font=SERIF_BOLD(10))) + 16
    d.rounded_rectangle([x + w - bw - 12, y + 10, x + w - 12, y + 30], radius=10, fill=NAVY, outline="white", width=1)
    d.text((x + w - bw - 4, y + 14), c["badge"], font=SERIF_BOLD(10), fill="white")
    _bw = int(d.textlength(c["banner"], font=SERIF_BOLD(11))) + 16
    d.rounded_rectangle([x + 8, y + 65, x + 8 + _bw, y + 85], radius=4, fill=NAVY, outline="white", width=1)
    d.text((x + 16, y + 69), c["banner"], font=SERIF_BOLD(11), fill=(255, 215, 106))
    ty = y + 93
    cat_src_row(d, x, ty, w, c["cat"], c["src"], SERIF_BOLD(11), c["col"]); ty += 18
    assert len(c["title"]) <= 40, f"featured headline >40 chars: {c['title']}"
    hl = wrap(d, c["title"].replace("\n", " "), SERIF_BOLD(18), w - 20)
    assert len(hl) <= 2, f"featured headline >2 lines: {c['title']}"
    for ln in hl: d.text((x + 10, ty), ln, font=SERIF_BOLD(18), fill=INK); ty += 22
    dk = wrap(d, c["deck"].replace("\n", " "), SANS(10), w - 20)
    assert len(dk) == 3, f"featured deck must be exactly 3 lines (vA12 gap fill): {c['n']} got {len(dk)}"
    for ln in dk: d.text((x + 10, ty), ln, font=SANS(10), fill=DARKGREY); ty += 13
    # WHY 1 baris: label + garis merah y+207, teks WHY 1 baris y+221.
    # Posisi absolut supaya konsisten walau deck 1 baris. Sumber SUDAH
    # di baris region, jadi baris WHY hanya label + teks.
    d.rectangle([x + 10, y + 207, x + 14, y + 232], fill=RED)
    d.text((x + 20, y + 207), "WHY IT MATTERS", font=SERIF_BOLD(10), fill=RED)
    wh = wrap(d, c["why"].replace("\n", " "), SANS(11), w - 26)
    assert len(wh) <= 1, f"WHY >1 line: {c['n']}"
    d.text((x + 20, y + 221), wh[0], font=SANS(11), fill=INK)

def card_standard(d, img, x, y, w, h, c):
    # vA11 (diwarisi vA12): kartu standar 192x162 (2 baris x 5, dulu 8x238x150).
    # Standar: raster 484x180 -> CENTER-CROP ke 484x146 (y17..163) ->
    # resize 192x58 (aspek 3,315 vs 3,310 — nyaris tanpa squash).
    # Baris region y+62: label kiri + sumber italic merah kanan, SATU
    # BARIS. Judul 16px 2 baris, deck hingga 3 baris LEBAR PENUH.
    d.rounded_rectangle([x, y, x + w, y + h], radius=6, fill="white", outline=(200, 190, 170), width=1)
    raw = Image.open(os.path.join(RASTER, f"{c['scene']}.png"))
    scene = raw.crop((0, 17, 484, 163)).resize((w, 58))
    img.paste(scene, (x, y))
    d.ellipse([x + 8, y + 8, x + 32, y + 32], fill=_NUMCOL[c["n"] - 1], outline="white", width=2)
    draw_centered_digit(d, x + 20, y + 20, str(c["n"]), SANS_BOLD(13), "white")
    bw = int(d.textlength(c["badge"], font=SERIF_BOLD(10))) + 14
    d.rounded_rectangle([x + w - bw - 12, y + 8, x + w - 12, y + 26], radius=9, fill=c["col"], outline="white", width=1)
    d.text((x + w - bw - 4, y + 11), c["badge"], font=SERIF_BOLD(10), fill="white")
    ty = y + 62
    cat_src_row(d, x, ty, w, c["cat"], c["src"], SERIF_BOLD(10), c["col"]); ty += 16
    assert len(c["title"]) <= 39, f"std headline >39 chars: {c['title']}"
    hl = wrap(d, c["title"].replace("\n", " "), SERIF_BOLD(16), w - 20)
    assert len(hl) <= 2, f"std headline >2 lines: {c['n']}"
    for ln in hl: d.text((x + 10, ty), ln, font=SERIF_BOLD(16), fill=INK); ty += 19
    dk = wrap(d, c["deck"].replace("\n", " "), SANS(10), w - 20)
    assert len(dk) <= 3, f"std deck >3 lines: {c['n']}"
    for ln in dk: d.text((x + 10, ty), ln, font=SANS(10), fill=DARKGREY); ty += 13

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
    # Eyebrow vA10: field `eyebrow` dari data, satu baris di atas judul
    # (menggantikan "THE WORLD IN ONE DAY" vA9). Diukur vs lebar navy
    # yang tersedia (x24 sampai kotak oranye - 8px): varian penuh 755px
    # > 715px tersedia -> pakai varian pendek 688px (assert mengunci).
    _eb_full = EYEBROW
    _eb_short = ("THE WORLD ON ONE PAGE \u2022 EVERY ITEM DATED SUNDAY 6 DECEMBER 2026 "
                 "\u2022 6 CONTINENTS, IN ANY TIME ZONE")
    _eb = _eb_full
    if d.textlength(_eb, font=SERIF_BOLD(12)) > _box_x0 - 8 - 24:
        _eb = _eb_short
    assert d.textlength(_eb, font=SERIF_BOLD(12)) <= _box_x0 - 8 - 24, \
        f"eyebrow overflow even short: {d.textlength(_eb, font=SERIF_BOLD(12)):.0f}px"
    d.text((24, 6), _eb, font=SERIF_BOLD(12), fill=ORANGE)
    _title_pre, _title_or = "Sunday ", "6 December 2026"
    assert TITLE == _title_pre + _title_or, f"title changed vs data.json: {TITLE!r}"
    d.text((24, 16), _title_pre, font=SERIF_BOLD(48), fill="white")
    d.text((24 + d.textlength(_title_pre, font=SERIF_BOLD(48)), 16),
           _title_or, font=SERIF_BOLD(48), fill=ORANGE)
    _tw = d.textlength(TICKER, font=SANS_BOLD(12))
    assert 24 + _tw <= _box_x0 - 8, f"ticker overflow into header box: {24 + _tw:.0f}px > {_box_x0 - 8}"
    d.text((24, 84), TICKER, font=SANS_BOLD(12), fill=(180, 195, 215))
    # UTC strip 106-124 (vA9: 18px, teks y110)
    d.rectangle([0, 106, W, 124], fill="white")
    d.text((24, 110), "THE DAY IN UTC —", font=SERIF_BOLD(11), fill=NAVY)
    uw = d.textlength(UTC, font=SANS(11))
    assert 150 + uw <= 1000, f"UTC strip overflow: {150 + uw:.0f}px"
    d.text((150, 110), UTC, font=SANS(11), fill=INK)
    # Stats 128-180 (vA9: 52px, dari 56px vA8 — angka 21px + label 2 baris
    # tetap; tinta: sup paling atas ~134 (pad 6), label baris 2 ~175 (pad 5).
    # Blok merah [24,128,124,180]; teks di-center BERDASARKAN TINTA (vA6).
    d.rounded_rectangle([24, 128, 124, 180], radius=4, fill=RED)
    def _redline(_y, _text, _font):
        _bb = d.textbbox((0, 0), _text, font=_font)
        _cx = (_bb[0] + _bb[2]) / 2
        d.text((74 - _cx, _y), _text, font=_font, fill="white")
    _redline(133, "SUNDAY", SERIF_BOLD(11))
    _redline(147, "IN NUMBERS", SERIF_BOLD(11))
    _redline(161, "story no. in colour", SANS(10))
    sx = 130
    for num, lab, no in STATS:
        d.rectangle([sx, 128, sx + 140, 180], outline=(200, 190, 170), width=1, fill="white")
        d.text((sx + 8, 129), num, font=SANS_BOLD(21), fill=NAVY)
        sup = SANS_BOLD(10)
        d.text((sx + 8 + d.textlength(num, font=SANS_BOLD(21)) + 4, 131), no, font=sup, fill=_NUMCOL[int(no) - 1])
        lines = _STAT_LABEL_SPLIT[no]
        assert " ".join(lines) == lab, f"stat label mismatch vs data.json: {lab}"
        yy = 154
        for ln in lines:
            d.text((sx + 8, yy), ln, font=SANS(10), fill=DARKGREY); yy += 11
        sx += 146
    assert sx - 146 + 140 == 1000, f"stats right edge must be x=1000, got {sx - 146 + 140}"
    # Featured vA12 (= vA11): 186-431 (245px), 4 kolom x 238 (gap 8)
    fx = [24, 270, 516, 762]; fw = 238
    for c, x in zip(FEATURED, fx):
        card_featured(d, img, x, 186, fw, 245, c)
    # Standard vA12 (= vA11): 437-599, 605-767 (162px, gap 6), 5 kolom; 2 baris x 5
    sw = 192; sx0 = [24, 220, 416, 612, 808]
    for i, c in enumerate(STANDARD):
        row, col = divmod(i, 5)
        card_standard(d, img, sx0[col], 437 + row * 168, sw, 162, c)
    # Bottom vA12 771-949: peta kiri (300x158 di y791), ALSO kanan (no 15-33)
    # dalam kontainer navy [330,791,1000,949]; judul ALSO DI LUAR kontainer.
    # Blok peta (judul y771 + peta 791-949) dan blok ALSO (judul y771 +
    # kontainer 791-949) SIMETRIS: sama-sama berakhir y949, footer y954.
    # ALSO vA12: TANPA disc nomor — nomor teks merah terang (255,120,110),
    # tag region ORANYE #FF8C00 (kontras 7,14:1 vs navy, lolos AA),
    # isi krem, sumber merah terang.
    d.text((24, 771), "WHERE IT HAPPENED — PINS 1–14", font=SERIF_BOLD(13), fill=NAVY)
    mp = Image.open(os.path.join(RASTER, "map.png")).resize((300, 158))
    img.paste(mp, (24, 791))
    draw_map_pins(d, img)
    d.rounded_rectangle([330, 791, 1000, 949], radius=6, fill=NAVY)
    d.text((330, 771), "ALSO ON SUNDAY 6 DECEMBER — 19 MORE", font=SERIF_BOLD(13), fill=NAVY)
    def also_col(items, x0, w, start_no):
        y = 800
        for k, (tag, txt, src) in enumerate(items):
            no = start_no + k
            # vA12: TANPA disc — nomor sebagai teks merah terang, lalu tag
            # region ORANYE bold, isi krem serif, sumber merah terang di
            # ujung kanan. Nomor 2 digit semua (lebar sama, 11px @10px
            # bold); gap nomor->tag 4px sehingga lebar tersedia untuk isi
            # SAMA PERSIS dengan vA11 (disc 12px + gap 3px = 15px).
            nw = d.textlength(str(no), font=SANS_BOLD(10))
            d.text((x0, y), str(no), font=SANS_BOLD(10), fill=(255, 120, 110))
            tx0 = x0 + nw + 4
            tw = d.textlength(tag + " ", font=SANS_BOLD(10))
            sw_ = d.textlength(src, font=SANS(10))
            avail = w - (nw + 4) - tw - sw_ - 2
            lines = wrap(d, txt, SERIF(10), avail)
            assert len(lines) == 1, f"ALSO item too long: {txt}"
            d.text((tx0, y), tag, font=SANS_BOLD(10), fill=ORANGE)
            d.text((tx0 + tw, y), txt, font=SERIF(10), fill=CREAM)
            d.text((x0 + w - sw_, y), src, font=SANS(10), fill=(255, 120, 110))
            y += 15
        assert x0 + w <= 992, f"ALSO column right edge must be <= x=992, got {x0 + w}"
        return y
    also_col(ALSO_L, 340, 312, 15); also_col(ALSO_R, 668, 324, 25)
    # Footer navy 954-1024: DATE CHECK 2 baris (11px) + all-dated + legenda
    # (vA9: legenda + SCHEDULED; fallback bila lebar >976: versi pendek).
    d.rectangle([0, 954, W, 1024], fill=NAVY)
    dc = wrap(d, "DATE CHECK — NOT 6 DEC, LEFT OUT:  " + DATE_CHECK, SERIF_BOLD(11), 976)
    assert len(dc) <= 2, f"DATE CHECK >2 lines: {len(dc)}"
    yy = 964
    for ln in dc:
        d.text((24, yy), ln, font=SERIF_BOLD(11), fill="white"); yy += 16
    _foot3 = ("All 33 items dated Sunday 6 December 2026.   "
              "CONFIRMED = several outlets · OFFICIAL = authority · "
              "REPORTED = one outlet · CLAIM = unverified claim")
    if d.textlength(_foot3, font=SANS(11)) > 976:
        _foot3 = ("All 33 dated Sun 6 Dec 2026.   "
                  "CONFIRMED = several outlets · OFFICIAL = authority · "
                  "REPORTED = one outlet · CLAIM = unverified")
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

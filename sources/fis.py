"""Fiş ailesini üretir: python fis.py ../fonts  →  fonts/ttf ve fonts/woff2 (2 font)

Termal fiş yazıcısı fontu. Harf iskeleti Modul ile ortaktır (glifler.py, genis.py); her harf Scale2x ile iki kat
çözünürlüğe çıkarılır ve satır satır basılmış nokta şeritleriyle çizilir: her satırın arasında ince bir beyaz çizgi
kalır, termal kafanın izi gibi. Eş genişliklidir (16 nokta), çünkü fiş yazıcıları sütunla çalışır.
  Fis        temiz baskı
  Fis Soluk  yıpranmış kafa, solan mürekkep: her harfin 4 solmuş biçimi vardır, calt yazarken bunları sırayla değiştirir
Solma sabit tohumla üretilir; her derleme bayt bayt aynı fontu verir. İç adlar ASCII'dir (Google Fonts kuralı); herkese
açık yazım "Fiş", "Fiş Soluk"."""
import os, sys, random
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram
from genis import full_set, MARKS
import build_pro as bp

FAMILY = 'Fis'      # proje adı (telif satırı)
VERSION = '1.000'   # Google Fonts en az 1.000 ister; herkese açık ad yalnızca "Fiş"
REPO = 'https://github.com/serkankosemek-maker/fis'
U = 64              # 1 termal nokta = 64 birim (Modul pikselinin yarısı; büyük harf 20 nokta = 1280)
GAP = 9             # nokta satırları arasındaki beyaz çizgi
CELL = 16           # eş genişlik: 16 nokta = 1024 birim
UPM = 2048
LINE_ASC, LINE_DESC = 1920, -640   # satır aralığı 1,25 em (Google Fonts en az 1,2 ister)
DESC = 'Fis: a monospaced thermal receipt typeface, printed dot row by dot row. Fis Soluk adds a worn print head and fading ink.'
STYLES = [('Fis', False), ('Fis Soluk', True)]
NALT = 4


def scale2x(rows):
    """Scale2x (EPX): her pikseli 2×2'ye böler, çaprazları yumuşatır."""
    h, w = len(rows), len(rows[0])
    P = lambda x, y: rows[y][x] if 0 <= x < w and 0 <= y < h else '.'
    out = [[''] * (2 * w) for _ in range(2 * h)]
    for y in range(h):
        for x in range(w):
            p = P(x, y); A, B, C, D = P(x, y - 1), P(x + 1, y), P(x - 1, y), P(x, y + 1)
            e0 = A if (C == A and C != D and A != B) else p
            e1 = B if (A == B and A != C and B != D) else p
            e2 = C if (D == C and D != B and C != A) else p
            e3 = D if (B == D and B != A and D != C) else p
            out[2 * y][2 * x], out[2 * y][2 * x + 1], out[2 * y + 1][2 * x], out[2 * y + 1][2 * x + 1] = e0, e1, e2, e3
    return [''.join(r) for r in out]


def dots(top, rows):
    """İki kat çözünürlükte (x, y) nokta kümesi ve genişlik."""
    r2 = scale2x(rows); t2 = top * 2; out = set()
    for j, r in enumerate(r2):
        for i, c in enumerate(r):
            if c == '#': out.add((i, t2 - j - 1))
    return out, len(r2[0])


def fade(px, seed):
    """Soluk baskı: yatay bir bantta noktalar seyrelir, bazen tek bir sütun hiç basılmaz (kirli kafa)."""
    rng = random.Random(seed); px = set(px)
    if not px: return px
    ys = sorted({y for _, y in px}); xs = sorted({x for x, _ in px})
    out = set()
    band_c = rng.choice(ys); band_h = rng.randint(3, 6); strength = rng.uniform(0.12, 0.28)
    streak = rng.choice(xs) if rng.random() < 0.35 else None
    for (x, y) in sorted(px):
        if streak is not None and x == streak: continue
        p = strength if abs(y - band_c) <= band_h // 2 else 0.04
        if rng.random() > p: out.add((x, y))
    return out


def draw(px, dx=0):
    """Her nokta satırını yatay şeritler olarak çiz; satır aralarında GAP kadar beyaz kalır."""
    pen = TTGlyphPen(None); rows = {}
    for (x, y) in px: rows.setdefault(y, []).append(x)
    for y in sorted(rows):
        xs = sorted(rows[y]); start = prev = xs[0]
        for x in xs[1:] + [None]:
            if x is not None and x == prev + 1: prev = x; continue
            x0, x1 = (start + dx) * U, (prev + 1 + dx) * U; y0, y1 = y * U + GAP // 2, (y + 1) * U - GAP // 2
            pen.moveTo((x0, y0)); pen.lineTo((x0, y1)); pen.lineTo((x1, y1)); pen.lineTo((x1, y0)); pen.closePath()
            if x is not None: start = prev = x
    return pen.glyph()


def build(family, faded, path):
    G, _ = full_set()
    order = ['.notdef', 'space']; cmap = {32: 'space', 0xA0: 'space'}; glyphs = {}; adv = {}; anchors = {}; alts = []
    p = TTGlyphPen(None)
    p.moveTo((128, 0)); p.lineTo((128, 1280)); p.lineTo((896, 1280)); p.lineTo((896, 0)); p.closePath()
    p.moveTo((256, 128)); p.lineTo((768, 128)); p.lineTo((768, 1152)); p.lineTo((256, 1152)); p.closePath()
    glyphs['.notdef'] = p.glyph(); adv['.notdef'] = CELL * U
    glyphs['space'] = TTGlyphPen(None).glyph(); adv['space'] = CELL * U
    names = {}
    for ch, (top, rows) in G.items():
        if ch in MARKS: continue
        name = bp.gname(ch); names[ch] = name; cmap[ord(ch)] = name
        if ch == '-': cmap[0x2010] = name; cmap[0x2011] = name
        px, w = dots(top, rows); cw = max(CELL, w + 2); dx = (cw - w) // 2
        variants = [name] + ([f'{name}.a{i}' for i in range(1, NALT)] if faded else [])
        if faded: alts.append(name)
        for i, n in enumerate(variants):
            pp = fade(px, f'{ch}-{i}') if faded else px
            glyphs[n] = draw(pp, dx); order.append(n); adv[n] = cw * U
            if ch.isalpha(): anchors[n] = (int((dx + w / 2) * U), (top * 2 + 2) * U)
    marks = []
    for ch, (top, rows) in MARKS.items():
        px, w = dots(top, rows); n = bp.gname(ch); names[ch] = n
        glyphs[n] = draw(px, 0); order.append(n); adv[n] = 0; cmap[ord(ch)] = n
        marks.append((n, ord(ch), top * 2, len(rows) * 2, w))

    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); fb.setupGlyf(glyphs)
    glyf = fb.font['glyf']; hm = {}
    for n in order:
        g = glyf[n]; g.recalcBounds(glyf); hm[n] = (adv[n], g.xMin if g.numberOfContours else 0)
    fb.setupHorizontalMetrics(hm)
    gl = [glyf[n] for n in order if glyf[n].numberOfContours]
    ymax, ymin = max(g.yMax for g in gl), min(g.yMin for g in gl)
    assert ymax <= LINE_ASC and ymin >= LINE_DESC, (ymax, ymin)
    fb.setupHorizontalHeader(ascent=LINE_ASC, descent=LINE_DESC, lineGap=0)
    ps = family.replace(' ', '') + '-Regular'
    fb.setupNameTable({'copyright': f'Copyright 2026 The {FAMILY} Project Authors ({REPO})',
                       'familyName': family, 'styleName': 'Regular', 'uniqueFontIdentifier': f'{VERSION};BKYP;{ps}',
                       'fullName': f'{family} Regular', 'version': f'Version {VERSION}', 'psName': ps,
                       'manufacturer': 'barkodyap.com', 'designer': 'Serkan KÖSEMEK', 'description': DESC,
                       'vendorURL': REPO, 'designerURL': 'https://barkodyap.com',
                       'licenseDescription': 'This Font Software is licensed under the SIL Open Font License, Version 1.1. '
                                             'This license is available with a FAQ at: https://openfontlicense.org',
                       'licenseInfoURL': 'https://openfontlicense.org'}, mac=False)
    fb.setupOS2(version=4, usWeightClass=400, usWidthClass=5, fsType=0, achVendID='BKYP', fsSelection=0x40 | 0x80,
                sTypoAscender=LINE_ASC, sTypoDescender=LINE_DESC, sTypoLineGap=0,
                usWinAscent=max(LINE_ASC, ymax), usWinDescent=max(-LINE_DESC, -ymin),
                sxHeight=14 * U, sCapHeight=20 * U, usDefaultChar=0, usBreakChar=32,
                panose={'bFamilyType': 2, 'bSerifStyle': 11, 'bWeight': 5, 'bProportion': 9, 'bContrast': 2, 'bStrokeVariation': 2,
                        'bArmStyle': 3, 'bLetterForm': 2, 'bMidline': 2, 'bXHeight': 4})
    fb.setupPost(isFixedPitch=1, underlinePosition=-4 * U, underlineThickness=2 * U)
    fb.setupHead(unitsPerEm=UPM, fontRevision=float(VERSION))
    prep = newTable('prep'); prep.program = ttProgram.Program()
    prep.program.fromAssembly(['PUSHW[ ]', '511', 'SCANCTRL[ ]', 'PUSHB[ ]', '4', 'SCANTYPE[ ]']); fb.font['prep'] = prep
    gasp = newTable('gasp'); gasp.version = 1; gasp.gaspRange = {0xFFFF: 0x000F}; fb.font['gasp'] = gasp

    mark_names = [m[0] for m in marks]
    TOP = [m for m in marks if m[1] not in (0x326, 0x327, 0x328)]
    fea = "languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n"
    fea += (f"table GDEF {{ GlyphClassDef [{' '.join(n for n in order if n not in mark_names and n != '.notdef')}], , "
            f"[{' '.join(mark_names)}], ; }} GDEF;\n")
    for (n, cp, top, nr, w) in marks:
        cx = int(w / 2 * U)
        if (n, cp, top, nr, w) in TOP: fea += f"markClass {n} <anchor {cx} {(top - nr) * U}> @TOP;\n"
        else: fea += f"markClass {n} <anchor {cx} {top * U}> @BOT;\n"
    fea += "feature mark {\n" + ''.join(f"  pos base {n} <anchor {ax} {ay}> mark @TOP <anchor {ax} 0> mark @BOT;\n"
                                        for n, (ax, ay) in anchors.items()) + "} mark;\n"
    # mkmk: üst üste iki üst aksan (örneğin Vietnamca dışı birleşimler); ikinci aksan birincinin üstüne
    fea += "feature mkmk {\n" + ''.join(f"  pos mark {n} <anchor {int(w / 2 * U)} {top * U + 2 * U}> mark @TOP;\n"
                                        for (n, cp, top, nr, w) in TOP) + "} mkmk;\n"
    fea += (f"lookup DOTLESS {{ sub {names['i']} by {names['ı']}; sub {names['j']} by {names['ȷ']}; }} DOTLESS;\n"
            f"feature ccmp {{ sub [{names['i']} {names['j']}]' lookup DOTLESS [{' '.join(m[0] for m in TOP)}]; }} ccmp;\n")
    if faded:
        A = [' '.join(f'{n}.a{i}' for n in alts) for i in range(1, NALT)]
        fea += f"@D = [{' '.join(alts)}];\n" + ''.join(f"@A{i} = [{A[i - 1]}];\n" for i in range(1, NALT))
        fea += "feature calt {\n  sub @D @D' by @A1;\n  sub @A1 @D' by @A2;\n  sub @A2 @D' by @A3;\n} calt;\n"
    addOpenTypeFeaturesFromString(fb.font, fea)
    os2 = fb.font['OS/2']; os2.recalcUnicodeRanges(fb.font); os2.recalcCodePageRanges(fb.font)
    os2.usFirstCharIndex = min(cmap); os2.usLastCharIndex = min(max(cmap), 0xFFFF)
    fb.font['head'].created = fb.font['head'].modified = 0x0000_0000_E3C2_5A80
    fb.save(path)
    f = TTFont(path, recalcTimestamp=False); f.flavor = 'woff2'; f.save(path.replace('/ttf/', '/woff2/').replace('.ttf', '.woff2'))
    return len(order)


if __name__ == '__main__':
    # feaLib tabloları kümelerin sırasına göre yerleştirir; sabit hash tohumu her derlemede bayt bayt aynı dosyayı verir
    if os.environ.get('PYTHONHASHSEED') != '0':
        os.environ['PYTHONHASHSEED'] = '0'; os.execv(sys.executable, [sys.executable] + sys.argv)
    out = sys.argv[1] if len(sys.argv) > 1 else '../fonts'
    os.makedirs(out + '/ttf', exist_ok=True); os.makedirs(out + '/woff2', exist_ok=True)
    for family, faded in STYLES:
        ps = family.replace(' ', '') + '-Regular'
        print(ps, build(family, faded, f'{out}/ttf/{ps}.ttf'), 'glif')

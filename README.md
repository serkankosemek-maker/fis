# Fiş

**A monospaced thermal receipt typeface.**

![Fiş](documentation/fis.png)

Fiş (Turkish for "receipt") is the type of the till roll: the supermarket receipt, the parking ticket, the card terminal slip. A thermal head prints dot row by dot row, so every letter is built from thin horizontal strips with a hairline of white between the rows. The letters share the skeleton of [Modul](https://github.com/serkankosemek-maker/modul), doubled in resolution with Scale2x so that curves and diagonals get finer steps.

![Fis and Fis Soluk](documentation/fis-family.png)

## Family

| Family | Print |
|---|---|
| **Fiş** (`Fis`) | clean print |
| **Fiş Soluk** (`Fis Soluk`) | a worn head and fading ink: every letter has four faded versions, and the `calt` feature changes them as you type, so no two neighbouring letters fade the same way |

The family names inside the fonts are ASCII (`Fis`, `Fis Soluk`); "Fiş" and "Soluk" ("faded") are the Turkish spellings used in the descriptions.

![Receipts](documentation/fis-text.png)

## Specs

- Monospaced, like a receipt printer: every character sits in a 16-dot cell (1024 units). A few very wide characters (Æ Œ Ĳ ¼ ½ ¾ © ® ™ ‰ — and a few others) take a slightly wider cell so that they stay legible.
- Cap height 20 dots, x-height 14 dots; 1 dot = 64 units of a 2048-unit em; default line height 1.25 em
- For receipts, tickets, price tags, menus and anything that should look printed by a till
- Latin: Turkish and all Western, Central and Eastern European alphabets (GF Latin Core), 361 characters plus 14 combining marks
- OpenType: `ccmp`, `mark`, `mkmk`; Fis Soluk also `calt` (four faded versions per letter)

## Building

The letters are defined pixel by pixel in Python (`sources/glifler.py`, `sources/genis.py`) and shared with Modul. `sources/fis.py` doubles them with Scale2x and draws the dot rows; the fading uses a fixed random seed, so every build gives byte-identical fonts.

```
cd sources
pip install -r requirements.txt
python fis.py ../fonts   # writes fonts/ttf and fonts/woff2
```

### UFO sources

`sources/ufo/` holds editable UFO sources for all 2 fonts, for font editors and for the Google Fonts toolchain. They are generated from the Python sources by `sources/ufo.py`, which runs the build and exports every font with its exact OpenType feature code (`features.fea`), so the two never drift apart. Built with fontmake or gftools, the UFOs give the same glyphs, metrics, features and shaping as the Python build.

```
cd sources
python ufo.py ../fonts          # rebuilds the fonts and regenerates the UFO sources
gftools builder config.yaml     # builds the fonts from the UFO sources (Google Fonts toolchain)
```

## License

Copyright 2026 The Fis Project Authors. This Font Software is licensed under the SIL Open Font License, Version 1.1 (see `OFL.txt`). The license is also available with a FAQ at https://openfontlicense.org

## Author

Serkan KÖSEMEK, Istanbul. More: [barkodyap.com/font](https://barkodyap.com/font)

---

**Türkçe:** Fiş, eş genişlikli bir termal fiş yazıcısı fontudur: harfler satır satır basılmış nokta şeritlerinden oluşur. Fiş temiz baskı, Fiş Soluk yıpranmış kafa ve solan mürekkeptir. Ücretsizdir; SIL Open Font License 1.1 ile kişisel ve ticari işlerde kullanılabilir, değiştirilebilir ve dağıtılabilir.

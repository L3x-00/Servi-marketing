"""Compone la hoja de personaje 3840x2160 a partir de las celdas renderizadas.

Uso (desde la raíz del repo):
  python blender/scripts/character_sheet_compose.py \
      --cells storage/qa/hoja-personaje/cells \
      --out storage/blender/characters/electricista/approval/character_sheet_final.png
"""
import argparse
import json
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 3840, 2160
MARGIN = 64

PAGE = (247, 244, 238)
INK = (32, 33, 34)
INK_SOFT = (92, 92, 90)
INK_FAINT = (146, 143, 136)
RULE = (214, 208, 197)
CARD = (255, 255, 255)
ACCENT = (222, 118, 60)

FONTS = r"C:\Windows\Fonts"
F_BOLD = os.path.join(FONTS, "segoeuib.ttf")
F_SEMI = os.path.join(FONTS, "seguisb.ttf")
F_REG = os.path.join(FONTS, "segoeui.ttf")
F_LIGHT = os.path.join(FONTS, "segoeuil.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def tracked(draw, xy, text, fnt, fill, tracking=0.0, anchor="la"):
    """Texto con espaciado entre letras."""
    if not tracking:
        draw.text(xy, text, font=fnt, fill=fill, anchor=anchor)
        return
    total = sum(draw.textlength(ch, font=fnt) + tracking for ch in text) - tracking
    x, y = xy
    if anchor[0] == "m":
        x -= total / 2.0
    elif anchor[0] == "r":
        x -= total
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill, anchor="l" + anchor[1])
        x += draw.textlength(ch, font=fnt) + tracking


def layout(rows):
    """Escala las filas para que todo entre en el lienzo."""
    top = 54
    header = 128
    footer = 62
    title_h = 50
    title_gap = 12
    row_gap = 26
    label_h = 40

    avail = H - top - header - footer - 24
    fixed_v = len(rows) * (title_h + title_gap) + (len(rows) - 1) * row_gap
    fixed_v += len(rows) * label_h
    avail_img = avail - fixed_v

    gapx = (20, 20, 16)

    def measure(scale):
        out = []
        for i, row in enumerate(rows):
            n = len(row["cells"])
            g = gapx[min(i, 2)]
            width = (W - 2 * MARGIN - (n - 1) * g) / n
            aspect = row["cells"][0]["w"] / row["cells"][0]["h"]
            out.append((width * scale, width * scale / aspect, g))
        return out

    scale = 1.0
    for _ in range(40):
        h_sum = sum(m[1] for m in measure(scale))
        if h_sum <= avail_img:
            if avail_img - h_sum < 4:
                break
        scale *= (avail_img / h_sum) ** 0.5 if h_sum > avail_img else 1.02
        if scale > 1.0:
            scale = 1.0
            break
    return top, header, footer, title_h, title_gap, row_gap, label_h, measure(scale)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cells", default=os.path.join(
        "storage", "qa", "hoja-personaje", "cells"))
    ap.add_argument("--out", default=os.path.join(
        "storage", "blender", "characters", "electricista", "approval",
        "character_sheet_final.png"))
    args = ap.parse_args()

    with open(os.path.join(args.cells, "cells.json"), encoding="utf-8") as fh:
        rows = json.load(fh)["rows"]

    top, header, footer, title_h, title_gap, row_gap, label_h, sizes = \
        layout(rows)

    img = Image.new("RGB", (W, H), PAGE)
    d = ImageDraw.Draw(img)

    # ---------------------------------------------------------------- cabecera
    f_title = font(F_BOLD, 62)
    f_sub = font(F_REG, 27)
    f_tag = font(F_SEMI, 21)

    tracked(d, (MARGIN, top + 4), "SERVI", f_title, INK, 3.0)
    w_servi = sum(d.textlength(c, font=f_title) + 3.0 for c in "SERVI") - 3.0
    tracked(d, (MARGIN + w_servi + 18, top + 12), "ELECTRICISTA",
            font(F_LIGHT, 58), ACCENT, 2.0)

    d.text((MARGIN, top + 82),
           "Hoja de personaje  ·  modelo 3D aprobado, veinte vistas reales",
           font=f_sub, fill=INK_SOFT)

    tracked(d, (W - MARGIN, top + 14), "HOJA DE PERSONAJE", f_tag, INK_FAINT,
            3.2, anchor="ra")
    tracked(d, (W - MARGIN, top + 46), "3840 × 2160  ·  EEVEE", f_tag,
            INK_FAINT, 3.2, anchor="ra")
    tracked(d, (W - MARGIN, top + 78), "SIN RETOQUE GENERATIVO", f_tag,
            INK_FAINT, 3.2, anchor="ra")

    y = top + header
    d.line([(MARGIN, y - 22), (W - MARGIN, y - 22)], fill=RULE, width=2)

    f_row = font(F_SEMI, 27)
    f_label = font(F_REG, 22)

    for i, row in enumerate(rows):
        w_cell, h_cell, gap = sizes[i]
        w_cell, h_cell = int(round(w_cell)), int(round(h_cell))

        tracked(d, (MARGIN, y), row["title"].upper(), f_row, INK, 2.6)
        tw = sum(d.textlength(ch, font=f_row) + 2.6 for ch in row["title"].upper()) - 2.6
        d.line([(MARGIN + tw + 24, y + 16), (W - MARGIN, y + 16)],
               fill=RULE, width=2)
        y += title_h + title_gap

        n = len(row["cells"])
        total_w = n * w_cell + (n - 1) * gap
        x = (W - total_w) / 2.0
        for cell in row["cells"]:
            src = Image.open(os.path.join(args.cells, cell["file"])).convert("RGB")
            src = src.resize((w_cell, h_cell), Image.LANCZOS)

            # sombra suave
            sh = Image.new("L", (w_cell + 40, h_cell + 40), 0)
            ImageDraw.Draw(sh).rounded_rectangle(
                (20, 20, 20 + w_cell, 20 + h_cell), radius=6, fill=70)
            sh = sh.filter(ImageFilter.GaussianBlur(9))
            img.paste((226, 220, 209), (int(x) - 20, int(y) - 16), sh)

            img.paste(src, (int(x), int(y)))
            d.rectangle([int(x) - 1, int(y) - 1, int(x) + w_cell,
                         int(y) + h_cell], outline=(224, 218, 207), width=2)

            label = cell["label"]
            lf = f_label
            while d.textlength(label, font=lf) > w_cell + gap - 6 and lf.size > 16:
                lf = font(F_REG, lf.size - 1)
            d.text((int(x) + w_cell / 2, int(y) + h_cell + 12), label,
                   font=lf, fill=INK_SOFT, anchor="ma")
            x += w_cell + gap

        y += h_cell + label_h
        if i < len(rows) - 1:
            y += row_gap

    # ------------------------------------------------------------------ pie
    fy = H - footer
    d.line([(MARGIN, fy - 6), (W - MARGIN, fy - 6)], fill=RULE, width=2)
    f_foot = font(F_REG, 20)
    d.text((MARGIN, fy + 12),
           "Servi · Junín, Argentina · documento interno de producción",
           font=f_foot, fill=INK_FAINT)
    d.text((W - MARGIN, fy + 12),
           "Renderizado desde Servi-Electricista-AnimKit.blend · "
           "personaje aprobado sin modificaciones",
           font=f_foot, fill=INK_FAINT, anchor="ra")

    img.save(args.out)
    print("@@SHEET_PNG@@", args.out, img.size)


main()

#!/usr/bin/env python3
"""Genera las 12 tarjetas OpenGraph 1200x630 PNG por ruta en /srv/renfe/public/img/og/."""
from __future__ import annotations

import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_OG_DIR = Path("/srv/renfe/public/img/og")
LOGO_CANDIDATES = [
    Path("/srv/renfe/public/img/logo/logo_192.png"),
    Path("/srv/renfe/public/img/logo/logo_large.png"),
    Path("/srv/renfe/public/img/logo/logo_movil_64.png"),
]

OG_SPECS = [
    ("home-c1", "c1", "CERCANÍAS LÍNEA C-1 · ELCHE", "Horarios Renfe Elche", "Elx Parc y Elx Carrús ↔ Alicante · Murcia", "Salidas en vivo · Tarifas oficiales · Clima y Avisos"),
    ("elche-alicante", "c1", "CERCANÍAS C-1 · DIRECTO", "Tren Elche → Alicante", "Elx Parc y Elx Carrús → Alacant Terminal", "~33 min directos · Salto 3 Zonas: 2,70 €"),
    ("alicante-elche", "c1", "CERCANÍAS C-1 · REGRESOS", "Tren Alicante → Elche", "Alacant Terminal → Elx Parc y Elx Carrús", "Horarios de hoy · Avisos en vivo · Último tren"),
    ("elche-murcia", "c1", "CERCANÍAS C-1 · DIRECTO", "Tren Elche → Murcia", "Elx Parc y Elx Carrús → Murcia del Carmen", "~51 min directos · Salto 4 Zonas: 3,70 €"),
    ("murcia-elche", "c1", "CERCANÍAS C-1 · REGRESOS", "Tren Murcia → Elche", "Murcia del Carmen → Elx Carrús y Elx Parc", "Horarios actualizados · Paradas y puntualidad"),
    ("alta-velocidad", "av", "ALTA VELOCIDAD · LD · MD", "AVE, Avlo y Media Distancia", "Estaciones Elche AV (Matola), Elx Parc y Carrús", "Madrid · València · Cartagena · Enlace Bus R4"),
    ("ave-elche-madrid", "av", "ALTA VELOCIDAD DIRECTA", "AVE y Avlo Elche ↔ Madrid", "Elche AV (Matola) → Chamartín y Atocha", "Viaje en ~2 h 15 min · Hora recomendada Bus R4"),
    ("tren-elche-valencia", "md", "CORREDOR MEDITERRÁNEO", "Tren Elche ↔ València", "Salidas urbanas desde Elx Parc y Elx Carrús", "Intercity y Regional MD → Xàtiva y València"),
    ("tren-elche-cartagena", "md", "MEDIA DISTANCIA E INTERCITY", "Tren Elche ↔ Cartagena", "Directo desde Elx Parc y Elx Carrús", "Balsicas-Mar Menor · Torre-Pacheco · Cartagena"),
    ("tren-elche-aeropuerto", "c1", "GUÍA INTERMODAL AEROPUERTO", "Elche ↔ Aeropuerto ALC", "Bus directo R10/R11 y Tren C-1 + Lanzadera C-6", "Comparativa real · Tiempos · Salidas de hoy"),
    ("ave-elche-albacete-cuenca", "av", "ALTA VELOCIDAD · LA MANCHA", "AVE Elche ↔ Albacete y Cuenca", "Directos sin transbordo desde Elche AV (Matola)", "Albacete ~52 min · Cuenca ~1 h 25 min · Bus R4"),
    ("tren-elche-orihuela", "md", "HORARIO UNIFICADO C-1 + MD", "Tren Elche ↔ Orihuela", "Elx Parc y Elx Carrús ↔ Orihuela Miguel Hdez.", "~29 min directos · C-1 (2,70 €), MD e Intercity"),
    ("pantalla", "av", "TELEINDICADOR EN VIVO · MODO TV", "Pantalla Salidas Elche", "Elx Parc · Elx Carrús · Elche AV (Matola)", "Panel Kiosco a pantalla completa · Puntualidad y QR"),
]

PALETTES = {
    "c1": ((15, 23, 42), (136, 19, 55), (225, 29, 72), (251, 113, 133)),
    "av": ((6, 21, 49), (11, 59, 122), (2, 132, 199), (56, 189, 248)),
    "md": ((10, 31, 46), (6, 95, 70), (5, 150, 105), (52, 211, 153)),
}


def _font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    names = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]
        if bold else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]
    )
    for p in names:
        if os.path.isfile(p):
            return ImageFont.truetype(p, size=size)
    return ImageFont.load_default()


def _make_gradient(w: int, h: int, c1: tuple, c2: tuple, c3: tuple) -> Image.Image:
    base = Image.new("RGB", (240, 126))
    px = base.load()
    for x in range(240):
        for y in range(126):
            t = (x / 239.0) * 0.68 + (y / 125.0) * 0.32
            if t < 0.55:
                u = t / 0.55
                r = int(c1[0] + (c2[0] - c1[0]) * u)
                g = int(c1[1] + (c2[1] - c1[1]) * u)
                b = int(c1[2] + (c2[2] - c1[2]) * u)
            else:
                u = (t - 0.55) / 0.45
                r = int(c2[0] + (c3[0] - c2[0]) * u)
                g = int(c2[1] + (c3[1] - c2[1]) * u)
                b = int(c2[2] + (c3[2] - c2[2]) * u)
            px[x, y] = (r, g, b)
    return base.resize((w, h), Image.Resampling.BICUBIC).convert("RGBA")


def build_og_cards(out_dir: Path | None = None) -> int:
    target_dir = (out_dir / "img" / "og") if out_dir else OUT_OG_DIR
    target_dir.mkdir(parents=True, exist_ok=True)

    f_kicker = _font(23, bold=True)
    f_title = _font(62, bold=True)
    f_title_sm = _font(54, bold=True)
    f_sub = _font(32, bold=False)
    f_pill = _font(25, bold=True)
    f_brand = _font(26, bold=True)

    logo_img = None
    for lp in LOGO_CANDIDATES:
        if lp.exists():
            try:
                logo_img = Image.open(lp).convert("RGBA").resize((68, 68), Image.Resampling.LANCZOS)
                break
            except Exception:
                pass

    for slug, theme, kicker, title, subtitle, pill_txt in OG_SPECS:
        c1, c2, c3, accent = PALETTES[theme]
        img = _make_gradient(1200, 630, c1, c2, c3)
        overlay = Image.new("RGBA", (1200, 630), (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay)

        # Trama ferroviaria decorativa sutil
        for offset in range(-200, 1300, 90):
            d.line([(offset, 630), (offset + 340, 0)], fill=(255, 255, 255, 13), width=2)

        # Tarjeta central translucida
        d.rounded_rectangle([(56, 52), (1144, 578)], radius=30, fill=(9, 15, 29, 148), outline=(255, 255, 255, 48), width=2)
        d.rounded_rectangle([(56, 52), (1144, 62)], radius=5, fill=(*accent, 255))

        img = Image.alpha_composite(img, overlay)
        draw = ImageDraw.Draw(img)

        # Cabecera de marca
        x_brand = 98
        if logo_img is not None:
            img.paste(logo_img, (96, 92), logo_img)
            x_brand = 180
        draw.text((x_brand, 102), "Renfe Elche · Elche Se Mueve", font=f_brand, fill=(241, 245, 249, 255))
        draw.text((x_brand, 135), "renfe.elchesemueve.com", font=_font(20, bold=False), fill=(*accent, 255))

        # Etiqueta superior del corredor
        kw = draw.textlength(kicker, font=f_kicker)
        draw.rounded_rectangle([(96, 198), (96 + kw + 36, 244)], radius=23, fill=(*accent, 42), outline=(*accent, 190), width=2)
        draw.text((114, 208), kicker, font=f_kicker, fill=(*accent, 255))

        # Titulo principal y subtitulo
        t_font = f_title_sm if len(title) > 24 else f_title
        draw.text((96, 272), title, font=t_font, fill=(255, 255, 255, 255))
        draw.text((96, 360), subtitle, font=f_sub, fill=(226, 232, 240, 255))

        # Linea de estacion —●————●—
        draw.line([(98, 434), (1100, 434)], fill=(255, 255, 255, 45), width=3)
        for cx in (110, 420, 740, 1086):
            draw.ellipse([(cx - 7, 427), (cx + 7, 441)], fill=(*accent, 255))

        # Pildora inferior de datos clave
        pw = draw.textlength(pill_txt, font=f_pill)
        draw.rounded_rectangle([(96, 474), (min(1104, 96 + pw + 44), 532)], radius=16, fill=(255, 255, 255, 26), outline=(255, 255, 255, 70), width=1)
        draw.text((118, 488), pill_txt, font=f_pill, fill=(255, 255, 255, 255))

        out_file = target_dir / f"{slug}.png"
        tmp = out_file.with_suffix(".png.tmp")
        img.convert("RGB").save(tmp, format="PNG", optimize=True)
        os.replace(tmp, out_file)
        os.chmod(out_file, 0o644)

    return len(OG_SPECS)


if __name__ == "__main__":
    n = build_og_cards()
    print(f"OK: {n} tarjetas OpenGraph 1200x630 generadas en {OUT_OG_DIR}")

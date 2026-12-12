"""Plantillas de historia con hueco para foto (1080x1920).
Por cada diseño genera:
  marcos/NN_nombre_hueco.png  -> PNG con el hueco transparente (la foto va detrás)
  marcos/NN_nombre_vista.jpg  -> vista previa con el hueco gris y "Tu foto"
Uso: python3 marcos.py
"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
from generar import torn_paper, star, ink_text, noise2d, story_bg, paste_c, sticker, F_CAPS, F_CURS, D

OUT = os.path.join(D, 'marcos')
W, H = 1080, 1920
SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'


def shade(height, mask, dark, mid, light, spec_pow=30, spec_amt=150, light_dir=(-.5, -.6, .62), seed=0, foil=.05):
    gy, gx = np.gradient(height)
    nz = np.ones_like(height)
    n = np.sqrt(gx ** 2 + gy ** 2 + 1)
    nx, ny, nz = -gx / n, -gy / n, nz / n
    L = np.array(light_dir); L = L / np.linalg.norm(L)
    diff = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    Hh = L + np.array([0, 0, 1]); Hh /= np.linalg.norm(Hh)
    spec = np.clip(nx * Hh[0] + ny * Hh[1] + nz * Hh[2], 0, 1) ** spec_pow
    t = np.clip(diff + noise2d(*height.shape, ((2, 1), (.8, .6)), seed) * foil, 0, 1)
    dark, mid, light = map(np.array, (dark, mid, light))
    rgb = np.where(t[..., None] < .55, dark + (mid - dark) * (t[..., None] / .55),
                   mid + (light - mid) * ((t[..., None] - .55) / .45))
    rgb = rgb + spec[..., None] * spec_amt
    return np.dstack([np.clip(rgb, 0, 255), mask * 255]).astype(np.uint8)


GOLD = ((112, 76, 20), (200, 154, 52), (250, 228, 150))


def drop_shadow(im, blur=14, off=(10, 16), op=.35):
    p = blur * 3 + max(abs(off[0]), abs(off[1]))
    big = Image.new('RGBA', (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0)); big.alpha_composite(im, (p, p)); im = big
    a = np.asarray(im.split()[-1], float) / 255
    sh = ndi.gaussian_filter(a, blur) * op
    sh = np.roll(np.roll(sh, off[1], 0), off[0], 1)
    s = np.zeros((*a.shape, 4), np.uint8); s[..., :3] = (45, 32, 20); s[..., 3] = (sh * 255).astype(np.uint8)
    out = Image.fromarray(s, 'RGBA'); out.alpha_composite(im); return out


def washi(w, h, color, seed, alpha=.78):
    r = np.random.default_rng(seed)
    a = np.ones((h, w))
    for side in (0, 1):  # puntas dentadas
        teeth = (np.abs(ndi.gaussian_filter1d(r.normal(0, 1, h), 1.2)) * 7 + 3).astype(int)
        for y, t in enumerate(teeth):
            if side == 0: a[y, :t] = 0
            else: a[y, w - t:] = 0
    tex = noise2d(h, w, ((6, 1), (1.5, .5)), seed) * 6
    stripes = (np.sin(np.arange(w) / 5.0) > .55)[None, :] * 10
    rgb = np.array(color)[None, None] + tex[..., None] + stripes[..., None]
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a * alpha * 255]).astype(np.uint8), 'RGBA')


def placeholder(size, label='Tu foto'):
    im = Image.new('RGBA', size, (222, 220, 216, 255))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(SERIF, int(min(size) * .085))
    tw = d.textlength(label, font=f)
    d.text(((size[0] - tw) / 2, size[1] / 2 - f.size * .6), label, font=f, fill=(30, 30, 30))
    return im


def finish(name, layers_fn):
    """layers_fn(foto_layer) -> imagen final. Se llama dos veces: con hueco transparente y con placeholder."""
    hole = layers_fn(None)
    hole.save(os.path.join(OUT, f'{name}_hueco.png'))
    prev = layers_fn('placeholder')
    prev.convert('RGB').save(os.path.join(OUT, f'{name}_vista.jpg'), quality=93)
    print(name)


# ------------------------------------------------------------- 1. POLAROID
def polaroid(mode):
    bg = story_bg(21)
    PW, PH, M, PB = 700, 900, 38, 238
    win = (M, M, PW - M, PW - M)                     # ventana cuadrada
    # papel de la polaroid
    tex = noise2d(PH, PW, ((20, .6), (3, .6), (1, .4)), 5)
    rgb = np.clip(np.array([250, 248, 242])[None, None] + tex[..., None] * 2.2, 0, 255)
    card = Image.fromarray(np.dstack([rgb, np.full((PH, PW), 255)]).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(card)
    # ventana: hueco o placeholder
    wx0, wy0, wx1, wy1 = win
    if mode:
        card.paste(placeholder((wx1 - wx0, wy1 - wy0)), (wx0, wy0))
    else:
        a = np.asarray(card.split()[-1]).copy(); a[wy0:wy1, wx0:wx1] = 0; card.putalpha(Image.fromarray(a))
    d.rectangle(win, outline=(205, 200, 190), width=2)
    t1 = ink_text('mi foto favorita', F_CURS, 46, 1)
    t2 = ink_text('del año', F_CURS, 46, 1)
    card.alpha_composite(t1, (int(PW / 2 - t1.width / 2), PW - M + 14))
    card.alpha_composite(t2, (int(PW / 2 - t2.width / 2), PW - M + 104))
    card = card.rotate(-4, expand=True, resample=Image.BICUBIC)
    card = drop_shadow(card)
    paste_c(bg, card, 540, 900)
    # cinta washi y estrellas
    paste_c(bg, washi(230, 62, (241, 170, 190), 3).rotate(28, expand=True, resample=Image.BICUBIC), 245, 505)
    paste_c(bg, washi(230, 62, (226, 210, 180), 4).rotate(-32, expand=True, resample=Image.BICUBIC), 850, 470)
    paste_c(bg, star(150, 7, 10), 885, 1345)
    paste_c(bg, star(105, 8, -12), 175, 1395)
    lab = sticker('MI 2026', 'en una foto', 300, ['tr'], caps_size=78, curs_size=60)
    lab.thumbnail((560, 400)); paste_c(bg, lab, 540, 1640)
    return bg


# --------------------------------------------------------- 2. MARCO DE MUSEO
def museo(mode):
    # pared con papel tapiz de rayas suaves y luz de reflector
    yy, xx = np.mgrid[0:H, 0:W]
    stripes = (np.sin(xx / 18.0) * .5 + .5) * 5
    n = noise2d(H // 2, W // 2, ((20, 1), (3, .5)), 31)
    n = np.asarray(Image.fromarray(((n - n.min()) / (n.max() - n.min()) * 255).astype(np.uint8)).resize((W, H)), float) / 255
    base = np.array([226, 214, 196], float)
    light = np.exp(-(((xx - 540) / 520) ** 2 + ((yy - 760) / 760) ** 2)) * 26
    rgb = base[None, None] + stripes[..., None] - 4 + (n[..., None] - .5) * 8 + light[..., None]
    rgb *= (1 - .10 * ((yy / H) ** 2))[..., None]
    bg = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.full((H, W), 255)]).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(bg)
    # clavo y alambre
    d.line([(540, 300), (310, 470)], fill=(60, 50, 40), width=3)
    d.line([(540, 300), (770, 470)], fill=(60, 50, 40), width=3)
    d.ellipse((530, 290, 550, 310), fill=(90, 80, 70), outline=(40, 35, 30), width=2)
    # marco dorado tallado
    FW, FH, B = 760, 960, 84
    x0, y0 = (W - FW) // 2, 450
    m = np.zeros((FH, FW), bool); m[:, :] = True
    inner = np.zeros_like(m); inner[B:FH - B, B:FW - B] = True
    m &= ~inner
    yy2, xx2 = np.mgrid[0:FH, 0:FW]
    dist = np.minimum.reduce([xx2, yy2, FW - 1 - xx2, FH - 1 - yy2]).astype(float)   # distancia al borde exterior
    t = np.clip(dist / B, 0, 1)
    prof = (np.sin(t * math.pi) * 22 + np.sin(t * math.pi * 3.0) * 6 + np.maximum(0, np.sin(t * math.pi * 7)) * 3)
    # ornamento: cuentas en el borde interior
    bead = (np.sin(xx2 / 9.0) * np.sin(yy2 / 9.0)) * 2.5 * ((t > .78) & (t < .92))
    hgt = ndi.gaussian_filter(prof + bead, 1.0)
    frame = Image.fromarray(shade(hgt, m.astype(float), *GOLD, spec_pow=26, spec_amt=120, seed=4, foil=.07), 'RGBA')
    # labio interior oscuro
    fd = ImageDraw.Draw(frame)
    fd.rectangle((B - 6, B - 6, FW - B + 5, FH - B + 5), outline=(70, 48, 14), width=6)
    if mode:
        frame.paste(placeholder((FW - 2 * B, FH - 2 * B)), (B, B))
    frame = drop_shadow(frame, blur=18, off=(10, 22), op=.45)
    bg.alpha_composite(frame, (x0 - 0, y0))
    if not mode:  # el hueco transparente atraviesa todo
        a = np.asarray(bg.split()[-1]).copy(); a[y0 + B:y0 + FH - B, x0 + B:x0 + FW - B] = 0; bg.putalpha(Image.fromarray(a))
    # placa de latón
    PW_, PH_ = 430, 120
    hp = np.zeros((PH_, PW_)); yy3, xx3 = np.mgrid[0:PH_, 0:PW_]
    dd = np.minimum.reduce([xx3, yy3, PW_ - 1 - xx3, PH_ - 1 - yy3]).astype(float)
    hp = np.clip(dd / 8, 0, 1) * 6
    plate = Image.fromarray(shade(ndi.gaussian_filter(hp, 1), np.ones((PH_, PW_)), (120, 92, 40), (196, 160, 86), (244, 222, 160), spec_amt=60, seed=9, foil=.04), 'RGBA')
    pd = ImageDraw.Draw(plate)
    f1 = ImageFont.truetype(SERIF.replace('Serif.ttf', 'Serif-Bold.ttf'), 30)
    f2 = ImageFont.truetype(SERIF, 21)
    for txt, f, y in (('OBRA MAESTRA', f1, 26), ('Técnica: pura vibra · 2026', f2, 72)):
        tw = pd.textlength(txt, font=f); pd.text(((PW_ - tw) / 2, y), txt, font=f, fill=(58, 40, 14))
    for cx in (16, PW_ - 16):
        for cy in (16, PH_ - 16): pd.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=(150, 116, 52), outline=(90, 66, 24))
    plate = drop_shadow(plate, blur=6, off=(4, 7), op=.35)
    paste_c(bg, plate, 540, y0 + FH + 110)
    return bg


# ------------------------------------------------------- 3. TIRA DE CABINA
def cabina(mode):
    bg = story_bg(44)
    SW, SH, M, G = 470, 1470, 34, 26
    ph = (SH - 2 * M - 2 * G - 120) // 3
    tex = noise2d(SH, SW, ((20, .6), (3, .6), (1, .4)), 12)
    rgb = np.clip(np.array([251, 249, 244])[None, None] + tex[..., None] * 2, 0, 255)
    strip = Image.fromarray(np.dstack([rgb, np.full((SH, SW), 255)]).astype(np.uint8), 'RGBA')
    a = np.asarray(strip.split()[-1]).copy()
    wins = [(M, M + i * (ph + G), SW - M, M + i * (ph + G) + ph) for i in range(3)]
    for (x0, y0, x1, y1) in wins:
        if mode: strip.paste(placeholder((x1 - x0, y1 - y0)), (x0, y0))
        else: a[y0:y1, x0:x1] = 0
    if not mode: strip.putalpha(Image.fromarray(a))
    d = ImageDraw.Draw(strip)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 24)
    t = '· DIC 2026 ·  ♥  ·  Nº 024 ·'
    tw = d.textlength(t, font=f); d.text(((SW - tw) / 2, SH - 82), t, font=f, fill=(150, 60, 90))
    strip = strip.rotate(3, expand=True, resample=Image.BICUBIC)
    strip = drop_shadow(strip, blur=14, off=(10, 16), op=.33)
    paste_c(bg, strip, 610, 860)
    paste_c(bg, washi(240, 64, (241, 170, 190), 21).rotate(-6, expand=True, resample=Image.BICUBIC), 610, 150)
    lab = sticker('MI DICIEMBRE', 'en fotos', 777, ['tr', 'bl', 'bc'])
    lab.thumbnail((540, 400)); lab = lab.rotate(6, expand=True, resample=Image.BICUBIC)
    paste_c(bg, lab, 290, 1730)
    paste_c(bg, star(140, 15, 8), 930, 1640)
    paste_c(bg, star(95, 16, -20), 230, 380)
    return bg


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    finish('01_polaroid_foto_del_ano', polaroid)
    finish('02_marco_museo_obra_maestra', museo)
    finish('03_tira_cabina_diciembre', cabina)

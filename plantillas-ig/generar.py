"""Genera stickers PNG (fondo transparente) estilo papel rasgado + letra a mano + estrellas doradas,
y una vista previa de historia 1080x1920 para cada uno.

Uso: python3 generar.py
Salida: stickers/*.png  y  historias/*.png
"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as ndi

D = os.path.dirname(os.path.abspath(__file__))
F_CAPS = os.path.join(D, 'fonts', 'shadows-into-light-two.ttf')
F_CURS = os.path.join(D, 'fonts', 'homemade-apple.ttf')
INK = (38, 33, 30)
rng = np.random.default_rng(11)


def noise2d(h, w, scales=((60, 1.0), (18, .5), (5, .25), (1.5, .15)), seed=0):
    r = np.random.default_rng(seed)
    out = np.zeros((h, w))
    for s, a in scales:
        out += ndi.gaussian_filter(r.normal(0, 1, (h, w)), s) * a * s ** .5
    out -= out.mean(); out /= (out.std() + 1e-6)
    return out


def edge1d(n, amp, seed):
    """Borde rasgado: caminata aleatoria suavizada + dientes finos."""
    r = np.random.default_rng(seed)
    walk = np.cumsum(r.normal(0, 1, n)); walk -= np.linspace(walk[0], walk[-1], n)
    walk = ndi.gaussian_filter1d(walk, 18); walk /= (np.abs(walk).max() + 1e-6)
    fine = ndi.gaussian_filter1d(r.normal(0, 1, n), 2.2); fine /= (np.abs(fine).max() + 1e-6)
    return walk * amp + fine * amp * .35


def torn_paper(w, h, seed):
    """Devuelve RGBA de un recorte de papel acuarela con orilla rasgada y fibras blancas."""
    pad = 40
    W, H = w + pad * 2, h + pad * 2
    yy, xx = np.mgrid[0:H, 0:W]
    top = pad + edge1d(W, 16, seed) + np.linspace(rng.uniform(-10, 10), rng.uniform(-10, 10), W)
    bot = pad + h + edge1d(W, 16, seed + 1) + np.linspace(rng.uniform(-10, 10), rng.uniform(-10, 10), W)
    lef = pad + edge1d(H, 10, seed + 2)
    rig = pad + w + edge1d(H, 10, seed + 3)
    inside = (yy > top[None, :]) & (yy < bot[None, :]) & (xx > lef[:, None]) & (xx < rig[:, None])
    # orilla fibrosa: banda irregular más blanca alrededor del corte
    n = noise2d(H, W, ((3, 1), (1, .6)), seed + 4)
    dist_out = ndi.distance_transform_edt(~inside)
    fiber = (~inside) & (dist_out < 5 + 4 * (n + 1.2))
    fiber &= ndi.binary_opening(fiber, iterations=1) | (dist_out < 2.5)
    dist_in = ndi.distance_transform_edt(inside)
    alpha = np.clip((inside | fiber).astype(float), 0, 1)
    alpha = ndi.gaussian_filter(alpha, .7)
    # textura de papel
    tex = noise2d(H, W, ((40, .6), (8, .8), (2.5, .8), (1, .5)), seed + 5)
    base = np.array([238, 235, 228], float)
    rgb = base[None, None, :] + tex[..., None] * 6.5
    # relieve tipo acuarela (luz desde arriba izquierda)
    relief = noise2d(H, W, ((4, 1), (1.6, .7)), seed + 6)
    gy, gx = np.gradient(ndi.gaussian_filter(relief, 1.2))
    rgb += (-(gx + gy) * 20)[..., None]
    # zona del corte: más blanca y suave
    edge_w = np.clip(1 - dist_in / 9, 0, 1) * inside
    rgb = rgb * (1 - edge_w[..., None] * .55) + np.array([250, 249, 245]) * edge_w[..., None] * .55
    rgb[fiber] = np.array([251, 250, 247]) + tex[fiber][:, None] * 3
    # sombra suave hacia abajo
    sh = ndi.gaussian_filter(alpha, 6)
    sh = np.roll(np.roll(sh, 7, 0), 3, 1) * .28
    a = np.clip(alpha + sh * (1 - alpha), 0, 1)
    col = np.where(alpha[..., None] > 0, rgb, 0)
    col = col * alpha[..., None] + np.array([40, 30, 20]) * (1 - alpha[..., None])
    out = np.dstack([np.clip(col, 0, 255), a * 255]).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


def star(size, seed, rot=0):
    """Estrella dorada abombada (tipo sticker metálico)."""
    S = size * 3
    img = Image.new('L', (S, S), 0); d = ImageDraw.Draw(img)
    pts = []
    for i in range(10):
        r = S * .46 if i % 2 == 0 else S * .21
        a = -math.pi / 2 + i * math.pi / 5 + math.radians(rot)
        pts.append((S / 2 + r * math.cos(a), S / 2 + r * math.sin(a)))
    d.polygon(pts, fill=255)
    m = ndi.gaussian_filter(np.asarray(img, float) / 255, S * .012) > .5   # puntas ligeramente redondeadas
    dist = ndi.distance_transform_edt(m)
    hmax = dist.max()
    hgt = np.sqrt(np.clip(dist / hmax, 0, 1)) * hmax * .9
    hgt = ndi.gaussian_filter(hgt, S * .006)
    gy, gx = np.gradient(hgt)
    nz = np.ones_like(hgt) * 1.2
    nrm = np.sqrt(gx ** 2 + gy ** 2 + nz ** 2)
    nx, ny, nz = -gx / nrm, -gy / nrm, nz / nrm
    L = np.array([-.5, -.6, .62]); L /= np.linalg.norm(L)
    diff = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    Hh = L + np.array([0, 0, 1]); Hh /= np.linalg.norm(Hh)
    spec = np.clip(nx * Hh[0] + ny * Hh[1] + nz * Hh[2], 0, 1) ** 40
    foil = noise2d(S, S, ((3, 1), (1, .7)), seed) * .06
    t = np.clip(diff * .95 + foil, 0, 1)
    dark, mid, light = np.array([122, 84, 22]), np.array([205, 160, 58]), np.array([248, 224, 140])
    rgb = np.where(t[..., None] < .55,
                   dark + (mid - dark) * (t[..., None] / .55),
                   mid + (light - mid) * ((t[..., None] - .55) / .45))
    rgb = rgb + spec[..., None] * 160
    a = ndi.gaussian_filter(m.astype(float), 1.0)
    sh = np.roll(np.roll(ndi.gaussian_filter(a, S * .02), int(S * .025), 0), int(S * .012), 1) * .35
    A = np.clip(a + sh * (1 - a), 0, 1)
    col = rgb * a[..., None] + np.array([60, 40, 10]) * (1 - a[..., None])
    im = Image.fromarray(np.dstack([np.clip(col, 0, 255), A * 255]).astype(np.uint8), 'RGBA')
    return im.resize((size, size), Image.LANCZOS)


def ink_text(text, font_path, size, rot):
    f = ImageFont.truetype(font_path, size)
    bb = f.getbbox(text)
    w, h = bb[2] - bb[0] + 40, bb[3] - bb[1] + 40
    im = Image.new('L', (w, h), 0)
    ImageDraw.Draw(im).text((20 - bb[0], 20 - bb[1]), text, font=f, fill=255)
    a = np.asarray(im, float) / 255
    a *= np.clip(.88 + noise2d(h, w, ((1.2, 1),), 3) * .12, 0, 1)   # tinta irregular
    rgba = np.dstack([np.full((h, w), c) for c in INK] + [a * 255]).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA').rotate(rot, expand=True, resample=Image.BICUBIC)


def paste_c(canvas, im, cx, cy):
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def sticker(top, bottom, seed, stars, caps_size=86, curs_size=74):
    W, H = 1100, 760
    c = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    t1 = ink_text(top, F_CAPS, caps_size, 2)
    t2 = ink_text(bottom, F_CURS, curs_size, -1)
    p1 = torn_paper(max(t1.width + 70, 380), t1.height + 30, seed).rotate(3, expand=True, resample=Image.BICUBIC)
    p2 = torn_paper(max(t2.width + 70, 420), t2.height + 34, seed + 10).rotate(-1.5, expand=True, resample=Image.BICUBIC)
    y1, y2 = 250, 455
    paste_c(c, p1, W / 2 + 18, y1); paste_c(c, t1, W / 2 + 20, y1 + 2)
    paste_c(c, p2, W / 2 - 10, y2); paste_c(c, t2, W / 2 - 10, y2 + 4)
    # estrellas: (x relativo a orilla, y, tamaño, rotación)
    hw1, hw2 = p1.width / 2, p2.width / 2
    places = {
        'tr': (W / 2 + 18 + hw1 - 30, y1 - 30, 165, 12),
        'tl': (W / 2 + 18 - hw1 + 10, y1 + 60, 115, -8),
        'bc': (W / 2 + 30, y2 + p2.height / 2 - 10, 105, 4),
        'br': (W / 2 - 10 + hw2 - 20, y2 + 40, 120, -14),
        'bl': (W / 2 - 10 - hw2 + 30, y2 + 55, 125, 20),
    }
    for k in stars:
        x, y, s, r = places[k]
        paste_c(c, star(s, seed + hash(k) % 100, r), x, y)
    bb = c.getbbox()
    return c.crop((bb[0] - 10, bb[1] - 10, bb[2] + 10, bb[3] + 10))


PACK = [
    ('mi_navidad_2026', 'MI NAVIDAD', 'dos mil veintiséis', ['tr', 'tl', 'bc']),
    ('lo_mejor_de_mi_ano', 'LO MEJOR', 'de mi año', ['tr', 'bl', 'br']),
    ('fotos_favoritas_2026', 'MIS FOTOS FAVORITAS', 'del 2026', ['tr', 'tl', 'bc']),
    ('propositos_2027', 'PROPÓSITOS', 'para el 2027', ['tr', 'bl', 'bc']),
    ('mi_cancion_del_ano', 'MI CANCIÓN', 'del año', ['tr', 'tl', 'br']),
    ('ultimos_dias_de_diciembre', 'ÚLTIMOS DÍAS', 'de diciembre', ['tr', 'tl', 'bc']),
    ('nochebuena', 'NOCHEBUENA', 'con los míos', ['tr', 'bl', 'bc']),
    ('feliz_ano_nuevo', 'FELIZ', 'año nuevo', ['tr', 'tl', 'br', 'bc']),
]


def story_bg(seed=1):
    W, H = 1080, 1920
    n = noise2d(H // 2, W // 2, ((30, 1), (6, .6), (1.5, .4)), seed)
    base = np.array([239, 228, 214], float)
    rgb = base[None, None] + n[..., None] * 3.2
    yy = np.linspace(-1, 1, H // 2)[:, None]
    rgb *= (1 - .03 * yy ** 2)[..., None]
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).convert('RGBA')


if __name__ == '__main__':
    os.makedirs(os.path.join(D, 'stickers'), exist_ok=True)
    os.makedirs(os.path.join(D, 'historias'), exist_ok=True)
    for i, (name, a, b, st) in enumerate(PACK):
        s = sticker(a, b, 100 + i * 37, st)
        s.save(os.path.join(D, 'stickers', f'{i+1:02d}_{name}.png'))
        bg = story_bg(i)
        sc = min(820 / s.width, 1.0)
        s2 = s.resize((int(s.width * sc), int(s.height * sc)), Image.LANCZOS)
        paste_c(bg, s2, 540, 960)
        bg.convert('RGB').save(os.path.join(D, 'historias', f'{i+1:02d}_{name}.jpg'), quality=93)
        print(name, s.size)

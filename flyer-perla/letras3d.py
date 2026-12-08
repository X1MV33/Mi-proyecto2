"""Letras 3D tipo globo, rosa brillante (estilo kawaii). Uso: python3 letras3d.py fuente.ttf salida_dir [LETRAS]"""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd

ttf, outdir = sys.argv[1], sys.argv[2]
letters = sys.argv[3] if len(sys.argv) > 3 else 'PERLA'
os.makedirs(outdir, exist_ok=True)
S = 1100; FS = 820
font = ImageFont.truetype(ttf, FS)
PINK = np.array([246, 170, 192]) / 255     # rosa base
DEEP = np.array([214, 104, 140]) / 255     # rosa sombra
LIGHT = np.array([255, 214, 226]) / 255    # rosa claro

def norm(v): return v / np.linalg.norm(v)

for ch in letters:
    im = Image.new('L', (S, S), 0); d = ImageDraw.Draw(im)
    bb = d.textbbox((0, 0), ch, font=font)
    d.text(((S - (bb[2]-bb[0]))/2 - bb[0], (S - (bb[3]-bb[1]))/2 - bb[1]), ch, font=font, fill=255)
    m = np.asarray(im) > 127
    holes = nd.binary_fill_holes(m) & ~m
    holes = nd.binary_erosion(holes, iterations=5)      # huecos que se respetan
    # engordar y redondear esquinas (más "globo")
    dist_out = nd.distance_transform_edt(~m)
    m = dist_out <= 22
    m = nd.gaussian_filter(m.astype(float), 10) > 0.5
    m &= ~(nd.gaussian_filter(holes.astype(float), 4) > 0.5)
    dist = nd.distance_transform_edt(m)
    R = np.percentile(dist[m], 99.5)
    t = np.clip(dist / R, 0, 1)
    h = np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)) * R * 0.95          # perfil inflado
    h = nd.gaussian_filter(h, 6)
    gy, gx = np.gradient(h)
    n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    V = np.array([0, 0, 1.0])
    L1 = norm(np.array([-0.55, -0.65, 0.75]))       # luz principal arriba-izquierda
    L2 = norm(np.array([0.7, 0.45, 0.55]))           # luz de relleno abajo-derecha
    nd1 = np.clip((n @ L1), 0, 1); nd2 = np.clip((n @ L2), 0, 1)
    shade = 0.42 + 0.50 * nd1 + 0.16 * nd2
    col = DEEP + (PINK - DEEP) * np.clip(shade, 0, 1)[..., None] / 0.9
    col = np.clip(col, 0, 1)
    # luz que traspasa (subsurface): bordes más claros y cálidos
    fres = (1 - np.clip(n[..., 2], 0, 1)) ** 2
    col = col + (LIGHT - col) * (0.35 * fres * nd2)[..., None]
    # reflejos tipo plástico brillante
    H1 = norm(L1 + V); H2 = norm(L2 + V)
    s1 = np.clip(n @ H1, 0, 1) ** 140                 # reflejo nítido
    s1b = np.clip(n @ H1, 0, 1) ** 22 * 0.28          # halo suave
    s2 = np.clip(n @ H2, 0, 1) ** 70 * 0.45
    # reflejo de "ventana": vetas blancas alargadas que siguen el tubo
    nz = n[..., 2]
    rx, ry = 2*nz*n[..., 0], 2*nz*n[..., 1]
    def win(cx, cy, wx, wy, soft):
        ax = np.clip(1 - np.abs(rx - cx) / wx, 0, 1); ay = np.clip(1 - np.abs(ry - cy) / wy, 0, 1)
        return np.clip((ax * ay) / soft, 0, 1)
    w1 = win(-0.62, -0.70, 0.30, 0.22, 0.35)          # ventana grande arriba-izquierda
    w2 = win(0.70, 0.55, 0.18, 0.14, 0.5) * 0.55       # rebote abajo-derecha
    spec = np.clip(s1 * 1.0 + s1b + s2 * 0.6 + w1 * 0.95 + w2, 0, 1)
    col = col + (1 - col) * spec[..., None]
    col = np.clip(col, 0, 1)
    a = nd.gaussian_filter(m.astype(float), 1.0)
    rgba = np.dstack([col * 255, a * 255]).astype(np.uint8)
    out = Image.fromarray(rgba, 'RGBA')
    out = out.crop(out.getbbox())
    # sombra suave flotando
    pad = 60; W, H2_ = out.width + 2*pad, out.height + 2*pad + 40
    canvas = Image.new('RGBA', (W, H2_), (0, 0, 0, 0))
    sh = Image.new('L', (W, H2_), 0); sh.paste(out.split()[3], (pad + 10, pad + 40))
    sh = sh.filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * 0.22))
    canvas.paste(Image.new('RGBA', (W, H2_), (150, 40, 80, 255)), (0, 0), sh)
    canvas.alpha_composite(out, (pad, pad))
    canvas.save(os.path.join(outdir, f'{ch}.png')); print(ch, canvas.size)

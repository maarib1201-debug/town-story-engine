"""Generate the ORIGINAL cast: blocky characters whose meshes and textures are drawn entirely by this file.

    python tools/make_original_cast.py      -> assets/avatars_original/<name>/{avatar.json, body.png, face.png}

No downloaded clothing, hair or meshes are used, so videos made with these characters only contain this
project's own artwork. They keep the same names (and roles) as the bundled cast, so every plan.json works
unchanged. Used when settings.json has "assets": "original" (the default).
"""
import itertools
import json
import math
import os
import shutil

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "avatars_original")
FACE = os.path.join(ROOT, "assets", "generated", "faces", "neutral.png")

SKIN = dict(light="#F5CDB0", fair="#EAB892", tan="#C68E65", brown="#8D5A3C", dark="#6B4430")

# name: skin, hair style, hair colour, top colour, top design, trim colour, trousers, shoes, height, extras
CAST = {
    "red": ("light", "beanie", "#D9362B", "#E23B2E", "hoodie", "#FFFFFF", "#4F73B5", "#F4F4F4", 1.0, ()),
    "mia": ("fair", "long", "#6B3A22", "#8E5BD9", "heart", "#FFD6F0", "#2F3E63", "#F06CA8", 1.0, ()),
    "jax": ("tan", "spiky", "#1E1B1B", "#1F9E8F", "stripe", "#F5E663", "#33363F", "#E8E8E8", 1.0, ()),
    "nora": ("brown", "bun", "#2A1B14", "#F2A23A", "buttons", "#7A3E12", "#4A6FA5", "#8C2F39", 1.0, ()),
    "theo": ("light", "short", "#C9A14A", "#3D7DD8", "star", "#FFFFFF", "#6B5B45", "#333333", 1.0, ("glasses",)),
    "zoe": ("dark", "ponytail", "#171212", "#EC5C86", "stripe", "#FFFFFF", "#38506E", "#FFFFFF", 1.0, ()),
    "ben": ("fair", "cap", "#2D7A46", "#59A14F", "hoodie", "#E9F5E1", "#565A66", "#222222", 1.0, ()),
    "kai": ("tan", "short", "#141414", "#444B57", "bolt", "#FFD23F", "#2B2F38", "#D9362B", 1.0, ()),
    "lily": ("light", "pigtails", "#E5B567", "#FF8FB1", "buttons", "#FFFFFF", "#7FB2E5", "#FF5C8A", 1.0, ()),
    "remy": ("brown", "spiky", "#3A2416", "#C8462F", "stripe", "#1F1F1F", "#3E4A34", "#F4F4F4", 1.0, ()),
    "tess": ("fair", "long", "#B5452A", "#2E9D63", "star", "#FFF2B3", "#2C3550", "#7A4A2B", 1.0, ()),
    "skye": ("light", "long", "#7FC8F8", "#F4F4F4", "bolt", "#4B8FE2", "#46618C", "#4B8FE2", 1.0, ()),
    "rosa": ("tan", "bun", "#24140F", "#D7385E", "heart", "#FFFFFF", "#5B4B7A", "#2B2B2B", 1.0, ()),
    "milo": ("light", "short", "#8A5A2B", "#F6C445", "stripe", "#2F6FB0", "#4C5B73", "#2F6FB0", 0.95, ()),
    "ivy": ("dark", "pigtails", "#1A1211", "#49B6A8", "buttons", "#FFFFFF", "#6E4B8B", "#F4F4F4", 0.95, ()),
    "dex": ("fair", "cap", "#31476B", "#8A8F99", "hoodie", "#31476B", "#2D3240", "#D97A2B", 1.0, ("glasses",)),
    "mom": ("light", "long", "#4A2A18", "#5AA9A0", "buttons", "#FFFFFF", "#3A4766", "#A0522D", 1.14, ()),
    "dad": ("fair", "short", "#3A2A1C", "#3F6FA8", "stripe", "#DCE7F5", "#5C5347", "#3B2A1E", 1.18, ()),
    "dad_rain": ("fair", "short", "#3A2A1C", "#E8C52E", "zip", "#6B5A12", "#4A4F58", "#2B2B2B", 1.18, ()),
    "teacher": ("brown", "bun", "#1C1210", "#7A4FA3", "buttons", "#F2E9FF", "#2F2F3A", "#222222", 1.14, ("glasses",)),
    "principal": ("light", "short", "#8C8C8C", "#2F3440", "suit", "#B3232F", "#2F3440", "#111111", 1.18, ("glasses",)),
    "lunchlady": ("tan", "chef", "#FFFFFF", "#7FB7D9", "apron", "#FFFFFF", "#50586B", "#FFFFFF", 1.1, ()),
    "mayor": ("fair", "tophat", "#24242C", "#243B6B", "suit", "#E0B84C", "#1F2430", "#111111", 1.16, ("moustache",)),
    "grandma": ("light", "bun", "#D9D9DE", "#B86F9E", "buttons", "#FFF1F8", "#6D5B6F", "#5A3E4D", 1.05, ("glasses",)),
    "doctor": ("brown", "short", "#15100E", "#F2F4F7", "coat", "#3B82C4", "#3A6E8F", "#FFFFFF", 1.16, ("glasses",)),
    "doctor_suit": ("brown", "short", "#15100E", "#3C4658", "suit", "#2E7D9A", "#3C4658", "#111111", 1.16, ()),
    "fogg": ("fair", "cap", "#2B4C8C", "#4C78BE", "buttons", "#F4F4F4", "#2E3D5E", "#222222", 1.16, ("moustache",)),
    "gary": ("light", "short", "#B9B9B9", "#6E7F4F", "zip", "#2F3820", "#5B5348", "#3A2F24", 1.14, ("beard",)),
    "pizza_guy": ("tan", "cap", "#C62828", "#D93A2F", "apron", "#F7F1E1", "#33333B", "#F4F4F4", 1.14, ("beard",)),
    "santa": ("light", "santa", "#D0262B", "#D0262B", "belt", "#FFFFFF", "#D0262B", "#1A1A1A", 1.2, ("beard",)),
    "mrsclaus": ("light", "bun", "#EDEDED", "#B21F2D", "apron", "#FFFFFF", "#8E1B26", "#2B1A1A", 1.1, ("glasses",)),
    "pip": ("fair", "elf", "#2E8B47", "#2E9E4F", "belt", "#F2C230", "#B3232F", "#2E8B47", 0.9, ()),
    "holly": ("brown", "elf", "#B3232F", "#C0303A", "belt", "#F2C230", "#2E8B47", "#B3232F", 0.9, ()),
}


# ------------------------------------------------------------------ geometry (Roblox axes: y up, -z forward)

def _mesh():
    return dict(verts=[], normals=[], uvs=[], faces=[])


def _add(m, pts, normals, uvs):
    """One polygon; winding is fixed up so it faces the way its normals point."""
    a, b, c = pts[0], pts[1], pts[2]
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    cr = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    avg = [sum(n[i] for n in normals) for i in range(3)]
    if sum(cr[i] * avg[i] for i in range(3)) < 0:
        pts, normals, uvs = pts[::-1], normals[::-1], uvs[::-1]
    o = len(m["verts"])
    m["verts"] += [[round(x, 4) for x in p] for p in pts]
    m["normals"] += [[round(x, 4) for x in n] for n in normals]
    m["uvs"] += [[round(x, 4) for x in t] for t in uvs]
    m["faces"].append(list(range(o, o + len(pts))))


def box(size, centre=(0, 0, 0), bevel=0.06, uv=None, m=None):
    """Bevelled box. uv(point, face_axis, sign) -> (u, v)."""
    m = m or _mesh()
    half = [s / 2 for s in size]
    b = min(bevel, min(half) * 0.45)
    uv = uv or (lambda p, ax, s: (0.5, 0.5))

    def point(signs, axis):              # the corner vertex belonging to the face on `axis`
        return [centre[i] + signs[i] * (half[i] if i == axis else half[i] - b) for i in range(3)]

    def normal(axis, s):
        return [s if i == axis else 0 for i in range(3)]

    for ax in range(3):
        o = [i for i in range(3) if i != ax]
        for s in (-1, 1):
            pts = []
            for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                sg = [0, 0, 0]
                sg[ax], sg[o[0]], sg[o[1]] = s, su, sv
                pts.append(point(sg, ax))
            _add(m, pts, [normal(ax, s)] * 4, [uv(p, ax, s) for p in pts])
    for a1, a2 in itertools.combinations(range(3), 2):          # 12 edges
        a3 = 3 - a1 - a2
        for s1, s2 in itertools.product((-1, 1), repeat=2):
            pts, ns, ts = [], [], []
            for ax, s3 in ((a1, -1), (a1, 1), (a2, 1), (a2, -1)):
                sg = [0, 0, 0]
                sg[a1], sg[a2], sg[a3] = s1, s2, s3
                p = point(sg, ax)
                pts.append(p)
                ns.append(normal(ax, sg[ax]))
                ts.append(uv(p, ax, sg[ax]))
            _add(m, pts, ns, ts)
    for sg in itertools.product((-1, 1), repeat=3):             # 8 corners
        pts = [point(sg, ax) for ax in range(3)]
        _add(m, pts, [normal(ax, sg[ax]) for ax in range(3)], [uv(pts[ax], ax, sg[ax]) for ax in range(3)])
    return m


def lathe(profile, centre=(0, 0, 0), sides=32, face_uv=False, m=None):
    """Turn a profile [(radius, y), ...] (bottom -> top) round the y axis. The seam is at the back."""
    m = m or _mesh()
    ys = [y for _, y in profile]
    lo, hi = min(ys), max(ys)

    def vert(k, j):
        r, y = profile[j]
        th = -math.pi + 2 * math.pi * k / sides           # 0 = front (-z)
        p = [centre[0] + r * math.sin(th), centre[1] + y, centre[2] - r * math.cos(th)]
        j0, j1 = max(0, j - 1), min(len(profile) - 1, j + 1)
        dr, dy = profile[j1][0] - profile[j0][0], profile[j1][1] - profile[j0][1]
        L = math.hypot(dr, dy) or 1.0
        nr, ny = dy / L, -dr / L
        n = [nr * math.sin(th), ny, -nr * math.cos(th)]
        t = (0.5 - th / 2.1, 0.5 - (y - (lo + hi) / 2) / ((hi - lo) * 1.02)) if face_uv else (0.5, 0.5)
        return p, n, t

    for k in range(sides):
        for j in range(len(profile) - 1):
            q = [vert(k, j), vert(k + 1, j), vert(k + 1, j + 1), vert(k, j + 1)]
            if profile[j][0] < 1e-6:
                q = [q[0], q[2], q[3]]
            elif profile[j + 1][0] < 1e-6:
                q = q[:3]
            _add(m, [a for a, _, _ in q], [b for _, b, _ in q], [c for _, _, c in q])
    return m


HEAD_PROFILE = [(0.0, -0.6), (0.40, -0.6), (0.54, -0.56), (0.61, -0.46), (0.63, -0.3), (0.63, 0.3),
                (0.61, 0.46), (0.54, 0.56), (0.40, 0.6), (0.0, 0.6)]


# ------------------------------------------------------------------ hair, hats, extras (relative to head centre)

def _boxes(*specs):
    m = _mesh()
    for size, centre in specs:
        box(size, centre, bevel=0.09, m=m)
    return m


def _dome(r, y0, y1, centre=(0, 0, 0), m=None):
    h = y1 - y0
    return lathe([(r, y0), (r, y0 + h * 0.45), (r * 0.9, y0 + h * 0.75), (r * 0.6, y0 + h * 0.94), (0.0, y1)],
                 centre=centre, m=m)


def hair(style, colour):
    """[(mesh, colour), ...]. Front of the head is -z, so anything behind the head has +z."""
    fringe = ((1.16, 0.2, 0.26), (0, 0.55, -0.54))
    if style == "short":
        return [(_dome(0.69, 0.28, 0.86), colour), (_boxes(fringe, ((1.18, 0.62, 0.25), (0, 0.1, 0.57))), colour)]
    if style == "spiky":
        m = _dome(0.69, 0.3, 0.82)
        for x, z, h in ((0, 0, 0.6), (-0.36, -0.1, 0.45), (0.36, -0.1, 0.45), (-0.18, 0.32, 0.5), (0.2, 0.3, 0.45),
                        (0.0, -0.42, 0.4)):
            lathe([(0.19, 0.0), (0.0, h)], centre=(x, 0.68, z), sides=6, m=m)
        return [(m, colour), (_boxes(((1.18, 0.55, 0.25), (0, 0.13, 0.57))), colour)]
    if style == "long":
        return [(_dome(0.7, 0.28, 0.88), colour),
                (_boxes(fringe, ((1.36, 1.55, 0.3), (0, -0.28, 0.58)), ((0.22, 1.35, 0.5), (-0.64, -0.2, 0.2)),
                        ((0.22, 1.35, 0.5), (0.64, -0.2, 0.2))), colour)]
    if style == "bun":
        return [(_dome(0.69, 0.28, 0.86), colour), (_boxes(fringe, ((1.2, 0.7, 0.25), (0, 0.08, 0.57))), colour),
                (_dome(0.3, -0.28, 0.3, centre=(0, 0.95, 0.25)), colour)]
    if style == "ponytail":
        return [(_dome(0.69, 0.28, 0.86), colour),
                (_boxes(fringe, ((1.2, 0.7, 0.25), (0, 0.08, 0.57)), ((0.36, 1.2, 0.34), (0, -0.2, 0.86))), colour)]
    if style == "pigtails":
        return [(_dome(0.69, 0.28, 0.86), colour),
                (_boxes(fringe, ((1.2, 0.7, 0.25), (0, 0.08, 0.57)), ((0.34, 0.85, 0.36), (-0.86, -0.12, 0.12)),
                        ((0.34, 0.85, 0.36), (0.86, -0.12, 0.12))), colour)]
    under = (_boxes(((1.18, 0.6, 0.25), (0, 0.08, 0.56))), "#4A3526")
    if style == "beanie":
        return [(_dome(0.7, 0.32, 1.04), colour), (lathe([(0.72, 0.3), (0.72, 0.52)]), "#FFFFFF"),
                (_dome(0.2, -0.18, 0.2, centre=(0, 1.16, 0)), "#FFFFFF"), under]
    if style == "cap":
        return [(_dome(0.69, 0.34, 0.92), colour), (_boxes(((0.9, 0.1, 0.55), (0, 0.42, -0.86))), colour), under]
    if style == "chef":
        return [(lathe([(0.6, 0.45), (0.6, 0.95), (0.76, 1.15), (0.66, 1.42), (0.0, 1.46)]), colour), under]
    if style == "tophat":
        return [(lathe([(0.0, 0.52), (0.92, 0.52), (0.92, 0.62), (0.56, 0.62), (0.56, 1.5), (0.0, 1.5)]), colour),
                (lathe([(0.575, 0.64), (0.575, 0.84)]), "#E0B84C"), under]
    if style in ("santa", "elf"):
        cone = lathe([(0.66, 0.42), (0.46, 0.8), (0.2, 1.3), (0.0, 1.62)])
        return [(cone, colour), (lathe([(0.72, 0.36), (0.72, 0.6)]), "#FFFFFF" if style == "santa" else "#F2C230"),
                (_dome(0.18, -0.16, 0.18, centre=(0, 1.66, 0)), "#FFFFFF"), under]
    raise ValueError(style)


def extra(kind, hair_colour):
    if kind == "glasses":
        m = _mesh()
        z = -0.68
        for cx in (-0.27, 0.27):
            for size, centre in (((0.44, 0.05, 0.05), (cx, 0.3, z)), ((0.44, 0.05, 0.05), (cx, -0.06, z)),
                                 ((0.05, 0.4, 0.05), (cx - 0.22, 0.12, z)), ((0.05, 0.4, 0.05), (cx + 0.22, 0.12, z))):
                box(size, centre, bevel=0.01, m=m)
        box((0.12, 0.05, 0.05), (0, 0.18, z), bevel=0.01, m=m)
        for sx in (-0.52, 0.52):
            box((0.05, 0.05, 0.55), (sx, 0.18, -0.42), bevel=0.01, m=m)
        return (m, "#22252E")
    white = hair_colour.upper() in ("#FFFFFF", "#D0262B", "#EDEDED")
    colour = "#F2F2F2" if white else ("#5A3B24" if hair_colour.upper() in ("#C62828", "#B9B9B9") else "#3A2A1C")
    if hair_colour.upper() == "#B9B9B9":
        colour = "#B9B9B9"
    if kind == "moustache":
        return (_boxes(((0.56, 0.12, 0.14), (0, -0.14, -0.64))), colour)
    if kind == "beard":
        return (_boxes(((0.92, 0.36, 0.24), (0, -0.52, -0.52)), ((0.62, 0.3, 0.2), (0, -0.8, -0.5)),
                       ((0.56, 0.1, 0.14), (0, -0.14, -0.64))), colour)
    raise ValueError(kind)


# ------------------------------------------------------------------ clothes atlas

PW, PH = 256, 512                    # panels: 0 torso front, 1 torso other sides, 2 arm, 3 leg


def atlas(skin, top, design, trim, trousers, shoes):
    im = Image.new("RGB", (PW * 4, PH), top)
    d = ImageDraw.Draw(im)

    def rect(panel, x0, y0, x1, y1, fill, r=0):
        d.rounded_rectangle([panel * PW + x0 * PW, y0 * PH, panel * PW + x1 * PW - 1, y1 * PH - 1], r, fill=fill)

    def poly(panel, pts, fill):
        d.polygon([(panel * PW + x * PW, y * PH) for x, y in pts], fill=fill)

    for p in (0, 1):                                   # waistband
        rect(p, 0, 0.9, 1, 1, trousers)
    if design == "hoodie":
        rect(0, 0.2, 0.6, 0.8, 0.82, trim, 24)
        for x in (0.4, 0.58):
            rect(0, x, 0.04, x + 0.025, 0.34, trim)
    elif design == "stripe":
        for p in (0, 1):
            rect(p, 0, 0.34, 1, 0.46, trim)
            rect(p, 0, 0.53, 1, 0.58, trim)
    elif design == "buttons":
        poly(0, [(0.3, 0), (0.5, 0.17), (0.7, 0)], trim)
        for y in (0.3, 0.46, 0.62, 0.78):
            rect(0, 0.47, y, 0.53, y + 0.035, trim, 8)
    elif design == "zip":
        rect(0, 0.485, 0, 0.515, 0.9, trim)
        rect(0, 0.12, 0.62, 0.36, 0.66, trim)
        rect(0, 0.64, 0.62, 0.88, 0.66, trim)
    elif design == "star":
        pts = []
        for k in range(10):
            a, r = -math.pi / 2 + k * math.pi / 5, 0.25 if k % 2 == 0 else 0.11
            pts.append((0.5 + r * math.cos(a), 0.42 + r * math.sin(a) * PW / PH * 1.3))
        poly(0, pts, trim)
    elif design == "heart":
        for x in (0.33, 0.5):
            d.ellipse([x * PW, 0.3 * PH, (x + 0.17) * PW, 0.3 * PH + 0.17 * PW], fill=trim)
        poly(0, [(0.335, 0.36), (0.665, 0.36), (0.5, 0.53)], trim)
    elif design == "bolt":
        poly(0, [(0.56, 0.18), (0.32, 0.5), (0.48, 0.5), (0.4, 0.74), (0.7, 0.4), (0.53, 0.4), (0.66, 0.18)], trim)
    elif design in ("suit", "coat"):
        poly(0, [(0.3, 0), (0.7, 0), (0.5, 0.52)], "#F6F6F6")
        poly(0, [(0.46, 0.05), (0.54, 0.05), (0.57, 0.42), (0.5, 0.5), (0.43, 0.42)], trim)
        for y in (0.6, 0.75):
            rect(0, 0.56, y, 0.61, y + 0.03, "#C9CCD4", 6)
    elif design == "apron":
        rect(0, 0.18, 0.24, 0.82, 1.0, trim, 18)
        for x in (0.22, 0.73):
            rect(0, x, 0, x + 0.05, 0.3, trim)
        rect(0, 0.3, 0.58, 0.7, 0.62, top)
    elif design == "belt":
        rect(0, 0.45, 0, 0.55, 0.76, trim)
        for p in (0, 1):
            rect(p, 0, 0.76, 1, 0.88, "#1A1A1A")
        rect(0, 0.38, 0.75, 0.62, 0.89, "#F2C230", 8)
    else:
        raise ValueError(design)
    rect(2, 0, 0, 1, 1, top)
    rect(2, 0, 0.66, 1, 0.72, trim if design in ("belt", "stripe", "suit", "hoodie") else top)
    rect(2, 0, 0.76, 1, 1, skin)
    rect(3, 0, 0, 1, 1, trousers)
    rect(3, 0, 0.82, 1, 1, shoes)
    rect(3, 0, 0.95, 1, 1, "#E9E9E9" if shoes.upper() != "#FFFFFF" else "#B8BCC6")
    return im


def limb(size, panel, front_panel=None):
    """A torso / arm / leg box. The texture runs top to bottom on every side; the front may use its own panel."""
    w, h, dp = size

    def uv(p, ax, s):
        fy = min(max(0.5 - p[1] / h, 0.002), 0.998)
        horiz = p[0] / w if ax != 0 else p[2] / dp
        col, fx = panel, 0.5 + horiz * 0.96
        if front_panel is not None and ax == 2 and s < 0:
            col, fx = front_panel, 0.5 - p[0] / w * 0.96          # image left = viewer's left
        return ((col + min(max(fx, 0.01), 0.99)) / 4.0, fy)

    return box(size, bevel=0.065, uv=uv)


def hex01(h):
    return [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]


def build(name):
    skin, style, hc, top, design, trim, trousers, shoes, height, extras = CAST[name]
    skin = SKIN[skin]
    out = os.path.join(OUT, name)
    os.makedirs(out, exist_ok=True)
    atlas(skin, top, design, trim, trousers, shoes).save(os.path.join(out, "body.png"), optimize=True)
    shutil.copyfile(FACE, os.path.join(out, "face.png"))
    parts = {
        "Torso": dict(limb((2, 2, 1), 1, front_panel=0), center=[0, 0, 0], pivot=[0, 0, 0], parent=None,
                      texture="body.png"),
        "Head": dict(lathe(HEAD_PROFILE, face_uv=True), center=[0, 1.5, 0], pivot=[0, 1, 0], parent="Torso",
                     texture="face.png", color=hex01(skin)),
    }
    for pname, cx, py, cy, panel in (("Left Arm", -1.5, 0.5, 0, 2), ("Right Arm", 1.5, 0.5, 0, 2),
                                     ("Left Leg", -0.5, -1, -2, 3), ("Right Leg", 0.5, -1, -2, 3)):
        parts[pname] = dict(limb((1, 2, 1), panel), center=[cx, cy, 0],
                            pivot=[1 if cx > 0.6 else -1 if cx < -0.6 else cx, py, 0], parent="Torso",
                            texture="body.png")
    pieces = hair(style, hc) + [extra(e, hc) for e in extras]
    accessories = [dict(mesh, id=i, name="piece%d" % i, part="Head", texture=None, tint=hex01(colour))
                   for i, (mesh, colour) in enumerate(pieces)]
    json.dump(dict(name=name, rig="R6", height=height, parts=parts, accessories=accessories),
              open(os.path.join(out, "avatar.json"), "w"), separators=(",", ":"))


def main():
    for name in CAST:
        build(name)
    print("made %d original characters -> %s" % (len(CAST), OUT))


if __name__ == "__main__":
    main()

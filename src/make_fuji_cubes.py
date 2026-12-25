#!/usr/bin/env python3
"""Generate Fujifilm film-simulation style .cube LUTs (sRGB in -> sRGB out).

Original color-grading approximations designed for the Sony ZV-E10 (Gen 1):
each look is a tone curve + HSL band adjustments + split toning, baked into
a 33-point 3D LUT. These are inspired-by approximations, not Fujifilm data.
"""
import colorsys
import os

import numpy as np

SIZE = 33
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cubes")

# hue band centers (degrees): red, orange, yellow, green, cyan, blue, magenta
BANDS = [0, 30, 60, 120, 180, 240, 300]

LOOKS = {
    # name: dict(contrast, fade, sat, temp, tint, shadow_tint, high_tint,
    #            band_sat[7], band_hue[7] deg, mono, mono_mix)
    "Fuji_Provia": dict(contrast=0.08, fade=0.00, sat=1.05, temp=0.00, tint=0.00,
                        shadow_tint=(0, 0, 0), high_tint=(0, 0, 0),
                        band_sat=[1.05, 1.0, 1.0, 1.05, 1.0, 1.05, 1.0],
                        band_hue=[0, 0, 0, 0, 0, 0, 0]),
    "Fuji_Velvia": dict(contrast=0.20, fade=0.00, sat=1.32, temp=0.01, tint=0.00,
                        shadow_tint=(0, 0, 0.01), high_tint=(0.01, 0, 0),
                        band_sat=[1.25, 1.1, 1.1, 1.35, 1.2, 1.3, 1.15],
                        band_hue=[0, 0, -4, 6, 0, -4, 0]),
    "Fuji_Astia": dict(contrast=0.02, fade=0.02, sat=0.96, temp=0.015, tint=0.005,
                       shadow_tint=(0.01, 0, 0), high_tint=(0.015, 0.005, 0),
                       band_sat=[0.95, 0.95, 0.9, 0.95, 0.9, 0.9, 0.95],
                       band_hue=[0, 2, 0, 0, 0, 0, 0]),
    "Fuji_ClassicChrome": dict(contrast=0.15, fade=0.045, sat=0.72, temp=-0.005, tint=0.00,
                               shadow_tint=(-0.01, 0, 0.02), high_tint=(0.005, 0.005, 0),
                               band_sat=[0.85, 0.8, 0.7, 0.6, 0.7, 0.65, 0.75],
                               band_hue=[-4, 0, 4, 10, 4, -6, 0]),
    "Fuji_ClassicNegative": dict(contrast=0.24, fade=0.02, sat=0.86, temp=0.01, tint=-0.005,
                                 shadow_tint=(-0.02, 0.01, 0.01), high_tint=(0.03, 0.015, -0.01),
                                 band_sat=[1.0, 0.95, 0.8, 0.65, 0.75, 0.8, 0.85],
                                 band_hue=[6, 4, 6, 8, 0, -8, 0]),
    "Fuji_ProNegHi": dict(contrast=0.13, fade=0.01, sat=0.90, temp=0.008, tint=0.00,
                          shadow_tint=(0, 0, 0.005), high_tint=(0.01, 0.005, 0),
                          band_sat=[0.95, 0.92, 0.85, 0.85, 0.85, 0.88, 0.9],
                          band_hue=[0, 2, 0, 4, 0, 0, 0]),
    "Fuji_ProNegStd": dict(contrast=0.04, fade=0.025, sat=0.88, temp=0.005, tint=0.00,
                           shadow_tint=(0, 0, 0), high_tint=(0.008, 0.004, 0),
                           band_sat=[0.92, 0.9, 0.85, 0.85, 0.85, 0.85, 0.9],
                           band_hue=[0, 2, 0, 2, 0, 0, 0]),
    "Fuji_Eterna": dict(contrast=0.03, fade=0.06, sat=0.66, temp=-0.005, tint=0.005,
                        shadow_tint=(-0.015, 0.005, 0.02), high_tint=(0.01, 0.008, 0),
                        band_sat=[0.8, 0.85, 0.75, 0.7, 0.8, 0.75, 0.8],
                        band_hue=[0, 0, 4, 6, 0, -4, 0]),
    "Fuji_NostalgicNegative": dict(contrast=0.10, fade=0.05, sat=0.92, temp=0.035, tint=0.01,
                                   shadow_tint=(0.02, 0.008, -0.01), high_tint=(0.035, 0.02, -0.015),
                                   band_sat=[1.0, 1.05, 0.95, 0.8, 0.75, 0.7, 0.9],
                                   band_hue=[2, 2, 2, 6, 0, -6, 0]),
    "Fuji_RealaAce": dict(contrast=0.11, fade=0.01, sat=1.10, temp=0.005, tint=0.00,
                          shadow_tint=(0, 0, 0.005), high_tint=(0.008, 0.004, 0),
                          band_sat=[1.08, 1.0, 1.0, 1.12, 1.05, 1.08, 1.0],
                          band_hue=[0, 0, -2, 4, 0, -2, 0]),
    "Fuji_BleachBypass": dict(contrast=0.32, fade=0.01, sat=0.45, temp=-0.01, tint=0.00,
                              shadow_tint=(-0.01, 0, 0.015), high_tint=(0.005, 0.005, 0.005),
                              band_sat=[0.7, 0.7, 0.6, 0.55, 0.65, 0.65, 0.7],
                              band_hue=[0, 0, 0, 4, 0, -4, 0]),
    "Fuji_Acros": dict(contrast=0.22, fade=0.015, sat=0.0, temp=0.0, tint=0.0,
                       shadow_tint=(0, 0, 0), high_tint=(0, 0, 0),
                       band_sat=[1] * 7, band_hue=[0] * 7,
                       mono=True, mono_mix=(0.30, 0.55, 0.15)),
}


def rgb_to_hsl(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx, mn = rgb.max(-1), rgb.min(-1)
    lum = (mx + mn) / 2
    diff = mx - mn
    sat = np.where(diff == 0, 0,
                   np.where(lum < 0.5, diff / np.maximum(mx + mn, 1e-9),
                            diff / np.maximum(2 - mx - mn, 1e-9)))
    hue = np.zeros_like(mx)
    mask = diff > 1e-9
    idx = mask & (mx == r)
    hue[idx] = (60 * ((g - b) / diff) + 360)[idx] % 360
    idx = mask & (mx == g)
    hue[idx] = (60 * ((b - r) / diff) + 120)[idx]
    idx = mask & (mx == b)
    hue[idx] = (60 * ((r - g) / diff) + 240)[idx]
    return hue, sat, lum


def hsl_to_rgb(h, s, l):
    h = (h % 360) / 360.0
    c = (1 - np.abs(2 * l - 1)) * s
    x = c * (1 - np.abs((h * 6) % 2 - 1))
    m = l - c / 2
    z = np.zeros_like(h)
    conds = [(h < 1/6), (h < 2/6), (h < 3/6), (h < 4/6), (h < 5/6), (h >= 5/6)]
    r = np.select(conds, [c, x, z, z, x, c]) + m
    g = np.select(conds, [x, c, c, x, z, z]) + m
    b = np.select(conds, [z, z, x, c, c, x]) + m
    return np.stack([r, g, b], -1)


def band_weights(hue):
    """Smooth triangular weights for each hue band center."""
    w = []
    for center in BANDS:
        d = np.abs((hue - center + 180) % 360 - 180)
        w.append(np.clip(1 - d / 60.0, 0, 1))
    w = np.stack(w, -1)
    return w / np.maximum(w.sum(-1, keepdims=True), 1e-9)


def apply_look(rgb, p):
    x = rgb.copy()
    # temperature / tint (simple channel gains)
    x[..., 0] *= 1 + p["temp"]
    x[..., 2] *= 1 - p["temp"]
    x[..., 1] *= 1 - p["tint"]
    x = np.clip(x, 0, 1)

    if p.get("mono"):
        mix = np.array(p["mono_mix"])
        lum = x @ mix
        # slight per-hue luminance shaping is baked via mix; keep neutral gray
        x = np.repeat(lum[..., None], 3, -1)
    else:
        h, s, l = rgb_to_hsl(x)
        w = band_weights(h)
        sat_mult = w @ np.array(p["band_sat"])
        hue_shift = w @ np.array(p["band_hue"], dtype=float)
        s = np.clip(s * p["sat"] * sat_mult, 0, 1)
        h = h + hue_shift * np.clip(s * 2, 0, 1)
        x = hsl_to_rgb(h, s, l)

    # tone curve: S-curve contrast + fade (lifted blacks, soft highlights)
    c = p["contrast"]
    x = np.clip(x + c * x * (1 - x) * (x - 0.5) * 2, 0, 1)
    fade = p["fade"]
    x = fade + x * (1 - fade * 1.4)

    # split toning by luminance
    lum = x.mean(-1, keepdims=True)
    shadow_w = np.clip(1 - lum * 2, 0, 1)
    high_w = np.clip(lum * 2 - 1, 0, 1)
    x = x + shadow_w * np.array(p["shadow_tint"]) + high_w * np.array(p["high_tint"])
    return np.clip(x, 0, 1)


def main():
    os.makedirs(OUT, exist_ok=True)
    axis = np.linspace(0, 1, SIZE)
    # .cube order: red varies fastest
    grid = np.stack(np.meshgrid(axis, axis, axis, indexing="ij"), -1)
    grid = grid.reshape(-1, 3)[:, ::-1]  # rows iterate B, G, R blocks -> fix below
    # Build explicitly to guarantee R-fastest ordering
    pts = np.array([[r, g, b] for b in axis for g in axis for r in axis])
    for name, params in LOOKS.items():
        out = apply_look(pts, params)
        path = os.path.join(OUT, name + ".cube")
        with open(path, "w") as f:
            f.write(f'TITLE "{name}"\nLUT_3D_SIZE {SIZE}\n')
            f.write("DOMAIN_MIN 0.0 0.0 0.0\nDOMAIN_MAX 1.0 1.0 1.0\n")
            for row in out:
                f.write(f"{row[0]:.6f} {row[1]:.6f} {row[2]:.6f}\n")
        print("wrote", path)
    # sanity: neutral gray stays near-neutral for non-tinted looks
    gray = np.array([[v, v, v] for v in (0.25, 0.5, 0.75)])
    for name in ("Fuji_Provia", "Fuji_Acros", "Fuji_ClassicChrome"):
        print(name, "gray->", np.round(apply_look(gray, LOOKS[name]), 3).tolist())


if __name__ == "__main__":
    main()

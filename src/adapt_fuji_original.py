#!/usr/bin/env python3
"""Adapt Fujifilm film-simulation LUTs (derived from Adobe camera-matching
profiles for Fuji X-Trans IV, via abpy/FujifilmCameraProfiles) to Sony
ZV-E10 sRGB JPEG input.

The source LUTs expect linear-contrast / linear-light input and output
sRGB. Sony JPEGs are display-referred sRGB with a tone curve, so we
compose:  sRGB decode (linearize) -> source LUT -> sRGB out,
resampled into a fresh 33-point .cube that the ZVE10-Plugin trainer
can fit to camera hardware parameters.

Note: source LUTs are not redistributed here; download them yourself
from https://github.com/abpy/FujifilmCameraProfiles and point
--src at the "cube lut" folder. Personal use.
"""
import argparse
import os
import numpy as np

LOOKS = {
    "provia": "Provia", "velvia": "Velvia", "astia": "Astia",
    "classic chrome": "ClassicChrome", "classic neg": "ClassicNegative",
    "pro neg hi": "ProNegHi", "pro neg std": "ProNegStd",
    "eterna": "Eterna", "nostalgic neg": "NostalgicNegative",
    "reala ace": "RealaAce", "bleach bypass": "BleachBypass",
}


def load_cube(path):
    size, data = None, []
    for line in open(path):
        line = line.strip()
        if line.startswith("LUT_3D_SIZE"):
            size = int(line.split()[-1])
        elif line and (line[0].isdigit() or line[0] == "-"):
            data.append([float(x) for x in line.split()])
    # .cube order: R fastest -> reshape (B, G, R, 3), transpose to (R, G, B, 3)
    lut = np.array(data, dtype=np.float64).reshape(size, size, size, 3)
    return np.transpose(lut, (2, 1, 0, 3)), size


def sample(lut, size, rgb):
    """Trilinear sample; rgb array (..., 3) in [0,1]."""
    pos = np.clip(rgb, 0, 1) * (size - 1)
    lo = np.floor(pos).astype(int)
    hi = np.minimum(lo + 1, size - 1)
    frac = pos - lo
    out = np.zeros(rgb.shape)
    for dr in (0, 1):
        for dg in (0, 1):
            for db in (0, 1):
                w = ((frac[..., 0] if dr else 1 - frac[..., 0])
                     * (frac[..., 1] if dg else 1 - frac[..., 1])
                     * (frac[..., 2] if db else 1 - frac[..., 2]))[..., None]
                idx = (hi[..., 0] if dr else lo[..., 0],
                       hi[..., 1] if dg else lo[..., 1],
                       hi[..., 2] if db else lo[..., 2])
                out += w * lut[idx]
    return out


def srgb_to_linear(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def adapt(src_path, out_path, out_size=33, exposure=1.0):
    lut, size = load_cube(src_path)
    axis = np.linspace(0, 1, out_size)
    b, g, r = np.meshgrid(axis, axis, axis, indexing="ij")
    srgb = np.stack([r, g, b], axis=-1)          # (B,G,R,3) cube order
    linear = (srgb ** 1.35) * exposure  # flatten Sony JPEG tone curve before Fuji LUT
    result = np.clip(sample(lut, size, linear), 0, 1)
    with open(out_path, "w") as f:
        f.write(f'TITLE "{os.path.basename(out_path)}"\n')
        f.write(f"LUT_3D_SIZE {out_size}\n")
        for px in result.reshape(-1, 3):
            f.write(f"{px[0]:.6f} {px[1]:.6f} {px[2]:.6f}\n")
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=os.path.expanduser(
        "~/workspace/fuji-profiles-src/cube lut"))
    ap.add_argument("--out", default=os.path.expanduser(
        "~/workspace/fuji-zve10/cubes_v2"))
    ap.add_argument("--exposure", type=float, default=1.0,
                    help="linear exposure trim before the LUT")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    for key, name in LOOKS.items():
        src = os.path.join(args.src, f"{key}_sRGB.cube")
        if not os.path.exists(src):
            print("skip (missing):", src)
            continue
        out = os.path.join(args.out, f"FujiOrig_{name}.cube")
        res = adapt(src, out, exposure=args.exposure)
        mid = res[16, 16, 16]
        print(f"{name:18s} -> {out}  mid-gray out={mid.round(3)}")


if __name__ == "__main__":
    main()

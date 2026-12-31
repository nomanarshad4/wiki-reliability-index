"""
Renders a bespoke, high-resolution editorial hero artwork for Slide 1 matching the
exact Atelier Ruo aesthetic (Images 1 & 3):
  - Seamless warm sand-stone background (#CEBCA9)
  - Textured speckled stoneware sphere inspired by the Wikipedia puzzle globe
    (clean longitude/latitude & interlocking puzzle-seam relief lines)
  - Glossy dripping copper-turquoise ceramic glaze (#289695) cascading over the crown
    with soft studio specular highlights
  - Minimalist dark-espresso / inlaid-teal semi-protection padlock emblem on the face
  - Soft warm directional shadow underneath

Output: presentation/assets/hero_wikipedia_stoneware.png (1800x1800 @ 300 DPI)
"""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Arc, Circle, Ellipse, FancyBboxPatch, PathPatch, Polygon
from matplotlib.path import Path as MplPath
from PIL import Image, ImageDraw, ImageFilter

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ASSET_DIR = PROJECT_ROOT / "presentation" / "assets"
OUT_PATH = ASSET_DIR / "hero_wikipedia_stoneware.png"


def render_hero() -> None:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    W, H = 1800, 1800
    # Base canvas exact match to Slide 1 warm sand background (#CEBCA9)
    bg_rgb = np.array([0xCE, 0xBC, 0xA9], dtype=np.float32)

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy, R = 940.0, 910.0, 680.0

    # Subtle ambient lighting gradient across backdrop (brighter top-left like Atelier Ruo Image 1)
    grad = ((W - xx) / W * 0.55 + (H - yy) / H * 0.45) - 0.5
    canvas = np.clip(bg_rgb[None, None, :] + grad[:, :, None] * 14.0, 0, 255)

    # Soft cast shadow beneath the stoneware globe (rendered on transparent RGBA)
    sh_dx = (xx - (cx + 35.0)) / (R * 0.90)
    sh_dy = (yy - (cy + R * 0.92)) / (R * 0.15)
    sh_d2 = sh_dx ** 2 + sh_dy ** 2
    shadow_alpha = np.exp(-sh_d2 * 2.5) * 0.28
    shadow_col = np.array([0x3B, 0x1D, 0x0E], dtype=np.float32)

    # 3D-shaded speckled unglazed stoneware sphere
    dx = (xx - cx) / R
    dy = (yy - cy) / R
    r2 = dx ** 2 + dy ** 2
    inside = r2 <= 1.0
    dz = np.sqrt(np.clip(1.0 - r2, 0.0, 1.0))

    # Directional studio light from upper-left
    lx, ly, lz = -0.48, -0.45, 0.75
    lnorm = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / lnorm, ly / lnorm, lz / lnorm
    ndotl = np.clip(dx * lx + dy * ly + dz * lz, 0.0, 1.0)
    bounce = np.clip(dx * 0.35 + dy * 0.5 + dz * 0.2, 0.0, 1.0) * 0.14
    ribs = np.sin(dy * 38.0) * 0.028

    clay_lit = np.array([0xE3, 0xCF, 0xB8], dtype=np.float32)
    clay_mid = np.array([0xC8, 0xAF, 0x95], dtype=np.float32)
    clay_dark = np.array([0x7A, 0x5B, 0x45], dtype=np.float32)

    shade = np.clip(0.28 + 0.78 * (ndotl ** 0.85) + bounce + ribs, 0.0, 1.08)
    sphere_col = np.where(
        shade[:, :, None] > 0.55,
        clay_mid[None, None, :] + (clay_lit - clay_mid)[None, None, :] * np.clip((shade[:, :, None] - 0.55) / 0.50, 0, 1),
        clay_dark[None, None, :] + (clay_mid - clay_dark)[None, None, :] * np.clip(shade[:, :, None] / 0.55, 0, 1),
    )

    rng = np.random.default_rng(42)
    noise = rng.random((H, W))
    speckle_dark = (noise > 0.991) & inside
    speckle_med = (noise > 0.978) & (noise <= 0.991) & inside
    sphere_col[speckle_dark] = np.array([0x3B, 0x1D, 0x0E], dtype=np.float32)
    sphere_col[speckle_med] = sphere_col[speckle_med] * 0.78

    lat = np.arcsin(np.clip(dy, -1.0, 1.0))
    lon = np.arctan2(dx, np.clip(dz, 1e-4, 1.0))

    seam_mask = np.zeros((H, W), dtype=bool)
    for lat0 in [-0.62, -0.20, 0.22, 0.64]:
        wave = 0.025 * np.sin(lon * 6.0)
        seam_mask |= (np.abs(lat - (lat0 + wave)) < 0.0085) & inside
    for lon0 in [-1.05, -0.52, 0.0, 0.52, 1.05]:
        wave = 0.022 * np.sin(lat * 6.5)
        seam_mask |= (np.abs(lon - (lon0 + wave)) < 0.0095) & inside
    sphere_col[seam_mask] = sphere_col[seam_mask] * 0.64

    dist_px = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    edge_alpha = np.clip((R - dist_px + 1.5) / 3.0, 0.0, 1.0)

    # Glossy dripping Copper-Turquoise ceramic glaze crown
    angle_x = (xx - cx) / R
    drip_y = (
        -0.36
        + 0.22 * np.exp(-((angle_x + 0.68) / 0.12) ** 2)
        + 0.44 * np.exp(-((angle_x + 0.32) / 0.10) ** 2)
        + 0.30 * np.exp(-((angle_x - 0.04) / 0.11) ** 2)
        + 0.52 * np.exp(-((angle_x - 0.36) / 0.095) ** 2)
        + 0.24 * np.exp(-((angle_x - 0.72) / 0.11) ** 2)
        + 0.04 * np.sin(angle_x * 16.0)
    )
    glaze_dist = (drip_y - dy) * R
    glaze_alpha = np.clip(glaze_dist / 4.5, 0.0, 1.0) * edge_alpha

    hx, hy, hz = lx, ly, lz + 1.0
    hnorm = math.sqrt(hx * hx + hy * hy + hz * hz)
    hx, hy, hz = hx / hnorm, hy / hnorm, hz / hnorm
    spec = np.clip(dx * hx + dy * hy + dz * hz, 0.0, 1.0) ** 28.0
    drip_rim = np.exp(-((glaze_dist - 12.0) / 14.0) ** 2) * 0.28

    glaze_deep = np.array([0x16, 0x4E, 0x4D], dtype=np.float32)
    glaze_mid = np.array([0x28, 0x96, 0x95], dtype=np.float32)
    glaze_hi = np.array([0x9D, 0xE6, 0xE2], dtype=np.float32)

    g_shade = np.clip(0.22 + 0.82 * (ndotl ** 0.75), 0.0, 1.0)
    glaze_col = glaze_deep[None, None, :] + (glaze_mid - glaze_deep)[None, None, :] * g_shade[:, :, None]
    glaze_col = np.clip(
        glaze_col
        + (glaze_hi - glaze_col) * np.clip(spec[:, :, None] * 0.92 + drip_rim[:, :, None] * 0.45, 0.0, 0.95),
        0,
        255,
    )

    rim_shadow = np.exp(-((glaze_dist + 9.0) / 11.0) ** 2) * (glaze_dist < 0) * edge_alpha * 0.26
    body_rgb = sphere_col * (1 - rim_shadow[:, :, None]) + shadow_col[None, None, :] * rim_shadow[:, :, None]
    body_rgb = body_rgb * (1 - glaze_alpha[:, :, None]) + glaze_col * glaze_alpha[:, :, None]

    # Alpha-composite sphere cleanly over transparent cast shadow (ZERO rectangular backdrop seam!)
    out_a = edge_alpha + shadow_alpha * (1.0 - edge_alpha)
    safe_a = np.where(out_a > 1e-5, out_a, 1.0)
    out_rgb = (body_rgb * edge_alpha[:, :, None] + shadow_col[None, None, :] * (shadow_alpha * (1.0 - edge_alpha))[:, :, None]) / safe_a[:, :, None]

    rgba = np.dstack([np.clip(out_rgb, 0, 255), np.clip(out_a * 255.0, 0, 255)]).astype(np.uint8)
    img = Image.fromarray(rgba, mode="RGBA")

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    mx, my = int(cx + 15), int(cy + 145)
    mr = 148
    d.ellipse([mx - mr + 8, my - mr + 12, mx + mr + 8, my + mr + 12], fill=(59, 29, 14, 70))
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(59, 24, 11, 245), outline=(233, 223, 212, 235), width=8)
    d.ellipse([mx - mr + 16, my - mr + 16, mx + mr - 16, my + mr - 16], outline=(40, 150, 149, 200), width=4)
    sh_w, sh_h = 42, 46
    d.arc([mx - sh_w, my - 72, mx + sh_w, my + 12], start=180, end=360, fill=(242, 231, 219, 255), width=14)
    d.line([mx - sh_w + 7, my - 30, mx - sh_w + 7, my - 6], fill=(242, 231, 219, 255), width=14)
    d.line([mx + sh_w - 7, my - 30, mx + sh_w - 7, my - 6], fill=(242, 231, 219, 255), width=14)
    d.rounded_rectangle([mx - 62, my - 12, mx + 62, my + 78], radius=16, fill=(242, 231, 219, 255))
    d.ellipse([mx - 14, my + 12, mx + 14, my + 40], fill=(40, 150, 149, 255))
    d.polygon([(mx - 7, my + 32), (mx + 7, my + 32), (mx + 11, my + 60), (mx - 11, my + 60)], fill=(40, 150, 149, 255))

    img = Image.alpha_composite(img, overlay)
    img.save(OUT_PATH)
    print(f"Saved seamless RGBA stoneware hero artwork: {OUT_PATH} ({img.size})")

    # Also render a seamless, zero-seam bottom-left cream cloud PNG (matching reference Image 4!)
    CW, CH = 1800, 720
    cloud = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cloud)
    ivory = (0xF5, 0xEE, 0xE6, 255)
    # Smooth organic puff union — ZERO internal seams or oval shadows!
    puffs = [
        (-280, 130, 560, 960),
        (210, 85, 1080, 980),
        (760, 235, 1490, 960),
        (1240, 420, 1780, 960),
        (0, 420, 1740, 720),
    ]
    for box in puffs:
        cd.ellipse(box, fill=ivory)
    cloud_path = ASSET_DIR / "bottom_left_cloud.png"
    cloud.save(cloud_path)
    print(f"Saved seamless RGBA cloud asset: {cloud_path} ({cloud.size})")


if __name__ == "__main__":
    render_hero()

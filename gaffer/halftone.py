"""Halftone shadow pass for Gaffer renders.

Applied to rendered PNGs after the fact, so it is not live in the viewport.

Shadow mask: Render Still renders a second, key-only pass (fill, rim and world
off, film background transparent). A pixel counts as shadow when the key-only
pass is dark there and the pixel belongs to a surface (alpha > 0.5). Dots
therefore land on cast shadows and on the shadow side of forms, and not on
the backdrop or on dark materials that the key light still reaches.

Dots: the image is split into square cells. Each cell's average shadow amount
sets the area of an ink dot, so dots grow with the shadow.
"""

import numpy as np

LUMA = np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)


def shadow_amount(key_rgb, key_alpha, threshold):
    """Per-pixel shadow amount from the key-only pass.

    0 where the key light reaches, 1 where it is black. Zero off surfaces
    (alpha <= 0.5), so the backdrop never gets dots.
    """
    lum = np.asarray(key_rgb, dtype=np.float32) @ LUMA
    threshold = max(float(threshold), 1e-6)
    amount = np.clip((threshold - lum) / threshold, 0.0, 1.0)
    return (amount * (np.asarray(key_alpha) > 0.5)).astype(np.float32)


def apply_halftone(rgb, shadow, cell, amount, ink=0.35):
    """Return a new float32 (H, W, 3) array with halftone dots in the shadows.

    rgb:    float array (H, W, 3), values 0..1
    shadow: float array (H, W), 0 = lit, 1 = full shadow
    cell:   dot cell size in pixels
    amount: 0 = no effect, 1 = dots reach full ink strength
    ink:    brightness multiplier inside a full-strength dot
    """
    rgb = np.asarray(rgb, dtype=np.float32)
    shadow = np.asarray(shadow, dtype=np.float32)
    h, w, _ = rgb.shape
    cell = max(2, int(cell))

    gh = -(-h // cell)
    gw = -(-w // cell)
    padded = np.pad(shadow, ((0, gh * cell - h), (0, gw * cell - w)), mode="constant")
    cells = padded.reshape(gh, cell, gw, cell).mean(axis=(1, 3))

    # Dot area fraction equals the cell's mean shadow: pi * r^2 = shadow * cell^2.
    radius = cell * np.sqrt(np.clip(cells, 0.0, 1.0) / np.pi)

    yy, xx = np.mgrid[0:gh * cell, 0:gw * cell]
    ly = (yy % cell) + 0.5 - cell / 2.0
    lx = (xx % cell) + 0.5 - cell / 2.0
    r = radius[yy // cell, xx // cell]
    inside = ((lx * lx + ly * ly) <= r * r) & (r > 0.0)
    inside = inside[:h, :w] & (shadow > 0.0)

    strength = float(amount) * (1.0 - float(ink))
    factor = np.where(inside, 1.0 - strength, 1.0).astype(np.float32)
    return np.clip(rgb * factor[..., None], 0.0, 1.0)


def _read_rgba(img):
    w, h = img.size
    flat = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(flat)
    return flat.reshape(h, w, 4)


def halftone_file(beauty_path, key_path, cell_frac, threshold, amount):
    """Apply the halftone pass to beauty_path in place. Returns the cell size used.

    key_path is the key-only pass (RGBA, same size). cell_frac scales with
    image height so the dots look the same at any resolution.
    """
    import bpy

    beauty_img = bpy.data.images.load(beauty_path, check_existing=False)
    key_img = bpy.data.images.load(key_path, check_existing=False)
    try:
        if tuple(beauty_img.size) != tuple(key_img.size):
            raise ValueError("beauty and key-only passes differ in size")
        px = _read_rgba(beauty_img)
        key = _read_rgba(key_img)
        h = px.shape[0]
        cell = max(4, int(round(h * float(cell_frac))))
        shadow = shadow_amount(key[..., :3], key[..., 3], threshold)
        px[..., :3] = apply_halftone(px[..., :3], shadow, cell, amount)
        beauty_img.pixels.foreach_set(px.reshape(-1))
        beauty_img.filepath_raw = beauty_path
        beauty_img.file_format = "PNG"
        beauty_img.save()
    finally:
        bpy.data.images.remove(beauty_img)
        bpy.data.images.remove(key_img)
    return cell

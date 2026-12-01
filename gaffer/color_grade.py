"""Reference-image color grading for Gaffer."""

import bpy


def _sample_image_colors(image, max_samples=2000):
    w, h = image.size
    if w == 0 or h == 0:
        return None
    pixels = list(image.pixels[:])
    channels = 4
    step = max(1, int((w * h) / max_samples))
    r = g = b = count = 0
    brights = []
    for i in range(0, w * h, step):
        idx = i * channels
        pr, pg, pb = pixels[idx:idx + 3]
        lum = 0.2126 * pr + 0.7152 * pg + 0.0722 * pb
        r += pr; g += pg; b += pb; count += 1
        brights.append((lum, pr, pg, pb))
    if not count:
        return None
    avg = (r / count, g / count, b / count)
    brights.sort(key=lambda x: x[0])
    dark = brights[max(0, int(len(brights) * 0.1))]
    bright = brights[min(len(brights) - 1, int(len(brights) * 0.9))]
    return {
        "avg": avg,
        "dark": dark[1:4],
        "bright": bright[1:4],
    }


def grade_from_image(scene, image):
    data = _sample_image_colors(image)
    if not data:
        return False
    s = scene.gaffer
    avg = data["avg"]
    bright = data["bright"]
    dark = data["dark"]
    # world gets average mood
    s.world_color = (min(1, avg[0]), min(1, avg[1]), min(1, avg[2]))
    # key from bright, fill from avg, rim from bright-ish
    s.key_color = (min(1, bright[0]), min(1, bright[1]), min(1, bright[2]))
    s.fill_color = (min(1, avg[0] * 0.9), min(1, avg[1] * 0.9), min(1, avg[2] * 0.9))
    s.rim_color = (min(1, (bright[0] + avg[0]) / 2), min(1, (bright[1] + avg[1]) / 2), min(1, (bright[2] + avg[2]) / 2))
    lum = 0.2126 * avg[0] + 0.7152 * avg[1] + 0.0722 * avg[2]
    s.world_strength = max(0.1, min(2.0, 0.3 + lum))
    s.contrast = max(0.6, min(2.0, 1.0 + (data["bright"][0] - data["dark"][0]) * 0.8))
    return True

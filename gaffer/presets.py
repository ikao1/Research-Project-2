"""Built-in Gaffer lighting looks and shadow styles.

A scenario (look) sets the world and the key/fill/rim lights: colors,
energies and positions. A shadow style sets how those lights cast shadows:
penumbra softness, edge filtering, and which lights cast at all. The two are
independent, so any look works with any shadow style.
"""

import math

# Each scenario defines world + rig values. All values are plain numbers/lists
# so they can be stored in properties and driven by GUI.
SCENARIOS = {
    # --- Classic looks -------------------------------------------------
    "GOLDEN_HOUR": {
        "label": "Golden Hour",
        "world_color": (1.0, 0.62, 0.32),
        "world_strength": 0.6,
        "env_mix": 0.0,
        "contrast": 1.15,
        "rotation": math.radians(25),
        "key": {"energy": 1200, "color": (1.0, 0.72, 0.45), "pos": (3.0, -3.0, 2.5)},
        "fill": {"energy": 250, "color": (1.0, 0.85, 0.7), "pos": (-3.0, -1.5, 1.5)},
        "rim": {"energy": 500, "color": (1.0, 0.55, 0.25), "pos": (-1.0, 3.5, 2.5)},
    },
    "NEON_NIGHT": {
        "label": "Neon Night",
        "world_color": (0.02, 0.03, 0.08),
        "world_strength": 0.15,
        "env_mix": 0.0,
        "contrast": 1.4,
        "rotation": math.radians(0),
        "key": {"energy": 900, "color": (0.2, 0.45, 1.0), "pos": (2.5, -2.5, 2.0)},
        "fill": {"energy": 300, "color": (1.0, 0.1, 0.6), "pos": (-2.5, -1.0, 1.0)},
        "rim": {"energy": 700, "color": (0.1, 1.0, 0.8), "pos": (-0.5, 3.0, 2.5)},
    },
    "SOFT_STUDIO": {
        "label": "Soft Studio",
        "world_color": (0.9, 0.93, 1.0),
        "world_strength": 0.8,
        "env_mix": 0.0,
        "contrast": 0.85,
        "rotation": 0.0,
        "key": {"energy": 800, "color": (1.0, 0.98, 0.95), "pos": (2.5, -2.5, 3.0)},
        "fill": {"energy": 450, "color": (0.95, 0.97, 1.0), "pos": (-2.8, -1.5, 2.0)},
        "rim": {"energy": 350, "color": (1.0, 1.0, 1.0), "pos": (-1.0, 3.0, 3.0)},
    },
    "OVERCAST": {
        "label": "Overcast",
        "world_color": (0.65, 0.7, 0.78),
        "world_strength": 1.1,
        "env_mix": 0.0,
        "contrast": 0.75,
        "rotation": 0.0,
        "key": {"energy": 500, "color": (0.82, 0.87, 0.95), "pos": (2.0, -2.0, 3.5)},
        "fill": {"energy": 350, "color": (0.78, 0.83, 0.92), "pos": (-2.0, -1.0, 2.5)},
        "rim": {"energy": 180, "color": (0.85, 0.9, 1.0), "pos": (-0.5, 2.5, 3.0)},
    },
    "DRAMATIC": {
        "label": "Dramatic",
        "world_color": (0.01, 0.01, 0.02),
        "world_strength": 0.05,
        "env_mix": 0.0,
        "contrast": 1.6,
        "rotation": 0.0,
        "key": {"energy": 1800, "color": (1.0, 0.95, 0.88), "pos": (3.5, -1.5, 2.5)},
        "fill": {"energy": 60, "color": (0.6, 0.7, 1.0), "pos": (-3.0, -2.0, 1.0)},
        "rim": {"energy": 900, "color": (0.9, 0.95, 1.0), "pos": (-1.5, 3.5, 2.0)},
    },
    "MOONLIT": {
        "label": "Moonlit",
        "world_color": (0.02, 0.04, 0.1),
        "world_strength": 0.25,
        "env_mix": 0.0,
        "contrast": 1.25,
        "rotation": math.radians(-20),
        "key": {"energy": 700, "color": (0.55, 0.7, 1.0), "pos": (2.0, -3.0, 3.5)},
        "fill": {"energy": 120, "color": (0.3, 0.35, 0.6), "pos": (-2.5, -1.0, 1.5)},
        "rim": {"energy": 450, "color": (0.7, 0.8, 1.0), "pos": (-1.0, 3.0, 2.8)},
    },

    # --- Stylized looks ------------------------------------------------
    "CARTOON_DAY": {
        "label": "Cartoon - Day",
        "world_color": (0.45, 0.75, 1.0),
        "world_strength": 0.9,
        "env_mix": 0.0,
        "contrast": 1.15,
        "rotation": 0.0,
        "key": {"energy": 1200, "color": (1.0, 0.95, 0.82), "pos": (2.5, -2.5, 3.0)},
        "fill": {"energy": 350, "color": (0.7, 0.85, 1.0), "pos": (-2.5, -1.5, 2.0)},
        "rim": {"energy": 400, "color": (0.9, 0.97, 1.0), "pos": (-1.0, 3.0, 2.5)},
    },
    "CARTOON_SUNSET": {
        "label": "Cartoon - Sunset",
        "world_color": (1.0, 0.55, 0.5),
        "world_strength": 0.7,
        "env_mix": 0.0,
        "contrast": 1.2,
        "rotation": math.radians(60),
        "key": {"energy": 1100, "color": (1.0, 0.6, 0.3), "pos": (3.5, -2.0, 1.2)},
        "fill": {"energy": 300, "color": (0.55, 0.4, 0.9), "pos": (-3.0, -1.5, 1.5)},
        "rim": {"energy": 450, "color": (1.0, 0.5, 0.7), "pos": (-1.0, 3.0, 2.0)},
    },
    "ANIME_FLAT": {
        "label": "Anime - Flat",
        "world_color": (0.85, 0.9, 1.0),
        "world_strength": 1.2,
        "env_mix": 0.0,
        "contrast": 0.8,
        "rotation": 0.0,
        "key": {"energy": 700, "color": (1.0, 1.0, 1.0), "pos": (2.5, -2.5, 3.5)},
        "fill": {"energy": 500, "color": (0.9, 0.95, 1.0), "pos": (-2.5, -1.5, 3.0)},
        "rim": {"energy": 250, "color": (0.6, 0.8, 1.0), "pos": (-1.0, 3.0, 3.0)},
    },
    "COMIC_POP": {
        "label": "Comic - Pop",
        "world_color": (0.2, 0.2, 0.25),
        "world_strength": 0.4,
        "env_mix": 0.0,
        "contrast": 1.5,
        "rotation": 0.0,
        "key": {"energy": 1400, "color": (1.0, 0.9, 0.2), "pos": (2.5, -2.5, 2.5)},
        "fill": {"energy": 500, "color": (0.1, 0.8, 1.0), "pos": (-2.5, -1.5, 1.5)},
        "rim": {"energy": 900, "color": (1.0, 0.15, 0.1), "pos": (-1.0, 3.0, 2.5)},
    },
    "PASTEL_DREAM": {
        "label": "Pastel - Dream",
        "world_color": (1.0, 0.8, 0.9),
        "world_strength": 1.0,
        "env_mix": 0.0,
        "contrast": 0.75,
        "rotation": 0.0,
        "key": {"energy": 600, "color": (1.0, 0.85, 0.95), "pos": (2.5, -2.5, 3.0)},
        "fill": {"energy": 450, "color": (0.8, 0.85, 1.0), "pos": (-2.8, -1.5, 2.0)},
        "rim": {"energy": 300, "color": (0.95, 0.8, 1.0), "pos": (-1.0, 3.0, 3.0)},
    },
    "NOIR": {
        "label": "Noir",
        "world_color": (0.02, 0.02, 0.02),
        "world_strength": 0.05,
        "env_mix": 0.0,
        "contrast": 1.7,
        "rotation": 0.0,
        "key": {"energy": 2000, "color": (1.0, 1.0, 1.0), "pos": (3.5, -1.0, 2.0)},
        "fill": {"energy": 40, "color": (0.5, 0.5, 0.5), "pos": (-3.0, -2.0, 1.0)},
        "rim": {"energy": 1200, "color": (1.0, 1.0, 1.0), "pos": (-1.0, 3.0, 2.5)},
    },
    "TEAL_ORANGE": {
        "label": "Teal & Orange",
        "world_color": (0.1, 0.35, 0.4),
        "world_strength": 0.4,
        "env_mix": 0.0,
        "contrast": 1.2,
        "rotation": 0.0,
        "key": {"energy": 1100, "color": (1.0, 0.55, 0.25), "pos": (2.5, -2.5, 2.5)},
        "fill": {"energy": 500, "color": (0.2, 0.7, 0.75), "pos": (-2.5, -1.5, 1.5)},
        "rim": {"energy": 600, "color": (0.3, 0.85, 0.9), "pos": (-1.0, 3.0, 2.5)},
    },
    "HORROR_GREEN": {
        "label": "Horror - Green",
        "world_color": (0.02, 0.06, 0.02),
        "world_strength": 0.1,
        "env_mix": 0.0,
        "contrast": 1.5,
        "rotation": 0.0,
        "key": {"energy": 500, "color": (0.4, 1.0, 0.3), "pos": (-1.0, -3.0, 0.4)},
        "fill": {"energy": 100, "color": (0.2, 0.5, 0.2), "pos": (-2.5, -1.5, 1.0)},
        "rim": {"energy": 300, "color": (0.5, 1.0, 0.4), "pos": (-1.0, 3.0, 1.5)},
    },
    "CANDLELIGHT": {
        "label": "Candlelight",
        "world_color": (0.25, 0.08, 0.02),
        "world_strength": 0.12,
        "env_mix": 0.0,
        "contrast": 1.35,
        "rotation": 0.0,
        "key": {"energy": 500, "color": (1.0, 0.55, 0.18), "pos": (1.5, -1.2, 1.0)},
        "fill": {"energy": 40, "color": (1.0, 0.4, 0.1), "pos": (-2.5, -1.5, 1.0)},
        "rim": {"energy": 60, "color": (0.6, 0.25, 0.05), "pos": (-1.0, 3.0, 1.5)},
    },
    "SCI_FI_ICE": {
        "label": "Sci-Fi - Ice",
        "world_color": (0.6, 0.8, 1.0),
        "world_strength": 0.5,
        "env_mix": 0.0,
        "contrast": 1.1,
        "rotation": 0.0,
        "key": {"energy": 1100, "color": (0.85, 0.95, 1.0), "pos": (2.5, -2.5, 3.0)},
        "fill": {"energy": 400, "color": (0.3, 0.9, 1.0), "pos": (-2.5, -1.5, 1.5)},
        "rim": {"energy": 800, "color": (0.5, 1.0, 1.0), "pos": (-1.0, 3.0, 2.5)},
    },
    "DESERT_NOON": {
        "label": "Desert - Noon",
        "world_color": (0.95, 0.85, 0.6),
        "world_strength": 1.2,
        "env_mix": 0.0,
        "contrast": 1.0,
        "rotation": 0.0,
        "key": {"energy": 1600, "color": (1.0, 0.95, 0.85), "pos": (0.5, -0.5, 5.0)},
        "fill": {"energy": 350, "color": (0.95, 0.75, 0.5), "pos": (-2.5, -1.5, 3.0)},
        "rim": {"energy": 200, "color": (1.0, 1.0, 0.9), "pos": (-1.0, 3.0, 3.0)},
    },
    "VINTAGE_FILM": {
        "label": "Vintage - Film",
        "world_color": (0.5, 0.45, 0.38),
        "world_strength": 0.8,
        "env_mix": 0.0,
        "contrast": 0.8,
        "rotation": 0.0,
        "key": {"energy": 800, "color": (1.0, 0.85, 0.6), "pos": (2.5, -2.5, 2.5)},
        "fill": {"energy": 300, "color": (0.7, 0.7, 0.65), "pos": (-2.5, -1.5, 2.0)},
        "rim": {"energy": 300, "color": (0.9, 0.75, 0.5), "pos": (-1.0, 3.0, 2.5)},
    },
    "STAGE_SPOT": {
        "label": "Stage - Spotlight",
        "world_color": (0.01, 0.01, 0.012),
        "world_strength": 0.05,
        "env_mix": 0.0,
        "contrast": 1.6,
        "rotation": 0.0,
        "key": {"energy": 2500, "color": (1.0, 0.97, 0.92), "pos": (0.6, -1.2, 4.5)},
        "fill": {"energy": 20, "color": (0.2, 0.2, 0.3), "pos": (-2.5, -1.5, 1.0)},
        "rim": {"energy": 400, "color": (0.4, 0.5, 1.0), "pos": (-1.0, 3.0, 2.5)},
    },
    "BLUE_HOUR": {
        "label": "Blue Hour",
        "world_color": (0.1, 0.2, 0.45),
        "world_strength": 0.5,
        "env_mix": 0.0,
        "contrast": 1.2,
        "rotation": 0.0,
        "key": {"energy": 600, "color": (0.6, 0.7, 1.0), "pos": (2.5, -2.5, 3.0)},
        "fill": {"energy": 250, "color": (1.0, 0.6, 0.4), "pos": (-2.5, -1.5, 1.2)},
        "rim": {"energy": 450, "color": (0.5, 0.6, 1.0), "pos": (-1.0, 3.0, 2.5)},
    },
    "FOREST_CANOPY": {
        "label": "Forest - Canopy",
        "world_color": (0.3, 0.5, 0.25),
        "world_strength": 0.6,
        "env_mix": 0.0,
        "contrast": 1.1,
        "rotation": math.radians(-40),
        "key": {"energy": 900, "color": (0.95, 1.0, 0.6), "pos": (-1.5, -2.5, 4.0)},
        "fill": {"energy": 350, "color": (0.5, 0.9, 0.4), "pos": (-2.5, -1.5, 2.0)},
        "rim": {"energy": 250, "color": (0.7, 1.0, 0.7), "pos": (-1.0, 3.0, 2.5)},
    },
}

SCENARIO_ITEMS = [(k, v["label"], f"Apply {v['label']} look") for k, v in SCENARIOS.items()]
DEFAULT_SCENARIO = "SOFT_STUDIO"


def get_scenario(key):
    return SCENARIOS.get(key, SCENARIOS[DEFAULT_SCENARIO])


# Per-light shadow settings.
#   size:   multiplier on the light's base area size (bigger = softer penumbra)
#   filter: shadow edge filter radius (0 = crisp edges)
#   jitter: EEVEE soft-shadow sampling on/off
#   cast:   whether this light casts shadows at all
def _light(size, filt, jitter, cast=True):
    return {"size": size, "filter": filt, "jitter": jitter, "cast": cast}


SHADOW_STYLES = {
    "SOFT": {
        "label": "Soft",
        "description": "Default soft shadows from every light",
        "key": _light(1.0, 1.0, True),
        "fill": _light(1.0, 1.0, True),
        "rim": _light(1.0, 1.0, True),
    },
    "CEL_CRISP": {
        "label": "Cel Crisp",
        "description": "Hard, crisp shadow edges for a cartoon cel look",
        "key": _light(0.3, 0.0, False),
        "fill": _light(0.3, 0.0, False),
        "rim": _light(0.3, 0.0, False),
    },
    "HARD_KEY_SOFT_FILL": {
        "label": "Hard Key, Soft Fill",
        "description": "Crisp key shadow with soft fill and rim",
        "key": _light(0.3, 0.0, False),
        "fill": _light(2.5, 2.0, True),
        "rim": _light(1.0, 1.0, True),
    },
    "KEY_ONLY": {
        "label": "Key Shadow Only",
        "description": "Only the key casts shadows; fill and rim are shadowless",
        "key": _light(0.5, 0.0, False),
        "fill": _light(1.0, 1.0, True, cast=False),
        "rim": _light(1.0, 1.0, True, cast=False),
    },
    "DIFFUSE_WRAP": {
        "label": "Diffuse Wrap",
        "description": "Very soft, wrapped shadows",
        "key": _light(2.5, 2.0, True),
        "fill": _light(2.5, 2.0, True),
        "rim": _light(2.0, 2.0, True),
    },
    "SHADOWLESS": {
        "label": "Shadowless Flat",
        "description": "No shadows at all: lights only",
        "key": _light(1.0, 1.0, True, cast=False),
        "fill": _light(1.0, 1.0, True, cast=False),
        "rim": _light(1.0, 1.0, True, cast=False),
    },
    # Halftone styles: light settings as noted, plus a halftone dot pass that
    # Render Still applies to the output file (not live in the viewport).
    #   cell:      dot cell size as a fraction of image height
    #   threshold: cells brighter than this get no dots (0..1)
    #   amount:    dot strength (0..1)
    "HALFTONE_CEL": {
        "label": "Halftone Cel",
        "description": "Crisp cel shadows plus a halftone dot pass on renders",
        "key": _light(0.3, 0.0, False),
        "fill": _light(0.3, 0.0, False),
        "rim": _light(0.3, 0.0, False),
        "halftone": {"cell": 0.016, "threshold": 0.6, "amount": 0.8},
    },
    "HALFTONE_SOFT": {
        "label": "Halftone Soft",
        "description": "Soft shadows plus a fine halftone dot pass on renders",
        "key": _light(1.0, 1.0, True),
        "fill": _light(1.0, 1.0, True),
        "rim": _light(1.0, 1.0, True),
        "halftone": {"cell": 0.010, "threshold": 0.5, "amount": 0.55},
    },
    "COMIC_HALFTONE": {
        "label": "Comic Halftone",
        "description": "Key-only crisp shadows with coarse dots on renders",
        "key": _light(0.5, 0.0, False),
        "fill": _light(1.0, 1.0, True, cast=False),
        "rim": _light(1.0, 1.0, True, cast=False),
        "halftone": {"cell": 0.03, "threshold": 0.6, "amount": 0.9},
    },
}

SHADOW_ITEMS = [(k, v["label"], v["description"]) for k, v in SHADOW_STYLES.items()]
DEFAULT_SHADOW_STYLE = "SOFT"


def get_shadow_style(key):
    return SHADOW_STYLES.get(key, SHADOW_STYLES[DEFAULT_SHADOW_STYLE])


# One-click presets: a look plus a shadow style. Picking one sets both; the
# two can still be changed independently afterwards.
PRESET_BUNDLES = {
    "CARTOON_HALFTONE": {"label": "Cartoon Halftone", "look": "CARTOON_DAY", "style": "HALFTONE_CEL"},
    "COMIC_BOOK": {"label": "Comic Book", "look": "COMIC_POP", "style": "COMIC_HALFTONE"},
    "NOIR_PRINT": {"label": "Noir Print", "look": "NOIR", "style": "HALFTONE_CEL"},
    "NEWSPRINT_VINTAGE": {"label": "Newsprint Vintage", "look": "VINTAGE_FILM", "style": "HALFTONE_SOFT"},
    "ANIME_CEL": {"label": "Anime Cel", "look": "ANIME_FLAT", "style": "CEL_CRISP"},
    "SUNSET_TOON": {"label": "Sunset Toon", "look": "CARTOON_SUNSET", "style": "CEL_CRISP"},
    "STAGE_SHADOW": {"label": "Stage Shadow", "look": "STAGE_SPOT", "style": "KEY_ONLY"},
}

PRESET_ITEMS = [("NONE", "Custom", "Pick a look and shadow style yourself")] + [
    (k, v["label"], f"{v['label']}: {SCENARIOS[v['look']]['label']} look, {SHADOW_STYLES[v['style']]['label']} shadows")
    for k, v in PRESET_BUNDLES.items()
]

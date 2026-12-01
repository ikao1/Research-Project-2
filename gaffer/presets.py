"""Built-in Gaffer lighting scenarios."""

import math

# Each scenario defines world + rig values. All values are plain numbers/lists
# so they can be stored in properties and driven by GUI.
SCENARIOS = {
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
}

SCENARIO_ITEMS = [(k, v["label"], f"Apply {v['label']} scenario") for k, v in SCENARIOS.items()]


def get_scenario(key):
    return SCENARIOS.get(key, SCENARIOS["SOFT_STUDIO"])

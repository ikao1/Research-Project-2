"""Viewport rig management for Gaffer.

The Gaffer_Rig empty owns the rig's location, rotation and scale. Move it in
the viewport (G / R / S) or from the Rig panel. Key, fill and rim are parented
to it and aim at it with Track To, so they re-aim whenever it moves. Slider
updates never write the rig's transform, so a viewport move is not reverted.
"""

import bpy
from mathutils import Vector
from .nodes import ensure_light_node, apply_light_settings
from .presets import get_shadow_style

RIG_NAME = "Gaffer_Rig"
KEY_NAME = "Gaffer_Key"
FILL_NAME = "Gaffer_Fill"
RIM_NAME = "Gaffer_Rim"

# Base area-light sizes in meters. Shadow styles scale these.
BASE_SIZE = {"key": 2.0, "fill": 3.0, "rim": 1.5}


def _link_to_scene(context, obj):
    coll = context.scene.collection
    if obj.name not in coll.objects:
        coll.objects.link(obj)


def _get_or_create_empty(context, name):
    """Return (object, created)."""
    obj = bpy.data.objects.get(name)
    if obj and obj.type == "EMPTY":
        return obj, False
    if obj:
        obj.name = obj.name + "_old"
    obj = bpy.data.objects.new(name, None)
    obj.empty_display_type = "SPHERE"
    obj.empty_display_size = 0.35
    _link_to_scene(context, obj)
    return obj, True


def _get_or_create_light(context, name, light_type="AREA"):
    obj = bpy.data.objects.get(name)
    if obj and obj.type == "LIGHT":
        if obj.data.type != light_type:
            obj.data.type = light_type
        return obj
    if obj:
        obj.name = obj.name + "_old"
    light = bpy.data.lights.new(name, light_type)
    obj = bpy.data.objects.new(name, light)
    _link_to_scene(context, obj)
    return obj


def ensure_rig(context):
    scene = context.scene
    rig, created = _get_or_create_empty(context, RIG_NAME)
    if created:
        # Place a new rig at the 3D cursor. Rebuilding an existing rig leaves
        # its position alone so viewport moves survive a Build/Refresh.
        rig.location = scene.cursor.location.copy()

    key = _get_or_create_light(context, KEY_NAME, "AREA")
    fill = _get_or_create_light(context, FILL_NAME, "AREA")
    rim = _get_or_create_light(context, RIM_NAME, "AREA")

    for obj, role in ((key, "key"), (fill, "fill"), (rim, "rim")):
        obj.data.shape = "SQUARE"
        obj.data.size = BASE_SIZE[role]
        obj.parent = rig
        ensure_light_node(obj)

    # Aim lights at the rig center via Track To constraints.
    for obj in (key, fill, rim):
        con = obj.constraints.get("GAFFER_TRACK")
        if not con:
            con = obj.constraints.new(type="TRACK_TO")
            con.name = "GAFFER_TRACK"
        con.target = rig
        con.track_axis = "TRACK_NEGATIVE_Z"
        con.up_axis = "UP_Y"

    return rig, key, fill, rim


def _temperature_tint(temperature):
    """Rough RGB tint for a color temperature. 6500 K is neutral."""
    if temperature < 6500:
        t = (6500 - temperature) / 4500.0
        return (1.0, 1.0 - 0.12 * t, 1.0 - 0.28 * t)
    t = (temperature - 6500) / 5500.0
    return (1.0 - 0.25 * t, 1.0 - 0.08 * t, 1.0)


def _set_if_changed(data, attr, value):
    """Skip no-op writes. Assigning an RNA property always triggers an update."""
    current = getattr(data, attr)
    if isinstance(value, float):
        if abs(current - value) > 1e-9:
            setattr(data, attr, value)
    elif current != value:
        setattr(data, attr, value)


def _apply_shadow_style(light_obj, role, cfg):
    _set_if_changed(light_obj.data, "size", BASE_SIZE[role] * cfg["size"])
    _set_if_changed(light_obj.data, "shadow_filter_radius", float(cfg["filter"]))
    _set_if_changed(light_obj.data, "use_shadow_jitter", bool(cfg["jitter"]))
    _set_if_changed(light_obj.data, "use_shadow", bool(cfg["cast"]))


def apply_rig(scene):
    """Push light offsets, shadow style, intensity and color temperature to the lights.

    The rig empty's transform is never written here. The lights are children
    of the rig, so the rig's scale and rotation already apply to their offsets.
    """
    s = scene.gaffer
    key = bpy.data.objects.get(KEY_NAME)
    fill = bpy.data.objects.get(FILL_NAME)
    rim = bpy.data.objects.get(RIM_NAME)
    if not all([key, fill, rim]):
        return

    key.location = Vector(s.key_offset)
    fill.location = Vector(s.fill_offset)
    rim.location = Vector(s.rim_offset)

    style = get_shadow_style(s.shadow_style)
    _apply_shadow_style(key, "key", style["key"])
    _apply_shadow_style(fill, "fill", style["fill"])
    _apply_shadow_style(rim, "rim", style["rim"])

    tint = _temperature_tint(s.temperature)
    intensity = s.intensity

    def tinted(c):
        return (c[0] * tint[0], c[1] * tint[1], c[2] * tint[2])

    apply_light_settings(key, tinted(s.key_color), s.key_energy * intensity)
    apply_light_settings(fill, tinted(s.fill_color), s.fill_energy * intensity)
    apply_light_settings(rim, tinted(s.rim_color), s.rim_energy * intensity)

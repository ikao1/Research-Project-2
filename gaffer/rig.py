"""Viewport rig management for Gaffer."""

import bpy
from mathutils import Vector
from .nodes import ensure_light_node, apply_light_settings

RIG_NAME = "Gaffer_Rig"
KEY_NAME = "Gaffer_Key"
FILL_NAME = "Gaffer_Fill"
RIM_NAME = "Gaffer_Rim"


def _get_or_create_empty(context, name):
    obj = bpy.data.objects.get(name)
    if obj and obj.type == "EMPTY":
        return obj
    if obj:
        obj.name = obj.name + "_old"
    obj = bpy.data.objects.new(name, None)
    obj.empty_display_type = "SPHERE"
    obj.empty_display_size = 0.35
    _link_to_scene(context, obj)
    return obj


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


def _link_to_scene(context, obj):
    coll = context.scene.collection
    if obj.name not in coll.objects:
        coll.objects.link(obj)


def ensure_rig(context):
    scene = context.scene
    rig = _get_or_create_empty(context, RIG_NAME)
    rig.location = scene.cursor.location.copy() if scene.cursor else Vector((0, 0, 0))

    key = _get_or_create_light(context, KEY_NAME, "AREA")
    fill = _get_or_create_light(context, FILL_NAME, "AREA")
    rim = _get_or_create_light(context, RIM_NAME, "AREA")

    for obj, size in ((key, 2.0), (fill, 3.0), (rim, 1.5)):
        obj.data.shape = "SQUARE"
        obj.data.size = size
        obj.parent = rig
        obj.rotation_euler = (0, 0, 0)
        ensure_light_node(obj)

    # Aim lights at rig center via Track To constraints
    for obj in (key, fill, rim):
        con = obj.constraints.get("GAFFER_TRACK")
        if not con:
            con = obj.constraints.new(type="TRACK_TO")
            con.name = "GAFFER_TRACK"
        con.target = rig
        con.track_axis = "TRACK_NEGATIVE_Z"
        con.up_axis = "UP_Y"

    return rig, key, fill, rim


def apply_rig(scene):
    s = scene.gaffer
    ctx_override = type("Ctx", (), {"scene": scene})()
    # Need real context-like object with scene.collection access; use bpy.context if possible
    context = bpy.context
    if context.scene != scene:
        # fallback: use bpy.context but operate on passed scene
        pass
    rig = bpy.data.objects.get(RIG_NAME)
    key = bpy.data.objects.get(KEY_NAME)
    fill = bpy.data.objects.get(FILL_NAME)
    rim = bpy.data.objects.get(RIM_NAME)
    if not all([rig, key, fill, rim]):
        return

    rig.location = s.rig_location
    rig.rotation_euler[2] = s.rig_rotation
    rig.scale = (s.rig_scale, s.rig_scale, s.rig_scale)

    key.location = Vector(s.key_offset) * s.rig_scale
    fill.location = Vector(s.fill_offset) * s.rig_scale
    rim.location = Vector(s.rim_offset) * s.rig_scale

    intensity = s.intensity
    temp_shift = s.temperature / 6500.0  # rough relative tint control
    warm = (1.0, 0.9 + 0.1 * min(temp_shift, 1.5), 0.8 + 0.2 * min(temp_shift, 1.5))
    cool = (0.8 + 0.2 * min(6500.0 / max(s.temperature, 1000), 1.5), 0.9, 1.0)
    # simple temp tint: below 6500 warm, above cool
    if s.temperature < 6500:
        t = (6500 - s.temperature) / 4500.0
        tint = (1.0, 1.0 - 0.12 * t, 1.0 - 0.28 * t)
    else:
        t = (s.temperature - 6500) / 5500.0
        tint = (1.0 - 0.25 * t, 1.0 - 0.08 * t, 1.0)

    def tint_color(c):
        return (c[0] * tint[0], c[1] * tint[1], c[2] * tint[2])

    apply_light_settings(key, tint_color(s.key_color), s.key_energy * intensity)
    apply_light_settings(fill, tint_color(s.fill_color), s.fill_energy * intensity)
    apply_light_settings(rim, tint_color(s.rim_color), s.rim_energy * intensity)

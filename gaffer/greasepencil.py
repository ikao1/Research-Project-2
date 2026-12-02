"""Grease Pencil integration for Gaffer.

Lets the Gaffer N-panel target a Grease Pencil object and drive its layers
directly - opacity, thickness, tint, blend mode and light response - without
touching the Grease Pencil layer/material editors.
"""

import bpy


BLEND_MODES = (
    ('REGULAR', 'Regular', "Normal blending"),
    ('HARDLIGHT', 'Hard Light', "Hard light blending"),
    ('ADD', 'Add', "Additive blending"),
    ('SUBTRACT', 'Subtract', "Subtractive blending"),
    ('MULTIPLY', 'Multiply', "Multiplicative blending"),
    ('DIVIDE', 'Divide', "Divisive blending"),
)


def is_grease_pencil(obj):
    return obj is not None and getattr(obj, "type", None) == "GREASEPENCIL"


def poll_gp(self, obj):
    return is_grease_pencil(obj)


def _layers(scene):
    obj = getattr(scene.gaffer, "gp_object", None)
    if not is_grease_pencil(obj):
        return None, None
    return obj, obj.data.layers


def active_layer(scene):
    obj, layers = _layers(scene)
    if not layers or not len(layers):
        return None
    idx = min(max(int(scene.gaffer.gp_layer_index), 0), len(layers) - 1)
    return layers[idx]


def apply(scene):
    """Push panel values onto the targeted Grease Pencil object/layer."""
    s = scene.gaffer
    obj = s.gp_object
    if not is_grease_pencil(obj):
        return
    obj.show_in_front = bool(s.gp_show_in_front)
    layer = active_layer(scene)
    if layer is None:
        return
    layer.opacity = float(s.gp_layer_opacity)
    layer.radius_offset = float(s.gp_stroke_radius)
    layer.tint_color = tuple(s.gp_tint_color)
    layer.tint_factor = float(s.gp_colorize)
    layer.use_lights = bool(s.gp_use_lights)
    layer.blend_mode = s.gp_blend_mode


def sync_from_object(scene):
    """Pull current object/layer values into the panel properties."""
    s = scene.gaffer
    obj = s.gp_object
    if not is_grease_pencil(obj):
        return
    obj, layers = _layers(scene)
    if layers and len(layers):
        s.gp_layer_index = min(max(int(s.gp_layer_index), 0), len(layers) - 1)
    s.gp_show_in_front = bool(obj.show_in_front)
    layer = active_layer(scene)
    if layer is None:
        return
    s.gp_layer_opacity = float(layer.opacity)
    s.gp_stroke_radius = float(layer.radius_offset)
    s.gp_tint_color = tuple(layer.tint_color)
    s.gp_colorize = float(layer.tint_factor)
    s.gp_use_lights = bool(layer.use_lights)
    s.gp_blend_mode = layer.blend_mode

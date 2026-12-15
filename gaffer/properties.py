"""Gaffer property definitions and update callbacks."""

import bpy
from bpy.props import (
    BoolProperty,
    EnumProperty,
    FloatProperty,
    FloatVectorProperty,
    IntProperty,
    PointerProperty,
    StringProperty,
    CollectionProperty,
)
from .presets import (
    SCENARIO_ITEMS,
    SHADOW_ITEMS,
    DEFAULT_SCENARIO,
    DEFAULT_SHADOW_STYLE,
    get_scenario,
)
from .nodes import apply_world_settings
from .rig import apply_rig
from .color_grade import grade_from_image
from . import greasepencil


_UPDATING = set()
_GP_UPDATING = set()


def _apply_gp(self, context):
    scene = context.scene if context and getattr(context, "scene", None) else bpy.context.scene
    if not scene:
        return
    sid = scene.as_pointer()
    if sid in _GP_UPDATING:
        return
    greasepencil.apply(scene)


def _on_gp_target(self, context):
    scene = context.scene if context and getattr(context, "scene", None) else bpy.context.scene
    if not scene:
        return
    sid = scene.as_pointer()
    _GP_UPDATING.add(sid)
    try:
        greasepencil.sync_from_object(scene)
    finally:
        _GP_UPDATING.discard(sid)
    greasepencil.apply(scene)


def _on_gp_color(self, context):
    if self.gp_colorize <= 0.001 and tuple(self.gp_tint_color) != (0.0, 0.0, 0.0):
        self.gp_colorize = 1.0
    _apply_gp(self, context)


def _apply_all(self, context):
    scene = context.scene if context and context.scene else bpy.context.scene
    if not scene:
        return
    sid = scene.as_pointer()
    if sid in _UPDATING:
        return
    s = scene.gaffer
    apply_world_settings(scene, {
        "strength": s.world_strength * s.intensity,
        "color": s.world_color,
        "env_mix": s.env_mix,
        "contrast": s.contrast,
        "rotation": s.world_rotation,
    })
    apply_rig(scene)


def _lerp(a, b, t):
    return a + (b - a) * t


def _lerp3(a, b, t):
    return (_lerp(a[0], b[0], t), _lerp(a[1], b[1], t), _lerp(a[2], b[2], t))


def _apply_preset_to_settings(s, preset, t=1.0, base=None):
    src = base or {}
    def gv(key, preset_key=None, sub=None):
        pk = preset_key or key
        pv = preset[pk] if sub is None else preset[pk][sub]
        bv = src.get(key, pv)
        if isinstance(pv, (tuple, list)):
            return _lerp3(bv, pv, t)
        return _lerp(float(bv), float(pv), t)

    s.world_color = gv("world_color")
    s.world_strength = gv("world_strength")
    s.env_mix = gv("env_mix")
    s.contrast = gv("contrast")
    s.world_rotation = gv("world_rotation", "rotation")
    s.key_energy = gv("key_energy", "key", "energy")
    s.key_color = gv("key_color", "key", "color")
    s.key_offset = gv("key_offset", "key", "pos")
    s.fill_energy = gv("fill_energy", "fill", "energy")
    s.fill_color = gv("fill_color", "fill", "color")
    s.fill_offset = gv("fill_offset", "fill", "pos")
    s.rim_energy = gv("rim_energy", "rim", "energy")
    s.rim_color = gv("rim_color", "rim", "color")
    s.rim_offset = gv("rim_offset", "rim", "pos")


def _snapshot(s):
    return {
        "world_color": tuple(s.world_color), "world_strength": s.world_strength,
        "env_mix": s.env_mix, "contrast": s.contrast, "world_rotation": s.world_rotation,
        "key_energy": s.key_energy, "key_color": tuple(s.key_color), "key_offset": tuple(s.key_offset),
        "fill_energy": s.fill_energy, "fill_color": tuple(s.fill_color), "fill_offset": tuple(s.fill_offset),
        "rim_energy": s.rim_energy, "rim_color": tuple(s.rim_color), "rim_offset": tuple(s.rim_offset),
    }


def _on_scenario(self, context):
    scene = context.scene
    s = scene.gaffer
    preset = get_scenario(s.scenario)
    sid = scene.as_pointer()
    _UPDATING.add(sid)
    try:
        _apply_preset_to_settings(s, preset, 1.0)
        s.morph = 0.0
    finally:
        _UPDATING.discard(sid)
    _apply_all(self, context)


def _on_morph(self, context):
    scene = context.scene
    s = scene.gaffer
    a = get_scenario(s.scenario)
    b = get_scenario(s.morph_target)
    sid = scene.as_pointer()
    _UPDATING.add(sid)
    try:
        # interpolate from scenario A to B
        base = {
            "world_color": a["world_color"], "world_strength": a["world_strength"],
            "env_mix": a["env_mix"], "contrast": a["contrast"], "world_rotation": a["rotation"],
            "key_energy": a["key"]["energy"], "key_color": a["key"]["color"], "key_offset": a["key"]["pos"],
            "fill_energy": a["fill"]["energy"], "fill_color": a["fill"]["color"], "fill_offset": a["fill"]["pos"],
            "rim_energy": a["rim"]["energy"], "rim_color": a["rim"]["color"], "rim_offset": a["rim"]["pos"],
        }
        _apply_preset_to_settings(s, b, s.morph, base=base)
    finally:
        _UPDATING.discard(sid)
    _apply_all(self, context)


class GafferScenario(bpy.types.PropertyGroup):
    name: StringProperty(name="Name")
    world_color: FloatVectorProperty(name="World Color", subtype='COLOR', size=3, min=0, max=1, default=(0.8, 0.8, 0.8))
    world_strength: FloatProperty(name="World Strength", default=1.0, min=0, max=20)
    env_mix: FloatProperty(name="Env Mix", default=0.0, min=0, max=1)
    contrast: FloatProperty(name="Contrast", default=1.0, min=0.1, max=3)
    world_rotation: FloatProperty(name="World Rotation", default=0.0, subtype='ANGLE')
    shadow_style: EnumProperty(name="Shadow Style", items=SHADOW_ITEMS, default=DEFAULT_SHADOW_STYLE)
    intensity: FloatProperty(name="Intensity", default=1.0, min=0, max=5)
    temperature: FloatProperty(name="Temperature", default=6500, min=2000, max=12000)

    key_energy: FloatProperty(name="Key Energy", default=800, min=0, max=10000)
    key_color: FloatVectorProperty(name="Key Color", subtype='COLOR', size=3, min=0, max=1, default=(1, 1, 1))
    key_offset: FloatVectorProperty(name="Key Offset", subtype='TRANSLATION', size=3, default=(2.5, -2.5, 3.0))
    fill_energy: FloatProperty(name="Fill Energy", default=300, min=0, max=10000)
    fill_color: FloatVectorProperty(name="Fill Color", subtype='COLOR', size=3, min=0, max=1, default=(1, 1, 1))
    fill_offset: FloatVectorProperty(name="Fill Offset", subtype='TRANSLATION', size=3, default=(-2.5, -1.5, 2.0))
    rim_energy: FloatProperty(name="Rim Energy", default=300, min=0, max=10000)
    rim_color: FloatVectorProperty(name="Rim Color", subtype='COLOR', size=3, min=0, max=1, default=(1, 1, 1))
    rim_offset: FloatVectorProperty(name="Rim Offset", subtype='TRANSLATION', size=3, default=(-1, 3, 3))


class GafferSettings(bpy.types.PropertyGroup):
    scenario: EnumProperty(
        name="Scenario",
        items=SCENARIO_ITEMS,
        default="SOFT_STUDIO",
        update=_on_scenario,
    )
    shadow_style: EnumProperty(
        name="Shadow Style",
        items=SHADOW_ITEMS,
        default=DEFAULT_SHADOW_STYLE,
        update=_apply_all,
    )
    intensity: FloatProperty(name="Intensity", default=1.0, min=0.0, max=5.0, update=_apply_all)
    temperature: FloatProperty(name="Temperature", default=6500.0, min=2000.0, max=12000.0, update=_apply_all)
    contrast: FloatProperty(name="Contrast", default=1.0, min=0.1, max=3.0, update=_apply_all)

    world_color: FloatVectorProperty(name="World Color", subtype='COLOR', size=3, min=0.0, max=1.0, default=(0.9, 0.93, 1.0), update=_apply_all)
    world_strength: FloatProperty(name="World Strength", default=0.8, min=0.0, max=20.0, update=_apply_all)
    world_rotation: FloatProperty(name="World Rotation", default=0.0, subtype='ANGLE', update=_apply_all)
    env_mix: FloatProperty(name="Env/Sky Mix", default=0.0, min=0.0, max=1.0, update=_apply_all)

    key_energy: FloatProperty(name="Key Energy", default=800.0, min=0.0, max=10000.0, update=_apply_all)
    key_color: FloatVectorProperty(name="Key Color", subtype='COLOR', size=3, min=0, max=1, default=(1, 0.98, 0.95), update=_apply_all)
    key_offset: FloatVectorProperty(name="Key Offset", subtype='TRANSLATION', size=3, default=(2.5, -2.5, 3.0), update=_apply_all)

    fill_energy: FloatProperty(name="Fill Energy", default=450.0, min=0.0, max=10000.0, update=_apply_all)
    fill_color: FloatVectorProperty(name="Fill Color", subtype='COLOR', size=3, min=0, max=1, default=(0.95, 0.97, 1.0), update=_apply_all)
    fill_offset: FloatVectorProperty(name="Fill Offset", subtype='TRANSLATION', size=3, default=(-2.8, -1.5, 2.0), update=_apply_all)

    rim_energy: FloatProperty(name="Rim Energy", default=350.0, min=0.0, max=10000.0, update=_apply_all)
    rim_color: FloatVectorProperty(name="Rim Color", subtype='COLOR', size=3, min=0, max=1, default=(1, 1, 1), update=_apply_all)
    rim_offset: FloatVectorProperty(name="Rim Offset", subtype='TRANSLATION', size=3, default=(-1.0, 3.0, 3.0), update=_apply_all)

    saved_scenarios: CollectionProperty(type=GafferScenario)
    saved_index: IntProperty(name="Saved Scenario Index", default=0)

    ref_image: PointerProperty(name="Reference Image", type=bpy.types.Image)
    morph_target: EnumProperty(name="Morph Target", items=SCENARIO_ITEMS, default="NEON_NIGHT")
    morph: FloatProperty(name="Morph", default=0.0, min=0.0, max=1.0, update=lambda self, ctx: _on_morph(self, ctx))

    # --- Grease Pencil controls ---
    gp_object: PointerProperty(
        name="Grease Pencil",
        type=bpy.types.Object,
        poll=greasepencil.poll_gp,
        update=_on_gp_target,
    )
    gp_layer_index: IntProperty(name="Layer", default=0, min=0, update=_apply_gp)
    gp_layer_opacity: FloatProperty(name="Opacity", default=1.0, min=0.0, max=1.0, update=_apply_gp)
    gp_stroke_radius: FloatProperty(name="Thickness Offset", default=0.0, min=-10.0, max=10.0, update=_apply_gp)
    gp_tint_color: FloatVectorProperty(name="Stroke Color", subtype='COLOR', size=3, min=0.0, max=1.0, default=(1.0, 1.0, 1.0), update=_on_gp_color)
    gp_colorize: FloatProperty(name="Colorize", description="How strongly the stroke color tints the layer", default=1.0, min=0.0, max=1.0, update=_apply_gp)
    gp_use_lights: BoolProperty(name="Use Lights", description="Let the Gaffer light rig shade the strokes", default=True, update=_apply_gp)
    gp_blend_mode: EnumProperty(name="Blend Mode", items=greasepencil.BLEND_MODES, default='REGULAR', update=_apply_gp)
    gp_show_in_front: BoolProperty(name="Show In Front", default=True, update=_apply_gp)


# --- Reset -----------------------------------------------------------------
# Each section resets only its own settings to the default look. The Scenario
# Library is saved data and is never reset.

RESET_SECTIONS = ("world", "rig", "lights", "morph", "grease_pencil")


def reset_world(scene):
    s = scene.gaffer
    look = get_scenario(DEFAULT_SCENARIO)
    s.world_color = look["world_color"]
    s.world_strength = look["world_strength"]
    s.world_rotation = look["rotation"]
    s.env_mix = look["env_mix"]


def reset_rig(scene):
    rig = bpy.data.objects.get("Gaffer_Rig")
    if rig is not None:
        rig.location = (0.0, 0.0, 0.0)
        rig.rotation_euler = (0.0, 0.0, 0.0)
        rig.scale = (1.0, 1.0, 1.0)


def reset_lights(scene):
    s = scene.gaffer
    look = get_scenario(DEFAULT_SCENARIO)
    for role in ("key", "fill", "rim"):
        setattr(s, f"{role}_energy", look[role]["energy"])
        setattr(s, f"{role}_color", look[role]["color"])
        setattr(s, f"{role}_offset", look[role]["pos"])


def reset_morph(scene):
    s = scene.gaffer
    s.morph_target = s.bl_rna.properties["morph_target"].default
    if s.morph != 0.0:
        s.morph = 0.0


def reset_grease_pencil(scene):
    s = scene.gaffer
    s.gp_layer_opacity = 1.0
    s.gp_stroke_radius = 0.0
    s.gp_tint_color = (1.0, 1.0, 1.0)
    s.gp_colorize = 1.0
    s.gp_use_lights = True
    s.gp_blend_mode = 'REGULAR'
    s.gp_show_in_front = True


_SECTION_RESETS = {
    "world": reset_world,
    "rig": reset_rig,
    "lights": reset_lights,
    "morph": reset_morph,
    "grease_pencil": reset_grease_pencil,
}


def reset_section(scene, section):
    _SECTION_RESETS[section](scene)
    _apply_all(None, bpy.context)


def reset_all(scene):
    s = scene.gaffer
    # The default look also sets the world, rig and light values.
    s.scenario = DEFAULT_SCENARIO
    s.shadow_style = DEFAULT_SHADOW_STYLE
    s.intensity = 1.0
    s.temperature = 6500.0
    for section in RESET_SECTIONS:
        reset_section(scene, section)


CLASSES = (GafferScenario, GafferSettings)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    bpy.types.Scene.gaffer = PointerProperty(type=GafferSettings)


def unregister():
    if hasattr(bpy.types.Scene, "gaffer"):
        del bpy.types.Scene.gaffer
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)

import os, sys
repo = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if repo not in sys.path:
    sys.path.insert(0, repo)

import bpy
import addon_utils
import importlib
import gaffer

try:
    addon_utils.disable('gaffer', default_set=False)
except Exception:
    pass
importlib.reload(gaffer)
gaffer.register()


def sock(node, identifier):
    for so in node.inputs:
        if so.identifier == identifier:
            return so
    for so in node.outputs:
        if so.identifier == identifier:
            return so
    raise KeyError(identifier)


def close(a, b, tol=0.01):
    return abs(a - b) <= tol


scene = bpy.context.scene
res = bpy.ops.gaffer.build()
assert res == {'FINISHED'}, res
s = scene.gaffer

# --- scenario -> lights -------------------------------------------------
s.scenario = 'NEON_NIGHT'
assert close(s.key_energy, 900, 0.1)
world = scene.world
assert world and world.node_tree
nt = world.node_tree
for n in ['GAFFER_BACKGROUND', 'GAFFER_ENV_MIX', 'GAFFER_CONTRAST', 'GAFFER_CLAMP', 'GAFFER_COLOR', 'GAFFER_SKY']:
    assert n in nt.nodes, n
bg = nt.nodes['GAFFER_BACKGROUND']
assert close(bg.inputs['Strength'].default_value, 0.15 * s.intensity, 0.02)

# --- intensity drives world strength -----------------------------------
s.intensity = 2.0
assert close(bg.inputs['Strength'].default_value, 0.15 * 2.0, 0.02)
s.intensity = 1.0

# --- world color reaches the background (v0.2 bug: sky overrode it) -----
s.env_mix = 0.0
s.world_color = (0.1, 0.2, 0.3)
mix = nt.nodes['GAFFER_ENV_MIX']
a_link = sock(mix, 'A_Color').links
assert len(a_link) == 1 and a_link[0].from_node.name == 'GAFFER_COLOR', 'mix A must come from the color node'
assert len(sock(mix, 'B_Color').links) == 1 and sock(mix, 'B_Color').links[0].from_node.name == 'GAFFER_SKY'
color_node = nt.nodes['GAFFER_COLOR']
assert close(color_node.outputs['Color'].default_value[0], 0.1, 0.001)
assert close(color_node.outputs['Color'].default_value[2], 0.3, 0.001)
bg_src = bg.inputs['Color'].links[0].from_node
assert bg_src.name == 'GAFFER_CLAMP', 'background color must come through the clamp'

# --- world rotation drives the sky ---------------------------------------
s.world_rotation = 0.5
assert close(nt.nodes['GAFFER_SKY'].sun_rotation, 0.5, 1e-4)
s.world_rotation = 0.0

# --- contrast is a real contrast (pivot 0.5), identity at 1.0 ----------
con = nt.nodes['GAFFER_CONTRAST']
s.contrast = 1.0
assert close(con.inputs[1].default_value[0], 1.0, 0.001)
assert close(con.inputs[2].default_value[0], 0.0, 0.001)
s.contrast = 1.5
k = con.inputs[1].default_value[0]
off = con.inputs[2].default_value[0]
assert close(k, 1.5, 0.001) and close(off, -0.25, 0.001)  # (x-0.5)*1.5+0.5 = 1.5x - 0.25
s.contrast = 1.0

# --- rig: sliders must not snap the rig back ---------------------------
rig = bpy.data.objects['Gaffer_Rig']
for n in ['Gaffer_Key', 'Gaffer_Fill', 'Gaffer_Rim']:
    o = bpy.data.objects.get(n)
    assert o is not None, n
    assert o.parent == rig, f"{n} must be parented to the rig"
    assert any(c.type == 'TRACK_TO' for c in o.constraints), f"{n} must aim at the rig"
key = bpy.data.objects['Gaffer_Key']
assert key.data.node_tree and 'GAFFER_EMISSION' in key.data.node_tree.nodes

rig.location = (1.0, 2.0, 0.5)
rig.rotation_euler = (0.0, 0.0, 0.4)
s.intensity = 1.5
s.key_energy = 700
s.temperature = 4000
assert all(close(a, b, 1e-4) for a, b in zip(rig.location, (1.0, 2.0, 0.5))), tuple(rig.location)
assert close(rig.rotation_euler[2], 0.4, 1e-4)
s.intensity = 1.0

bpy.ops.gaffer.build()
assert all(close(a, b, 1e-4) for a, b in zip(rig.location, (1.0, 2.0, 0.5))), "rebuild must keep the rig position"

# --- scenario library ---------------------------------------------------
bpy.ops.gaffer.save_scenario(name='TestSnap')
assert len(s.saved_scenarios) >= 1
s.scenario = 'SOFT_STUDIO'
bpy.ops.gaffer.load_scenario()

# --- morph interpolates scenario A -> B ---------------------------------
s.scenario = 'GOLDEN_HOUR'
s.morph_target = 'NEON_NIGHT'
s.morph = 0.0
assert close(s.key_energy, 1200, 0.1)
s.morph = 1.0
assert close(s.key_energy, 900, 0.1)
s.morph = 0.5
assert close(s.key_energy, 1050, 0.1)
s.morph = 1.0
assert close(s.key_energy, 900, 0.1)

# --- grade from reference image ----------------------------------------
img = bpy.data.images.new('GafferTestRef', width=64, height=64, alpha=True)
img.pixels.foreach_set([0.9, 0.4, 0.1, 1.0] * (64 * 64))
s.ref_image = img
res = bpy.ops.gaffer.grade_reference()
assert res == {'FINISHED'}, res
assert s.world_color[0] > s.world_color[2] + 0.4, tuple(s.world_color)
assert s.key_color[0] > 0.8, tuple(s.key_color)
bpy.data.images.remove(img)

# --- every look applies cleanly -----------------------------------------
from gaffer.presets import SCENARIOS, SHADOW_STYLES
from gaffer.rig import BASE_SIZE

assert len(SCENARIOS) >= 20, len(SCENARIOS)
for key_name, preset in SCENARIOS.items():
    s.scenario = key_name
    assert close(s.key_energy, preset['key']['energy'], 0.1), key_name
    assert close(s.contrast, preset['contrast'], 0.001), key_name
    assert close(s.world_strength, preset['world_strength'], 0.001), key_name
    assert all(close(a, b, 1e-3) for a, b in zip(s.world_color, preset['world_color'])), key_name
    assert all(close(a, b, 1e-3) for a, b in zip(s.key_color, preset['key']['color'])), key_name
print('looks ok:', len(SCENARIOS))

# --- every shadow style sets the light flags and softness ---------------
s.scenario = 'SOFT_STUDIO'
assert len(SHADOW_STYLES) >= 6, len(SHADOW_STYLES)
for style_name, style in SHADOW_STYLES.items():
    s.shadow_style = style_name
    for role, obj_name in (('key', 'Gaffer_Key'), ('fill', 'Gaffer_Fill'), ('rim', 'Gaffer_Rim')):
        data = bpy.data.objects[obj_name].data
        cfg = style[role]
        assert close(data.size, BASE_SIZE[role] * cfg['size'], 1e-4), (style_name, role, 'size')
        assert close(data.shadow_filter_radius, cfg['filter'], 1e-4), (style_name, role, 'filter')
        assert bool(data.use_shadow_jitter) == cfg['jitter'], (style_name, role, 'jitter')
        assert bool(data.use_shadow) == cfg['cast'], (style_name, role, 'cast')
print('shadow styles ok:', len(SHADOW_STYLES))

# --- shadow style is independent of the look --------------------------
s.shadow_style = 'CEL_CRISP'
s.scenario = 'CARTOON_DAY'
assert s.shadow_style == 'CEL_CRISP'
assert close(bpy.data.objects['Gaffer_Key'].data.size, BASE_SIZE['key'] * 0.3, 1e-4)
s.scenario = 'NOIR'
assert close(bpy.data.objects['Gaffer_Key'].data.size, BASE_SIZE['key'] * 0.3, 1e-4)

# --- library round-trip keeps the shadow style -------------------------
s.shadow_style = 'KEY_ONLY'
bpy.ops.gaffer.save_scenario(name='StyleSnap')
s.shadow_style = 'SHADOWLESS'
s.saved_index = len(s.saved_scenarios) - 1
bpy.ops.gaffer.load_scenario()
assert s.shadow_style == 'KEY_ONLY', s.shadow_style
assert bpy.data.objects['Gaffer_Fill'].data.use_shadow is False

s.shadow_style = 'SOFT'
s.scenario = 'SOFT_STUDIO'

# --- Grease Pencil section is removed --------------------------------------
assert not hasattr(s, 'gp_object'), 'Grease Pencil properties must be gone'
for _gp_op in ('GAFFER_OT_gp_create', 'GAFFER_OT_gp_pick_active', 'GAFFER_OT_gp_add_layer'):
    assert not hasattr(bpy.types, _gp_op), ('Grease Pencil operator must be gone', _gp_op)
import importlib.util
assert importlib.util.find_spec('gaffer.greasepencil') is None, 'greasepencil module must be removed'
print('grease pencil removed ok')

# --- halftone math -------------------------------------------------------
import numpy as np
from gaffer.halftone import apply_halftone, shadow_amount

grey = np.full((40, 30, 3), 0.5, np.float32)
no_shadow = np.zeros((40, 30), np.float32)
full_shadow = np.ones((40, 30), np.float32)

assert np.allclose(apply_halftone(grey, no_shadow, 8, 0.8), grey), 'lit pixels must stay clean'

out_shadow = apply_halftone(grey, full_shadow, 8, 0.8)
assert out_shadow.shape == grey.shape
assert out_shadow.min() < 0.5 - 0.1, 'shadowed cells must get dots'
assert out_shadow.max() <= 0.5 + 1e-6, 'dots only darken, never brighten'

half = np.zeros((40, 30), np.float32)
half[:, :15] = 1.0
out_half = apply_halftone(grey, half, 8, 0.8)
assert np.allclose(out_half[:, 15:], grey[:, 15:]), 'unshadowed side must stay untouched'

odd = np.random.default_rng(1).random((37, 23, 3)).astype(np.float32)
odd_shadow = np.ones((37, 23), np.float32)
assert apply_halftone(odd, odd_shadow, 8, 0.8).shape == odd.shape, 'non-multiple sizes'
assert np.allclose(apply_halftone(grey, full_shadow, 8, 0.0), grey), 'amount 0 means no effect'

key_rgb = np.zeros((2, 2, 3), np.float32)
key_rgb[0, 0] = 0.9   # lit surface
key_rgb[0, 1] = 0.0   # black surface (shadow)
key_rgb[1, 0] = 0.0   # black, but off the surface (backdrop)
key_alpha = np.array([[1.0, 1.0], [0.0, 0.0]], np.float32)
amt = shadow_amount(key_rgb, key_alpha, 0.4)
assert amt[0, 0] == 0.0 and abs(amt[0, 1] - 1.0) < 1e-6, amt
assert amt[1, 0] == 0.0, 'backdrop must never be shadow'

# --- the Preset option is gone; look and shadow style are set separately --
assert not hasattr(s, 'preset'), 'the Preset option was removed'
s.scenario = 'SOFT_STUDIO'
s.shadow_style = 'SOFT'

# --- Render Still writes a file; halftone styles post-process it ---------
import tempfile
tmp_dir = tempfile.mkdtemp(prefix='gaffer_test_')
render_scene = bpy.context.scene
old_res = (render_scene.render.resolution_x, render_scene.render.resolution_y)
render_scene.render.resolution_x = 96
render_scene.render.resolution_y = 54
old_media = render_scene.render.image_settings.media_type
old_fmt = render_scene.render.image_settings.file_format

plain_path = os.path.join(tmp_dir, 'plain.png')
s.shadow_style = 'SOFT'
assert bpy.ops.gaffer.render_still(filepath=plain_path) == {'FINISHED'}
assert os.path.exists(plain_path), plain_path

halftone_path = os.path.join(tmp_dir, 'halftone.png')
s.shadow_style = 'HALFTONE_CEL'
assert bpy.ops.gaffer.render_still(filepath=halftone_path) == {'FINISHED'}
assert os.path.exists(halftone_path), halftone_path

img_plain = bpy.data.images.load(plain_path, check_existing=False)
img_half = bpy.data.images.load(halftone_path, check_existing=False)
a = np.empty(len(img_plain.pixels), np.float32); img_plain.pixels.foreach_get(a)
b = np.empty(len(img_half.pixels), np.float32); img_half.pixels.foreach_get(b)
assert a.shape == b.shape
assert not np.allclose(a, b, atol=1e-3), 'halftone style must change the output file'
bpy.data.images.remove(img_plain)
bpy.data.images.remove(img_half)

assert render_scene.render.image_settings.media_type == old_media
assert render_scene.render.image_settings.file_format == old_fmt
render_scene.render.resolution_x, render_scene.render.resolution_y = old_res
s.shadow_style = 'SOFT'

# --- scenario labels: clean names, IDs unchanged --------------------------
assert not any(' - ' in v['label'] for v in SCENARIOS.values()), 'old hyphen labels'
assert SCENARIOS['CARTOON_DAY']['label'] == 'Toon Day'

# --- icons: every name used by the panel exists in this Blender version ---
from gaffer.ui import ICONS
valid_icons = set(bpy.types.UILayout.bl_rna.functions['prop'].parameters['icon'].enum_items.keys())
bad_icons = {k: v for k, v in ICONS.items() if v not in valid_icons}
assert not bad_icons, bad_icons

# --- reset: all sections return to the default look -----------------------
from gaffer.presets import DEFAULT_SCENARIO
default_look = SCENARIOS[DEFAULT_SCENARIO]
rig_obj = bpy.data.objects['Gaffer_Rig']
s.scenario = 'NEON_NIGHT'
s.shadow_style = 'CEL_CRISP'
s.intensity = 2.0
s.temperature = 4000.0
s.key_energy = 123.0
s.world_strength = 3.0
rig_obj.location = (1.0, 2.0, 3.0)
bpy.ops.gaffer.reset_all()
assert s.scenario == DEFAULT_SCENARIO, s.scenario
assert s.shadow_style == 'SOFT', s.shadow_style
assert close(s.intensity, 1.0) and close(s.temperature, 6500.0)
assert close(s.key_energy, default_look['key']['energy'], 0.1), s.key_energy
assert close(s.world_strength, default_look['world_strength'], 1e-3), s.world_strength
assert all(close(v, 0.0, 1e-4) for v in rig_obj.location), tuple(rig_obj.location)
assert close(s.morph, 0.0)

# one section only: lights reset, world untouched
s.key_energy = 111.0
s.world_strength = 3.0
bpy.ops.gaffer.reset_section(section='lights')
assert close(s.key_energy, default_look['key']['energy'], 0.1), s.key_energy
assert close(s.world_strength, 3.0, 1e-3), 'other sections must be untouched'

# rig section moves the rig back to the origin
rig_obj.location = (1.0, 2.0, 3.0)
bpy.ops.gaffer.reset_section(section='rig')
assert all(close(v, 0.0, 1e-4) for v in rig_obj.location), tuple(rig_obj.location)


# the scenario library survives a reset
saved_before = len(s.saved_scenarios)
bpy.ops.gaffer.reset_all()
assert len(s.saved_scenarios) == saved_before, 'reset must not delete saved looks'
print('reset ok')

# --- scenario library: Load restores every saved field -------------------
s.scenario = 'SOFT_STUDIO'
s.shadow_style = 'HARD_KEY_SOFT_FILL'
s.intensity = 1.25
s.temperature = 5200.0
s.contrast = 1.1
s.world_color = (0.2, 0.4, 0.6)
s.world_strength = 1.7
s.world_rotation = 0.3
s.key_energy = 640.0
s.key_color = (1.0, 0.5, 0.25)
s.key_offset = (1.5, -2.0, 2.2)
s.fill_energy = 210.0
s.rim_energy = 333.0
bpy.ops.gaffer.save_scenario(name='LoadCheck')
load_idx = len(s.saved_scenarios) - 1
assert s.saved_index == load_idx

# move everything away from the snapshot
s.scenario = 'NOIR'
s.shadow_style = 'SHADOWLESS'
s.intensity = 0.4
s.temperature = 9000.0
s.world_strength = 0.2
s.key_energy = 10.0

s.saved_index = load_idx
assert bpy.ops.gaffer.load_scenario() == {'FINISHED'}
assert close(s.intensity, 1.25, 1e-4), s.intensity
assert close(s.temperature, 5200.0, 1e-2), s.temperature
assert close(s.contrast, 1.1, 1e-4), s.contrast
assert all(close(a, b, 1e-4) for a, b in zip(s.world_color, (0.2, 0.4, 0.6))), tuple(s.world_color)
assert close(s.world_strength, 1.7, 1e-4), s.world_strength
assert close(s.world_rotation, 0.3, 1e-4), s.world_rotation
assert close(s.key_energy, 640.0, 1e-3), s.key_energy
assert all(close(a, b, 1e-4) for a, b in zip(s.key_color, (1.0, 0.5, 0.25))), tuple(s.key_color)
assert all(close(a, b, 1e-4) for a, b in zip(s.key_offset, (1.5, -2.0, 2.2))), tuple(s.key_offset)
assert close(s.fill_energy, 210.0, 1e-3), s.fill_energy
assert close(s.rim_energy, 333.0, 1e-3), s.rim_energy
assert s.shadow_style == 'HARD_KEY_SOFT_FILL', s.shadow_style
assert s.scenario == 'SOFT_STUDIO', s.scenario

# the scene follows the loaded values, not only the panel
key_data = bpy.data.objects['Gaffer_Key'].data
assert close(key_data.energy, 640.0 * 1.25, 1e-2), key_data.energy
assert close(key_data.size, BASE_SIZE['key'] * 0.3, 1e-4), key_data.size
assert bpy.data.objects['Gaffer_Fill'].data.use_shadow is True
bg_node = bpy.context.scene.world.node_tree.nodes['GAFFER_BACKGROUND']
assert close(bg_node.inputs['Strength'].default_value, 1.7 * 1.25, 1e-3), bg_node.inputs['Strength'].default_value

# Load follows the selected row
s.scenario = 'SOFT_STUDIO'
s.intensity = 2.0
bpy.ops.gaffer.save_scenario(name='SecondSnap')
second_idx = len(s.saved_scenarios) - 1
s.saved_index = load_idx
bpy.ops.gaffer.load_scenario()
assert close(s.intensity, 1.25, 1e-4), 'first row must load its own values'
s.saved_index = second_idx
bpy.ops.gaffer.load_scenario()
assert close(s.intensity, 2.0, 1e-4), 'second row must load its own values'

# an empty library cancels with a message instead of silently doing nothing
while len(s.saved_scenarios):
    s.saved_scenarios.remove(0)
assert bpy.ops.gaffer.load_scenario() == {'CANCELLED'}
bpy.ops.gaffer.save_scenario(name='Restored')
s.intensity = 1.0
print('load ok')

# --- library: name a look in the panel field, rename it, delete it -------
s.scenario = 'SOFT_STUDIO'
s.intensity = 1.5
s.library_name = 'Dusk Key'
before = len(s.saved_scenarios)
assert bpy.ops.gaffer.save_scenario() == {'FINISHED'}
assert len(s.saved_scenarios) == before + 1, 'Save Current Look must add an entry'
assert s.saved_scenarios[-1].name == 'Dusk Key', s.saved_scenarios[-1].name
assert s.library_name == '', 'the Name field clears after saving'
assert close(s.saved_scenarios[-1].intensity, 1.5, 1e-4)
assert s.saved_scenarios[-1].look == 'SOFT_STUDIO'
assert s.saved_index == len(s.saved_scenarios) - 1

bpy.ops.gaffer.save_scenario()  # no name typed
assert s.saved_scenarios[-1].name.startswith('Look '), s.saved_scenarios[-1].name

s.saved_scenarios[-1].name = 'Renamed Look'  # what double-clicking a row does
assert s.saved_scenarios[-1].name == 'Renamed Look'

count = len(s.saved_scenarios)
s.saved_index = count - 1
assert bpy.ops.gaffer.delete_scenario() == {'FINISHED'}
assert len(s.saved_scenarios) == count - 1, 'delete removes the selected entry'

# --- library: the rig position is part of the saved look ------------------
rig_obj = bpy.data.objects['Gaffer_Rig']
rig_obj.location = (0.5, -0.5, 1.0)
rig_obj.rotation_euler = (0.0, 0.0, 0.7)
rig_obj.scale = (1.2, 1.2, 1.2)
s.library_name = 'Rig Look'
bpy.ops.gaffer.save_scenario()
rig_idx = len(s.saved_scenarios) - 1
assert s.saved_scenarios[rig_idx].has_rig
rig_obj.location = (0.0, 0.0, 0.0)
rig_obj.rotation_euler = (0.0, 0.0, 0.0)
rig_obj.scale = (1.0, 1.0, 1.0)
s.saved_index = rig_idx
bpy.ops.gaffer.load_scenario()
assert all(close(a, b, 1e-4) for a, b in zip(rig_obj.location, (0.5, -0.5, 1.0))), tuple(rig_obj.location)
assert close(rig_obj.rotation_euler[2], 0.7, 1e-4), tuple(rig_obj.rotation_euler)
assert all(close(a, b, 1e-4) for a, b in zip(rig_obj.scale, (1.2, 1.2, 1.2))), tuple(rig_obj.scale)
s.intensity = 1.0
print('library ok')

# --- panel draw code runs and uses real property and icon names -----------
# A stand-in layout records every call. Blender only draws the Gaffer tab when
# a window is open, so this exercises the same code without one.
import types
from gaffer import ui

class _FakeLayout:
    def __init__(self, calls):
        self.calls = calls

    def _rec(self, kind, *args, **kwargs):
        self.calls.append((kind, args, kwargs))

    def row(self, **kw):
        self._rec('row', **kw)
        return _FakeLayout(self.calls)
    column = box = row

    def label(self, *args, **kw):
        self._rec('label', *args, **kw)

    def prop(self, data, prop, **kw):
        self._rec('prop', prop, **kw)
        assert hasattr(data, prop), ('unknown property', prop)

    def operator(self, idname, **kw):
        self._rec('operator', idname, **kw)
        return types.SimpleNamespace()

    def separator(self, **kw):
        self._rec('separator', **kw)

    def template_list(self, *args, **kw):
        self._rec('template_list', *args, **kw)

panel_calls = []
for cls in ui.CLASSES:
    if not issubclass(cls, bpy.types.Panel):
        continue
    fake = types.SimpleNamespace(layout=_FakeLayout(panel_calls))
    if hasattr(cls, 'draw_header'):
        cls.draw_header(fake, bpy.context)
    cls.draw(fake, bpy.context)
used_icons = {kw['icon'] for (_k, _a, kw) in panel_calls if 'icon' in kw}
bad_used = {i for i in used_icons if i not in valid_icons}
assert not bad_used, bad_used
assert len(panel_calls) > 40, len(panel_calls)
print('panels draw ok:', len(panel_calls), 'calls')

# --- viewport: Gaffer scenes open in Rendered shading --------------------
from gaffer.operators import set_rendered_everywhere
set_rendered_everywhere()  # no windows in background: must be a safe no-op
assert any(getattr(h, '__name__', '') == '_on_file_loaded' for h in bpy.app.handlers.load_post), 'load handler missing'

# --- light node: repeated updates must not stack links -------------------
light_out = bpy.data.objects['Gaffer_Key'].data.node_tree.nodes['GAFFER_LIGHT_OUTPUT']
for v in (300.0, 500.0, 900.0):
    s.key_energy = v
assert len(light_out.inputs['Surface'].links) == 1, 'light output must keep one link'
s.key_energy = 900.0

print('GAFFER_TEST_OK')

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

scene = bpy.context.scene
res = bpy.ops.gaffer.build()
assert res == {'FINISHED'}, res
s = scene.gaffer

s.scenario = 'NEON_NIGHT'
assert abs(s.key_energy - 900) < 0.1
world = scene.world
assert world and world.node_tree
nodes = world.node_tree.nodes
for n in ['GAFFER_BACKGROUND','GAFFER_ENV_MIX','GAFFER_CONTRAST']:
    assert n in nodes, n
bg = nodes['GAFFER_BACKGROUND']
assert abs(bg.inputs['Strength'].default_value - (0.15 * s.intensity)) < 0.02

s.intensity = 2.0
assert abs(bg.inputs['Strength'].default_value - (0.15 * 2.0)) < 0.02
s.world_color = (0.1, 0.2, 0.3)
mix = nodes['GAFFER_ENV_MIX']
assert abs(mix.inputs['A'].default_value[0] - 0.1) < 0.02

for n in ['Gaffer_Rig','Gaffer_Key','Gaffer_Fill','Gaffer_Rim']:
    assert bpy.data.objects.get(n), n
key = bpy.data.objects['Gaffer_Key']
assert key.data.node_tree
assert 'GAFFER_EMISSION' in key.data.node_tree.nodes

bpy.ops.gaffer.save_scenario(name='TestSnap')
assert len(s.saved_scenarios) >= 1
s.scenario = 'SOFT_STUDIO'
bpy.ops.gaffer.load_scenario()
s.scenario = 'GOLDEN_HOUR'
s.morph_target = 'NEON_NIGHT'
s.morph = 1.0
assert abs(s.key_energy - 900) < 0.1
print('GAFFER_TEST_OK')

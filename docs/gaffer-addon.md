# Gaffer Blender Addon

## Install
1. Zip or copy `gaffer/` into Blender addons.
2. In Blender: Edit > Preferences > Add-ons > Install (if zipped) or place in scripts/addons.
3. Enable "Gaffer - Stylized Lighting Tool".
4. Open 3D Viewport > N-panel > **Gaffer**.

## GUI -> Nodes/Rig
All controls drive nodes/lights directly through property update callbacks/operators:

- **Build / Refresh Gaffer**: creates managed world nodes (`GAFFER_*`) and rig objects (`Gaffer_Rig`, Key/Fill/Rim). Rebuild is idempotent.
- **Scenario**: applies preset values into scene properties, which update world background/contrast/mapping/mix nodes and light emission nodes.
- **Intensity/Temperature/Contrast**: live node/light updates.
- **World**: color, strength, rotation, env/sky mix drive world nodes.
- **Rig**: location/rotation/scale control rig empty and light offsets; lights track rig center.
- **Lights**: per-light energy/color/offset drive emission nodes and light data.
- **Scenario Library**: save/load/delete named snapshots of current settings.
- **Morph / Grade**: morph interpolates between current scenario and target; Grade From Reference samples a Blender image and drives colors/contrast.

## Managed Node Graph (World)
`TexCoord -> Mapping -> (Env Tex, Sky Tex) -> Mix -> Gamma(Contrast) -> Background -> World Output`
GUI writes values to Background strength/color, Mix factor, Gamma, Mapping rotation. No manual node editing required.

## Test
```bash
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python tests/test_gaffer.py
```

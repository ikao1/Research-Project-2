# Gaffer Blender Addon

Version 0.5.0.

## Install
Tested on Blender 5.2.1 (macOS). Other Blender versions are untested.

1. Install the addon into Blender's user scripts folder. Either:
   - run the install script (overwrites any earlier copy):
     ```bash
     /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python install_addon.py
     ```
   - or copy the `gaffer/` folder into Blender's `scripts/addons/` folder yourself.
2. In Blender: Edit > Preferences > Add-ons, search "Gaffer", and tick it.
3. Open 3D Viewport > N-panel > **Gaffer**, then click **Build / Refresh Gaffer**.

## GUI -> Nodes/Rig
All controls drive nodes/lights directly through property update callbacks/operators:

- **Build / Refresh Gaffer**: creates managed world nodes (`GAFFER_*`) and rig objects (`Gaffer_Rig`, Key/Fill/Rim). Rebuild is idempotent and keeps the rig where it is.
- **Scenario**: applies a look's values to the world nodes and lights.
- **Intensity**: scales world strength and all light energy.
- **Temperature**: tints the lights (6500 K is neutral; lower is warmer, higher is cooler).
- **Contrast**: contrast around a 0.5 pivot (1.0 is neutral; higher is punchier).
- **World**: color, strength, rotation (sun azimuth of the sky), and Env/Sky mix (0 = solid color, 1 = sky).
- **Rig**: the `Gaffer_Rig` empty owns its location, rotation and scale. Move it in the viewport (G/R/S) or from the Rig panel; the lights are parented to it and aim at it, so they re-aim as it moves. Slider changes never reset its transform.
- **Lights**: per-light energy/color/offset drive light data and emission nodes.
- **Scenario Library**: save/load/delete named snapshots of current settings.
- **Morph / Grade**: morph interpolates from the current scenario to the morph target (0 = scenario, 1 = target). Grade From Reference samples a Blender image and drives world/light colors and contrast.
- **Live Preview**: switches 3D viewports to Rendered shading with scene lights/world so slider changes are visible immediately (also applied on Build/Refresh). Material Preview ignores scene lights/world, which can make the controls appear to do nothing.

## Grease Pencil
The **Grease Pencil** sub-panel targets a Grease Pencil object and drives its layers directly, no layer/material editing required:

- **New / Pick Active**: create a GP object (one layer + material) or target the active GP object.
- **Layer**: choose the active layer; **Add Layer** appends one.
- **Opacity**, **Thickness Offset** (`radius_offset`), **Stroke Color** + **Colorize** (`tint_color`/`tint_factor`), **Blend Mode**, **Use Lights**, **Show In Front**.
- Picking a Stroke Color auto-sets Colorize to 1; Use Lights lets the Gaffer rig shade the strokes.

## Looks and shadow styles
Two independent controls. Changing one keeps the other.

- **Scenario** (the look): world color, strength and rotation, plus key, fill and rim colors, energies and positions. There are 21 looks: six classic (Golden Hour, Neon Night, Soft Studio, Overcast, Dramatic, Moonlit) and fifteen stylized (Toon Day, Toon Sunset, Anime Flat, Comic Pop, Pastel Dream, Noir, Teal & Orange, Horror Green, Candlelight, Sci-Fi Ice, Desert Noon, Vintage Film, Stage Spotlight, Blue Hour, Forest Canopy).
- **Shadow Style**: how the lights cast shadows. Changing the look keeps the shadow style.

| Shadow style | What it does |
|---|---|
| Soft | Default soft shadows from every light |
| Cel Crisp | Hard, crisp shadow edges (cartoon cel look) |
| Hard Key, Soft Fill | Crisp key shadow, soft fill and rim |
| Key Shadow Only | Only the key casts shadows |
| Diffuse Wrap | Very soft, wrapped shadows |
| Shadowless Flat | No shadows, lights only |
| Halftone Cel | Cel Crisp lights plus a halftone dot pass on renders |
| Halftone Soft | Soft lights plus a fine halftone dot pass on renders |
| Comic Halftone | Key-only crisp shadows plus coarse dots on renders |

Shadow styles set each light's area size (penumbra), shadow edge filter, jitter and whether it casts.

## Reset
- **Reset** (main panel) returns every section to the default look (Soft Studio), with Soft shadows, intensity 1.0 and temperature 6500 K. Undo (Ctrl+Z) works.
- Each section header has its own reset button. It resets only that section: World, Rig, Lights, Morph, or Grease Pencil.
- The Scenario Library is never reset. Saved looks are kept.

## Render Still and halftone
The halftone shadow styles only change renders, not the viewport. Use **Render Still** in the panel (or `bpy.ops.gaffer.render_still(filepath=...)`).

- Render Still renders the current look and writes a PNG.
- For a halftone style it also renders a second key-only pass (fill, rim and world off, transparent background). A pixel counts as shadow when that pass is dark on a surface, so dots land on cast shadows and the shadow side of forms, not on the backdrop.
- Dots grow with shadow depth in square cells. The cell size scales with image height.

Limitations: the halftone is a post-process on the rendered file, so it does not show in the live viewport. Its shadow mask comes from the key light only; it does not cover multi-light shadows or specular detail.

## Managed Node Graph (World)
`Color (RGB) + Sky -> Mix (Factor = Env/Sky Mix) -> Contrast (x k + offset) -> Clamp (>= 0) -> Background -> World Output`
GUI writes values to the Color node, Background strength, Mix factor, Contrast constants, and the Sky's sun rotation. No manual node editing required.

## Demo
`demo/make_demo.py` builds a neutral demo scene (floor, sphere, cube, monkey, chrome torus, camera), renders a still per scenario, renders a scenario graded from a generated reference image, and encodes a morph video with the rig orbiting.

```bash
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python demo/make_demo.py
# quick check: add -- --quick
```

Outputs go to `demo/out/`: `stills/*.png`, `gaffer_morph.mp4`, `gaffer_demo.blend`. Blender's built-in FFmpeg writes the video, so no system ffmpeg is needed.

## Test
```bash
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python tests/test_gaffer.py
```

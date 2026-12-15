# Gaffer: a stylized lighting tool for Blender

Gaffer is a Blender add-on that lights a scene with named looks, shadow styles and a movable light rig. You pick a look, adjust the sliders, and the viewport updates in real time. You can save your own looks in a library, reset any section, and render a still with halftone shadow dots.

Repo: https://github.com/ikao1/Research-Project-2
Proposal: [`docs/proposal.md`](docs/proposal.md) · Add-on reference: [`docs/gaffer-addon.md`](docs/gaffer-addon.md)

## Walkthrough video

[`demo/out/walkthrough_capture_no_sidebar.mp4`](demo/out/walkthrough_capture_no_sidebar.mp4) (about 2 minutes, 1920×1080)

This is a test capture from `demo/record_walkthrough.py`, made to check the recording pipeline. The Gaffer sidebar was closed when it was made, so the sliders and buttons don't appear. It shows the scene changing as each step runs: the viewport lights, the world and the rig. A capture with the Gaffer tab open, stepping through every control, will replace it.


## What I set out to do

The proposal (Nov 24) was a Blender add-on with a panel of lighting scenarios, a viewport rig you can move, and a scenario library, built in three weeks:

- **By Dec 1:** the panel, a preset scenario system (world and Key/Fill/Rim rig), and live control of the lights.
- **By Dec 8:** per-scenario controls (intensity, temperature, contrast), saving and loading custom scenarios.
- **By Dec 14:** real-time morphing between scenarios, grading a scenario from a reference image, a finished demo scene, docs and a video.

The smallest version that still counts was four to six presets and a draggable rig.

## What I made

Gaffer v0.7.0 covers the proposal and goes past it:

- **21 looks** (scenarios): six classic (Golden Hour, Neon Night, Soft Studio, Overcast, Dramatic, Moonlit) and fifteen stylized (Toon Day, Anime Flat, Comic Pop, Noir, Teal & Orange, Forest Canopy and others).
- **9 shadow styles**: Soft, Cel Crisp, Hard Key/Soft Fill, Key Shadow Only, Diffuse Wrap, Shadowless, and three halftone styles that add dot shadows to rendered stills.
- **Sliders and controls, all in the N-panel under the Gaffer tab:**
  - Main: scenario, shadow style, intensity, temperature, contrast.
  - World: color, strength, rotation, env/sky mix.
  - Rig: location, rotation, scale of the light rig (the lights are parented to it and aim at it).
  - Lights: energy, color and offset for Key, Fill and Rim.
  - Scenario Library: a Name field, Save Current Look, Load Selected Look, delete, and double-click to rename. Each saved look stores its values, shadow style, and rig position, and is kept in the .blend file.
  - Morph / Grade: morph target and a 0-to-1 morph slider, and Grade From Reference from an image.
  - Build / Refresh, Live (Rendered viewport), Render Still (writes a PNG; halftone dots are applied to the file).
  - Reset: Reset All, plus a reset button on each section.
- **Icons on every tool, slider and section.**
- **Tests** that run headless in Blender: looks and shadow styles apply, lights and world respond to the sliders, rig stays where you put it, reset behaves per section, the library saves and restores every field, Render Still produces a file, and every panel draws with valid property and icon names.
- **A demo**: a scene with stills of each look, a graded still, halftone stills, a morph video, and the saved .blend.

## How to run it

Requirements: Blender 5.2 (tested on 5.2.1, macOS). Other versions are untested. The commands below use the macOS path to Blender; on other systems, use the path to your Blender executable.

**1. Install the add-on**

```bash
git clone https://github.com/ikao1/Research-Project-2.git
cd Research-Project-2
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python install_addon.py
```

In Blender, open Edit > Preferences > Add-ons, search for "Gaffer", and tick it.

**2. Use it**

1. Open any scene, or the demo: `demo/out/gaffer_demo.blend`.
2. Press **N** in the 3D viewport and open the **Gaffer** tab.
3. Click **Build / Refresh**, then **Live** if the viewport isn't already in Rendered shading. Gaffer scenes open in Rendered shading.
4. Pick a look and a shadow style, then move the sliders.

**3. Run the tests**

```bash
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python tests/test_gaffer.py
```

The last line should be `GAFFER_TEST_OK`.

**4. Rebuild the demo** (about 5 minutes; writes to `demo/out/`)

```bash
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python demo/make_demo.py
```

**5. Record the walkthrough**

Blender captures its own window, so no macOS screen-recording permission is needed.

1. Open the demo, press **N**, open the Gaffer tab, expand its sections, and save the file. Blender keeps the open tab and sections in the file.
2. Record the walkthrough (it takes about 2 minutes, and restores your interface scale when done):

   ```bash
   /Applications/Blender.app/Contents/MacOS/Blender demo/out/gaffer_demo.blend --python demo/record_walkthrough.py
   ```

3. Turn the frames into an mp4:

   ```bash
   /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python demo/encode_walkthrough.py
   ```

## Results

Morph video (16 seconds, cycles through Golden Hour, Neon Night, Soft Studio, Dramatic, Moonlit and Overcast, with the rig orbiting): [`demo/out/gaffer_morph.mp4`](demo/out/gaffer_morph.mp4)

Each look rendered with the default shadows (`demo/out/stills/`):

| Soft Studio | Golden Hour | Neon Night |
|---|---|---|
| ![Soft Studio](demo/out/stills/03_soft_studio.png) | ![Golden Hour](demo/out/stills/01_golden_hour.png) | ![Neon Night](demo/out/stills/02_neon_night.png) |

Halftone shadows in a rendered still (`cartoon_halftone.png`, `comic_book.png`):

| Toon Day + Halftone Cel | Comic Pop + Comic Halftone |
|---|---|
| ![Halftone Cel](demo/out/stills/cartoon_halftone.png) | ![Comic Halftone](demo/out/stills/comic_book.png) |

Grading a look from a reference image (`graded.png`):

![Graded](demo/out/stills/graded.png)

## How I verified it

- **Test suite**: 21 looks and 9 shadow styles apply and change the lights and world. Each slider updates the scene. The rig stays put when sliders change, and rebuilds keep its position. Reset works per section and leaves the library alone. The library saves and restores every field, and it follows the selected row. Grease Pencil controls are removed. Icon names exist in Blender 5.2, and every panel draws with valid property names.
- **Pixels, not just values**: an early version had the world color wired into a node that overrode it, so the render ignored the color while the node values looked right. A render test (request pure red, measure the background) caught it. The test suite now includes render checks.
- **Viewport**: in the Blender window I took screenshots before and after each change. In Solid shading, switching scenarios changed 0.3% of pixels. In Rendered shading, it changed 70%, and the intensity slider changed 19%.
- **Library in a file**: I saved three entries to a .blend, reopened it in a fresh Blender, and loaded one. All entries and values came back.
- **Install**: `install_addon.py` installs into a clean Blender and the add-on enables.
- **Demo renders**: I checked several stills by eye. The halftone dots appear only in shadows, not on the backdrop.
- **Walkthrough**: the recording is the Blender window captured frame by frame, stepping through each control. The encoder sets the video's speed from the measured capture time.

## What I learned

- **Test values are not enough.** The world color test passed on node values while the render was wrong. Render a pixel and measure it.
- **Solid shading ignores the lights.** Blender's default viewport mode hides lighting changes, so a lighting tool has to open in Rendered mode.
- **A luminance threshold can't find shadows.** On a scene lit by the world, the shadows and a dark backdrop have about the same brightness. A key-light-only pass gave a usable shadow mask.
- **"Contrast" as a gamma curve just brightens.** Contrast needs a pivot point, such as 0.5.
- **Writing an RNA property always triggers an update**, even when the value is unchanged. Rewriting node links on every slider move forces needless shader updates, so writes now happen only when a value changes.
- **Blender 5 API details.** The Sky node's vector input is disabled, so the sky rotation uses its sun azimuth. Video output needs the media type set before the file format. The sequencer's `sequences` became `strips`. `active_panel_category` is read-only, so a script can't open a sidebar tab. Timers run without the object context. The Blender GUI can capture its own window, which avoids screen-recording permission.

## What doesn't work yet

- **Halftone is render-only.** It's a post-process on rendered stills, so the viewport shows the cel shadows but not the dots. Its shadow mask uses only the key light, and the thresholds were tuned on the demo scene.
- **Morphing is a slider.** You drag from one look to another, but there are no keyframes or animated transitions.
- **Grade From Reference is a heuristic.** It takes colors and contrast from brightness percentiles of one image. It hasn't been tested on real artwork.
- **Viewport performance is not measured.** Each slider update takes under 1 ms of Python time, but I didn't time EEVEE's viewport redraw or its convergence after a large change.
- **Temperature is an approximate tint**, not a physically based color temperature.
- **Some bright looks look washed out.** Blender's AgX view transform desaturates saturated colors (Anime Flat, Pastel Dream). I didn't change the view transform.
- **Tested on one platform.** Blender 5.2.1 on macOS only.
- **Older library entries** (saved before v0.7.0) load their look and lights, but not the rig position, since they never stored it.
- **Renaming happens in the list.** There's no separate rename dialog.

## Changes from the proposal

- **Halftone shadows were added.** They weren't in the proposal, and they came from the stylized-lighting goal.
- **The rig is a movable empty.** You move it with G, R and S, or with its fields in the panel, rather than with a custom drag handle. The lights stay parented to it and aim at it.
- **Morph is a slider**, not a real-time animated transition.
- **Grease Pencil controls were built and then removed** at the project owner's request. They weren't part of the lighting tool.
- **Presets were removed** at the project owner's request. Looks and shadow styles are now set separately.

## What I'd do next

1. **Measure the viewport.** Time EEVEE's redraw after each slider, and lower viewport samples if it lags.
2. **Animate the morph.** Keyframe the morph, or drive it along the timeline, so looks blend over time.
3. **Make halftone live.** Move it into a compositor node or a shader, so the viewport shows the dots.
4. **Test on real illustrations** and tune Grade From Reference on them.
5. **Share looks as files.** Export and import library entries as JSON, so they can move between .blend files.
6. **Test on Windows and Linux** and on other Blender versions.

## Repository layout

```
gaffer/            the add-on (nodes, rig, looks, UI, library, halftone)
tests/             headless test suite (tests/test_gaffer.py)
demo/              demo builder, walkthrough recorder and encoder
demo/out/          demo outputs: stills, morph video, .blend, walkthrough
docs/              proposal and add-on reference
install_addon.py   copies the add-on into Blender's user scripts folder
```

## Changelog

Newest first. Commit hashes point to the code for each change.

- **2026-12-15** — v0.7.0 (`089b1c8`): Scenario Library gets a Name field and a Save Current Look button. Double-click an entry to rename it. Each entry saves the rig's location, rotation and scale, and Load restores them. Entries are stored in the .blend file.
- **2026-12-15** — v0.6.0 (`9948c6a`): Removed the Grease Pencil section: module, properties, operators, panel, reset and tests. Load restores the look name, and the library panel explains when the library is empty.
- **2026-12-15** — v0.5.0 (`a1ca8ad`, `8fd1c19`): Removed the Preset option and its bundles. Renamed the looks (for example "Cartoon - Day" is now "Toon Day"; internal IDs are unchanged). Added icons to tools, sliders and section headers. Added Reset All and a reset button on each section; the Scenario Library is never reset. Demo and walkthrough updated.
- **2026-12-15** — (`3cdbb40`, `c6ee56b`, `6c4e441`): Gaffer scenes open in Rendered shading. Solid shading ignores scene lights and the world, so changes looked dead until Live was clicked. Slider changes no longer rewrite the light and world node trees. Tests added for the viewport handler and the single light link. Checked in Blender's GUI with viewport screenshots.
- **2026-12-15** — (`8f71e54`, `b7a4c57`, `e237cdf`): Added a scripted walkthrough for a screen recording. The demo builder works from Blender timers. Demo outputs re-rendered. The walkthrough script was later replaced by `demo/record_walkthrough.py`.
- **2026-12-15** — (`23f8b74`, `fabe51f`, `d4d94b7`): Documented the install script and manual install. Pinned `bl_info` to the tested Blender 5.2. Added Grease Pencil tests (removed in v0.6.0).
- **2026-12-14** — v0.3.0 and v0.4.0 (`72f0066`): Fixed world color and rotation not reaching the render. Contrast is now a real contrast curve. The rig stays where you move it, and Build keeps its position. Added 21 looks, nine shadow styles, and the halftone pass (Render Still with a key-only shadow mask; renders only, not live in the viewport). Preset bundles were added here and removed in v0.5.0.
- **2026-12-14** — (`ab65c4b`): Added the demo scene, look stills, a graded still, a morph video and the saved .blend. Documented presets and halftone.
- **2026-12-01** — (`9f91c01`, `09da535`): Added Live Preview and Grease Pencil controls and documented them. Grease Pencil was removed in v0.6.0.
- **2026-11-30** — (`7c44730`): Added the Gaffer Blender GUI add-on: an N-panel that drives the managed world nodes and the Key/Fill/Rim rig.
- **2026-11-30** — (`cbae7e6`): Updated the proposal: solo project, search bridge removed.
- **2026-11-24** — (`900f81e`): Initial proposal: stylized Blender lighting tool.

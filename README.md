# Research Project 2

**Gaffer** — a stylized lighting tool for Blender.

The full proposal: [`docs/proposal.md`](docs/proposal.md).

```
scene + looks → real-time lighting (viewport rig)
                   scenario library → save & recall lighting setups
```

See [`docs/gaffer-addon.md`](docs/gaffer-addon.md) for install and controls.

Demo: `demo/make_demo.py` renders the look stills, the graded still, the halftone look stills and a morph video (see the docs for the command).

## Changelog

Newest first. Commit hashes point to the code for each change.

- **2026-12-15** — v0.7.0 (`089b1c8`): Scenario Library gets a Name field and a Save Current Look button. Double-click an entry to rename it. Each entry saves the rig's location, rotation and scale, and Load restores them. Entries are stored in the .blend file.
- **2026-12-15** — v0.6.0 (`9948c6a`): Removed the Grease Pencil section: module, properties, operators, panel, reset and tests. Load restores the look name, and the library panel explains when the library is empty.
- **2026-12-15** — v0.5.0 (`a1ca8ad`, `8fd1c19`): Removed the Preset option and its bundles. Renamed the looks (for example "Cartoon - Day" is now "Toon Day"; internal IDs are unchanged). Added icons to tools, sliders and section headers. Added Reset All and a reset button on each section; the Scenario Library is never reset. Demo and walkthrough updated.
- **2026-12-15** — (`3cdbb40`, `c6ee56b`, `6c4e441`): Gaffer scenes open in Rendered shading. Solid shading ignores scene lights and the world, so changes looked dead until Live was clicked. Slider changes no longer rewrite the light and world node trees. Tests added for the viewport handler and the single light link. Checked in Blender's GUI with viewport screenshots.
- **2026-12-15** — (`8f71e54`, `b7a4c57`, `e237cdf`): Added `demo/record_showcase.py`, a scripted walkthrough for a screen recording. The demo builder works from Blender timers. Demo outputs re-rendered.
- **2026-12-15** — (`23f8b74`, `fabe51f`, `d4d94b7`): Documented the install script and manual install. Pinned `bl_info` to the tested Blender 5.2. Added Grease Pencil tests (removed in v0.6.0).
- **2026-12-14** — v0.3.0 and v0.4.0 (`72f0066`): Fixed world color and rotation not reaching the render. Contrast is now a real contrast curve. The rig stays where you move it, and Build keeps its position. Added 21 looks, nine shadow styles, and the halftone pass (Render Still with a key-only shadow mask; renders only, not live in the viewport). Preset bundles were added here and removed in v0.5.0.
- **2026-12-14** — (`ab65c4b`): Added the demo scene, look stills, a graded still, a morph video and the saved .blend. Documented presets and halftone.
- **2026-12-01** — (`9f91c01`, `09da535`): Added Live Preview and Grease Pencil controls and documented them. Grease Pencil was removed in v0.6.0.
- **2026-11-30** — (`7c44730`): Added the Gaffer Blender GUI addon: an N-panel that drives the managed world nodes and the Key/Fill/Rim rig.
- **2026-11-30** — (`cbae7e6`): Updated the proposal: solo project, search bridge removed.
- **2026-11-24** — (`900f81e`): Initial proposal: stylized Blender lighting tool.

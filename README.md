# Research Project 2

**Gaffer** — a stylized lighting tool for Blender.

The full proposal: [`docs/proposal.md`](docs/proposal.md).

```
scene + presets → real-time lighting scenarios (viewport rig)
                   scenario library → save & recall lighting setups
```

See [`docs/gaffer-addon.md`](docs/gaffer-addon.md) for install and controls.

Demo: `demo/make_demo.py` renders the look stills, the graded still, the halftone preset stills and a morph video (see the docs for the command).

## Changelog

- **2026-12-15** — v0.7.0: Scenario Library: a Name field and Save Current Look button, double-click to rename, and each look saves the rig position. Saved entries persist in the .blend file.
- **2026-12-15** — v0.6.0: removed the Grease Pencil section. v0.5.0: removed the Preset option, renamed looks, added icons and reset buttons. Scenario Library: Load restores the look name, and the panel says when the library is empty.
- **2026-12-14** — v0.4.0: 15 new stylized looks (21 total); nine shadow styles including crisp cel and halftone; seven one-click preset bundles; Render Still operator with a key-only shadow mask for the halftone dot pass (renders only, not live in the viewport).
- **2026-12-14** — v0.3.0: fixed world color and rotation never reaching the render, contrast now a real contrast curve, rig can be moved in the viewport without sliders resetting it, rebuild keeps the rig position; added demo scene, stills, graded still and morph video; tests extended.
- **2026-12-01** — `9f91c01` Add Live Preview and Grease Pencil controls: Build/Live switch viewports to Rendered shading so node/light changes are visible; new Grease Pencil panel drives layer opacity, thickness, tint, blend mode and light response.
- **2026-11-30** — `7c44730` Add Gaffer Blender GUI addon: N-panel that drives managed world nodes and the Key/Fill/Rim rig directly.
- **2026-11-30** — `cbae7e6` Update proposal: solo project, remove partner and search bridge.
- **2026-11-24** — `900f81e` Initial proposal: stylized Blender lighting tool with built-in search.

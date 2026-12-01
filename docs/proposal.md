# Research Project 2 — Proposal

**Working title:** *Gaffer* — a stylized lighting tool for Blender
**Team:** Solo
**Software:** Blender (Python addon, EEVEE)

## The project in one sentence

I am building **Gaffer**, a Blender addon that lights a scene with stylized,
switchable lighting scenarios steered from the viewport in real time.

## Why this one

Go deep on the thing that separates an okay render from a styled one.
Lighting done well means learning Blender's lights, world shading, EEVEE,
addon UI, and viewport interaction — and turning all of that into a tool that
lights a scene faster than hand-tweaking lights. Afterward I can build real
tools inside Blender instead of placing and balancing lights by hand every
time.

## What I'll show

The addon, on a demo scene:

- A panel that switches **lighting scenarios** (golden hour, neon night, soft
  studio, overcast...) instantly and lets you scrub between them in real time.
- A **viewport rig** (key/fill/rim + environment) that moves around the
  viewport and re-aims the lights live.
- A **scenario library** where I can save, name, and recall my own lighting
  setups, with quick controls for intensity, color temperature, and contrast.

## The three weeks

- **By Dec 1 — Rig and scenarios.** Addon skeleton: the panel, a preset
  scenario system (world + key/fill/rim rig), and the viewport controller
  driving lights in real time.
- **By Dec 8 — Controls and scenario library.** Per-scenario controls
  (intensity, temperature, contrast), saving and loading custom scenarios, and
  live switching between saved setups.
- **By Dec 14 — Polish.** Real-time morphing between scenarios, color-grading
  a scenario from a reference image, a finished demo scene, docs and a video.

## The smallest version that still counts

A panel with four to six scenario presets that re-light any scene instantly and
a draggable light rig. No morphing, no scenario library, no reference
color-matching.

## The riskiest part

Keeping the viewport smooth while re-shading lights in real time, and applying
a scenario (world + rig) cleanly without corrupting an already-lit scene.

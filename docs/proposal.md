# Research Project 2 — Proposal

**Working title:** *Gaffer* — a stylized lighting tool for Blender with a built-in search bridge
**Team:** with Fiori
**Software:** Blender (Python addon, EEVEE) + web APIs for the search bridge

## The project in one sentence

Fiori and I are building **Gaffer**, a Blender addon that lights a scene with
stylized, switchable lighting scenarios steered from the viewport in real time,
plus a search panel built into Blender that finds textures and reference images
without leaving the app and feeds them straight into the lighting tool.

## Why this one

Go deep *and* connect things. Lighting is the difference between an okay render
and a styled one, and doing it well means learning Blender's lights, world
shading, EEVEE, addon UI, and viewport interaction — plus the less familiar
part: wiring an external search service into a DCC tool over its Python API.
Afterward I can build real tools inside Blender instead of hand-tweaking
lights, and I'll know how to move data (assets, references) from the web into
a 3D workflow automatically.

## What I'll show

The addon, on a demo scene:

- A panel that switches **lighting scenarios** (golden hour, neon night, soft
  studio, overcast...) instantly and lets you scrub between them in real time.
- A **viewport rig** (key/fill/rim + environment) that moves around the
  viewport and re-aims the lights live.
- An in-Blender **search panel**: type a query, get textures and reference
  images, and apply one to the world or a light with one click.

## The three weeks

- **By Dec 1 — Rig and scenarios.** Addon skeleton: the panel, a preset
  scenario system (world + key/fill/rim rig), and the viewport controller
  driving lights in real time.
- **By Dec 8 — Search bridge.** In-panel search for textures (Poly Haven API)
  and references; one-click import of an HDRI or texture into the scene;
  references can tint the scenario.
- **By Dec 14 — Polish.** Real-time morphing between scenarios, color-grading
  a scenario from a reference image, a finished demo scene, docs and a video.

## The smallest version that still counts

A panel with four to six scenario presets that re-light any scene instantly, a
draggable light rig, and an in-panel search that lists results and applies one
texture to the world. No morphing, no reference color-matching.

## The riskiest part

The bridge: making reliable, terms-friendly network calls from Blender's
Python, and applying downloaded assets to the scene without corrupting it. The
second risk is keeping the viewport smooth while re-shading lights in real
time.

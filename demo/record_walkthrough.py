"""Record a walkthrough of every Gaffer control, captured from Blender's own window.

Blender captures its own window, so no macOS screen-recording permission is needed.

One-time setup, in a Blender window with the demo open:
  1. Press N in the 3D viewport and click the Gaffer tab.
  2. Expand the World, Rig, Lights, Scenario Library and Morph / Grade sections.
  3. Save the file (Cmd+S). Blender stores the open tab and sections in the file.

Record:

    /Applications/Blender.app/Contents/MacOS/Blender demo/out/gaffer_demo.blend \
        --python demo/record_walkthrough.py

The walkthrough takes a few minutes and then puts your interface scale back.
Frames go to a temp folder. Then run demo/encode_walkthrough.py to make the mp4:

    /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
        --python demo/encode_walkthrough.py
"""

import json
import os
import tempfile
import time
import traceback

import addon_utils
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
FRAMES = os.path.join(tempfile.gettempdir(), "gaffer_walkthrough_frames")
TIMELINE = os.path.join(FRAMES, "timeline.json")
FLAG = "gaffer_walkthrough_started"

UI_SCALE = 0.8   # smaller interface so more of the Gaffer sections fit on screen
SETTLE = 0.35    # seconds after each step, so the viewport can update
HOLD = 1.5       # seconds to hold on the important states


# ---------------------------------------------------------------- helpers

def s():
    return bpy.context.scene.gaffer


def rig():
    return bpy.data.objects.get("Gaffer_Rig")


def ctx():
    """Window and 3D viewport context, so operators run as they do from the panel."""
    win = bpy.context.window_manager.windows[0]
    area = next(a for a in win.screen.areas if a.type == "VIEW_3D")
    return bpy.context.temp_override(window=win, screen=win.screen, area=area)


def op(fn, *args, **kwargs):
    with ctx():
        return fn(*args, **kwargs)


def ramp(start, stops):
    """Values from start, moving through each stop, ending on the last stop."""
    values = []
    cur = start
    for target, n in stops:
        for k in range(1, n + 1):
            values.append(cur + (target - cur) * k / n)
        cur = target
    return values


def set_vec(prop, idx, value):
    vec = list(getattr(s(), prop))
    vec[idx] = value
    setattr(s(), prop, tuple(vec))


def rig_set(attr, idx, value):
    target = getattr(rig(), attr)
    target[idx] = value


def make_reference_image():
    w, h = 256, 144
    img = bpy.data.images.new("Walkthrough Reference", width=w, height=h, alpha=True)
    px = []
    for y in range(h):
        for x in range(w):
            u, v = x / (w - 1), y / (h - 1)
            px.extend([0.15 + 0.75 * u, 0.2 + 0.35 * v, 0.45 - 0.35 * u, 1.0])
    img.pixels.foreach_set(px)
    return img


# ---------------------------------------------------------------- steps

def build_steps():
    """(settle seconds, label, action). Actions run in order, then a screenshot is taken."""
    steps = []

    def add(label, action=None, settle=SETTLE):
        steps.append((settle, label, action))

    def setter(prop, value):
        return lambda: setattr(s(), prop, value)

    # Starting point
    add("Gaffer starting point: Soft Studio look", None, HOLD)

    # --- Main controls
    add("Build / Refresh button", lambda: op(bpy.ops.gaffer.build), HOLD)
    add("Live button: Rendered viewport", lambda: op(bpy.ops.gaffer.live_preview), HOLD)
    for look, label in (("GOLDEN_HOUR", "Scenario: Golden Hour"),
                        ("NEON_NIGHT", "Scenario: Neon Night"),
                        ("DRAMATIC", "Scenario: Dramatic"),
                        ("CARTOON_DAY", "Scenario: Toon Day"),
                        ("NOIR", "Scenario: Noir"),
                        ("FOREST_CANOPY", "Scenario: Forest Canopy"),
                        ("SOFT_STUDIO", "Scenario: Soft Studio")):
        add(label, setter("scenario", look), HOLD)
    for style, label in (("SOFT", "Shadow Style: Soft"),
                         ("CEL_CRISP", "Shadow Style: Cel Crisp"),
                         ("HARD_KEY_SOFT_FILL", "Shadow Style: Hard Key, Soft Fill"),
                         ("KEY_ONLY", "Shadow Style: Key Shadow Only"),
                         ("DIFFUSE_WRAP", "Shadow Style: Diffuse Wrap"),
                         ("SHADOWLESS", "Shadow Style: Shadowless Flat"),
                         ("SOFT", "Shadow Style: back to Soft")):
        add(label, setter("shadow_style", style), HOLD)
    for v in ramp(1.0, [(2.0, 5), (0.2, 6), (1.0, 4)]):
        add(f"Intensity slider: {v:.2f}", setter("intensity", v), SETTLE)
    for v in ramp(6500.0, [(3000.0, 5), (10000.0, 6), (6500.0, 4)]):
        add(f"Temperature slider: {v:.0f} K", setter("temperature", v), SETTLE)
    for v in ramp(1.0, [(1.8, 5), (0.5, 5), (1.0, 4)]):
        add(f"Contrast slider: {v:.2f}", setter("contrast", v), SETTLE)

    # --- World
    for color, label in (((1.0, 0.2, 0.2), "red"), ((1.0, 0.6, 0.2), "orange"),
                         ((1.0, 0.95, 0.4), "yellow"), ((0.3, 1.0, 0.4), "green"),
                         ((0.2, 0.8, 1.0), "cyan"), ((0.3, 0.4, 1.0), "blue"),
                         ((0.8, 0.4, 1.0), "violet"), ((0.9, 0.93, 1.0), "soft white")):
        add(f"World color: {label}", setter("world_color", color), SETTLE)
    for v in ramp(0.8, [(3.0, 5), (0.2, 5), (0.8, 3)]):
        add(f"World strength slider: {v:.2f}", setter("world_strength", v), SETTLE)
    for v in ramp(0.0, [(1.2, 5), (0.0, 4)]):
        add(f"World rotation slider: {v:.2f} rad", setter("world_rotation", v), SETTLE)
    for v in ramp(0.0, [(1.0, 5), (0.0, 4)]):
        add(f"Env / Sky mix slider: {v:.2f}", setter("env_mix", v), SETTLE)
    add("World section reset", lambda: op(bpy.ops.gaffer.reset_section, section="world"), HOLD)

    # --- Rig
    add("Select Rig button", lambda: op(bpy.ops.gaffer.select_rig), HOLD)
    for v in ramp(0.0, [(2.0, 5), (-1.5, 6), (0.0, 4)]):
        add(f"Rig location X: {v:.2f}", lambda v=v: rig_set("location", 0, v), SETTLE)
    for v in ramp(0.0, [(1.0, 5), (0.0, 4)]):
        add(f"Rig rotation Z: {v:.2f} rad", lambda v=v: rig_set("rotation_euler", 2, v), SETTLE)
    for v in ramp(1.0, [(1.6, 4), (0.7, 5), (1.0, 3)]):
        add(f"Rig scale: {v:.2f}", lambda v=v: [rig_set("scale", i, v) for i in range(3)], SETTLE)
    add("Rig section reset", lambda: op(bpy.ops.gaffer.reset_section, section="rig"), HOLD)

    # --- Lights
    for v in ramp(800.0, [(1600.0, 5), (200.0, 5), (800.0, 4)]):
        add(f"Key energy: {v:.0f}", setter("key_energy", v), SETTLE)
    for color, label in (((1.0, 0.6, 0.3), "warm"), ((0.4, 0.7, 1.0), "cool"),
                         ((1.0, 1.0, 1.0), "white")):
        add(f"Key color: {label}", setter("key_color", color), SETTLE)
    for v in ramp(2.5, [(4.0, 4), (1.0, 4), (2.5, 3)]):
        add(f"Key offset X: {v:.2f}", lambda v=v: set_vec("key_offset", 0, v), SETTLE)
    for v in ramp(450.0, [(900.0, 4), (100.0, 4), (450.0, 3)]):
        add(f"Fill energy: {v:.0f}", setter("fill_energy", v), SETTLE)
    for v in ramp(350.0, [(900.0, 4), (350.0, 4)]):
        add(f"Rim energy: {v:.0f}", setter("rim_energy", v), SETTLE)
    add("Lights section reset", lambda: op(bpy.ops.gaffer.reset_section, section="lights"), HOLD)

    # --- Scenario Library
    add("Name field: Warm Hour", setter("library_name", "Warm Hour"), SETTLE)
    add("Save Current Look", lambda: op(bpy.ops.gaffer.save_scenario), HOLD)
    add("Change the look: Neon Night, Cel Crisp, brighter", lambda: [
        setattr(s(), "scenario", "NEON_NIGHT"),
        setattr(s(), "shadow_style", "CEL_CRISP"),
        setattr(s(), "intensity", 1.8)], HOLD)
    add("Name field: Neon Cel", setter("library_name", "Neon Cel"), SETTLE)
    add("Save Current Look", lambda: op(bpy.ops.gaffer.save_scenario), HOLD)
    add("Select first entry: Warm Hour", setter("saved_index", 0), SETTLE)
    add("Load Selected Look: Warm Hour", lambda: op(bpy.ops.gaffer.load_scenario), HOLD)
    add("Select second entry: Neon Cel", setter("saved_index", 1), SETTLE)
    add("Load Selected Look: Neon Cel", lambda: op(bpy.ops.gaffer.load_scenario), HOLD)
    add("Double-click to rename: Neon Cel (renamed)",
        lambda: setattr(s().saved_scenarios[1], "name", "Neon Cel (renamed)"), HOLD)
    add("Delete button: removes the selected entry",
        lambda: [setattr(s(), "saved_index", len(s().saved_scenarios) - 1),
                 op(bpy.ops.gaffer.delete_scenario)], HOLD)

    # --- Morph and Grade
    add("Morph target: Dramatic", setter("morph_target", "DRAMATIC"), SETTLE)
    for v in ramp(0.0, [(1.0, 6), (0.0, 4)]):
        add(f"Morph slider: {v:.2f}", setter("morph", v), SETTLE)

    def pick_reference():
        s().ref_image = make_reference_image()
    add("Reference image picked", pick_reference, HOLD)
    add("Grade From Reference button", lambda: op(bpy.ops.gaffer.grade_reference), HOLD)
    add("Morph / Grade section reset", lambda: op(bpy.ops.gaffer.reset_section, section="morph"), HOLD)

    # --- Render Still (halftone dots show up in the rendered file, not the viewport)
    def render_halftone():
        setattr(s(), "scenario", "CARTOON_DAY")
        setattr(s(), "shadow_style", "HALFTONE_CEL")
        path = os.path.join(FRAMES, "halftone_still.png")
        op(bpy.ops.gaffer.render_still, filepath=path)
        state["still"] = path
    add("Render Still button (Halftone Cel)", render_halftone, HOLD)

    def show_still():
        win = bpy.context.window_manager.windows[0]
        area = next(a for a in win.screen.areas if a.type == "VIEW_3D")
        area.type = "IMAGE_EDITOR"
        area.spaces.active.image = bpy.data.images.load(state["still"], check_existing=False)
    add("Rendered file with halftone dots", show_still, HOLD * 2)

    def back_to_viewport():
        win = bpy.context.window_manager.windows[0]
        area = next(a for a in win.screen.areas if a.type == "IMAGE_EDITOR")
        area.type = "VIEW_3D"
    add("Back to the 3D viewport", back_to_viewport, SETTLE)

    # --- Reset All
    add("Reset All button: back to the default look",
        lambda: op(bpy.ops.gaffer.reset_all), HOLD * 2)
    add("End", None, HOLD)
    return steps


# ---------------------------------------------------------------- runner

state = {"steps": [], "i": -1, "frame": 0, "t0": 0.0, "pref": None, "still": None, "log": []}


def shot(frame):
    win = bpy.context.window_manager.windows[0]
    path = os.path.join(FRAMES, f"f{frame:05d}.png")
    with bpy.context.temp_override(window=win, screen=win.screen):
        bpy.ops.screen.screenshot(filepath=path)
    return path


def finish():
    prefs = bpy.context.preferences.view
    if state["pref"] is not None:
        prefs.ui_scale = state["pref"]
    elapsed = time.time() - state["t0"]
    with open(TIMELINE, "w") as f:
        json.dump({"frames": state["frame"], "elapsed": elapsed, "steps": state["log"]}, f, indent=1)
    print("WALKTHROUGH_DONE", state["frame"], "frames", round(elapsed, 1), "s")


def tick():
    try:
        i = state["i"]
        if i >= 0:
            _, label, _ = state["steps"][i]
            n = state["frame"]
            shot(n)
            state["log"].append({"frame": n, "label": label, "t": round(time.time() - state["t0"], 2)})
            state["frame"] = n + 1
        i += 1
        state["i"] = i
        if i >= len(state["steps"]):
            finish()
            return None
        settle, label, action = state["steps"][i]
        if action is not None:
            try:
                action()
            except Exception:
                state["log"].append({"frame": state["frame"], "label": label + " FAILED",
                                     "error": traceback.format_exc()})
        return settle
    except Exception:
        state["log"].append({"error": traceback.format_exc()})
        finish()
        return None


def start():
    if bpy.app.driver_namespace.get(FLAG):
        return None
    bpy.app.driver_namespace[FLAG] = True
    addon_utils.enable("gaffer", default_set=True)
    os.makedirs(FRAMES, exist_ok=True)
    for name in os.listdir(FRAMES):
        if name.endswith((".png", ".json")):
            os.remove(os.path.join(FRAMES, name))
    op(bpy.ops.gaffer.build)
    prefs = bpy.context.preferences.view
    state["pref"] = prefs.ui_scale
    prefs.ui_scale = UI_SCALE
    state["steps"] = build_steps()
    state["t0"] = time.time()
    print("WALKTHROUGH_START", len(state["steps"]), "steps")
    bpy.app.timers.register(tick, first_interval=2.0)
    return None


bpy.app.timers.register(start, first_interval=1.0)

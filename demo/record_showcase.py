"""Scripted walkthrough of Gaffer in the Blender window, for a screen recording.

Run Blender with a window (not --background), then start your screen recording:

    /Applications/Blender.app/Contents/MacOS/Blender --factory-startup --python demo/record_showcase.py

The walkthrough runs for about 95 seconds, then stops and leaves Blender open.
It steps through: a solo look, a preset bundle, a look cycle, a shadow-style
cycle, a morph sweep, a rig move (the lights re-aim), and a before/after of the
halftone pass.

Run it once: Blender re-runs --python scripts after the factory reset in
build_scene(), and driver_namespace is what stops the second run from doing
the work again.

Progress is written to gaffer_showcase.log in your temp folder.
"""

import os
import sys
import tempfile
import traceback

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
STILLS = os.path.join(HERE, "out", "stills")
LOG = os.path.join(tempfile.gettempdir(), "gaffer_showcase.log")
FLAG = "gaffer_showcase_started"


def log(msg):
    with open(LOG, "a") as f:
        f.write(msg + "\n")


def set_views():
    """Rendered shading with scene lights and world, framed on the demo camera."""
    for win in bpy.context.window_manager.windows:
        for area in win.screen.areas:
            if area.type != "VIEW_3D":
                continue
            sp = area.spaces.active
            sp.shading.type = "RENDERED"
            sp.shading.use_scene_lights = True
            sp.shading.use_scene_world = True
            sp.region_3d.view_perspective = "CAMERA"
            sp.show_region_ui = True


def first_view3d_area():
    for win in bpy.context.window_manager.windows:
        for area in win.screen.areas:
            if area.type == "VIEW_3D":
                return area
    return None


def show_image(path):
    area = first_view3d_area()
    if area is None:
        return
    area.type = "IMAGE_EDITOR"
    area.spaces.active.image = bpy.data.images.load(path, check_existing=True)


def back_to_view3d():
    area = first_view3d_area()
    if area is None:
        return
    area.type = "VIEW_3D"


def build_steps(scene):
    """List of (seconds to wait after the action, action)."""
    s = scene.gaffer
    rig = bpy.data.objects["Gaffer_Rig"]
    plain = os.path.join(STILLS, "cartoon_cel_plain.png")
    halftone = os.path.join(STILLS, "cartoon_halftone.png")

    def set_(obj, attr, value):
        setattr(obj, attr, value)

    steps = []
    steps.append((3.0, lambda: (set_(s, "preset", "NONE"), set_(s, "scenario", "SOFT_STUDIO"),
                                set_(s, "shadow_style", "SOFT"))))

    # One-click bundle: sets the look and the shadow style together.
    steps.append((3.5, lambda: set_(s, "preset", "CARTOON_HALFTONE")))
    steps.append((0.2, lambda: set_(s, "preset", "NONE")))

    # Looks, one after another.
    for look in ("GOLDEN_HOUR", "NEON_NIGHT", "DRAMATIC", "COMIC_POP", "NOIR",
                 "SCI_FI_ICE", "HORROR_GREEN", "FOREST_CANOPY", "CANDLELIGHT"):
        steps.append((4.0, lambda v=look: set_(s, "scenario", v)))

    # Shadow styles, on the same look.
    steps.append((0.2, lambda: set_(s, "scenario", "CARTOON_DAY")))
    for style in ("SOFT", "CEL_CRISP", "HARD_KEY_SOFT_FILL", "KEY_ONLY",
                  "DIFFUSE_WRAP", "SHADOWLESS", "CEL_CRISP"):
        steps.append((4.0, lambda v=style: set_(s, "shadow_style", v)))

    # Morph sweep from one look to another.
    steps.append((0.2, lambda: (set_(s, "scenario", "GOLDEN_HOUR"),
                                set_(s, "morph_target", "NEON_NIGHT"),
                                set_(s, "shadow_style", "SOFT"))))
    for i in range(1, 13):
        steps.append((0.4, lambda v=i / 12.0: set_(s, "morph", v)))
    steps.append((1.0, lambda: set_(s, "morph", 0.0)))

    # Rig move: the lights are parented to the rig and aim at it.
    steps.append((0.2, lambda: set_(s, "scenario", "SOFT_STUDIO")))
    for i in range(1, 11):
        steps.append((0.4, lambda v=i / 10.0: (set_(rig.location, "x", 1.5 * v),
                                               set_(rig.rotation_euler, "z", 0.6 * v))))
    steps.append((0.2, lambda: (set_(rig.location, "x", 0.0),
                                set_(rig.rotation_euler, "z", 0.0))))

    # Halftone: dots are a render-time pass, so compare the rendered stills.
    steps.append((6.0, lambda: show_image(plain)))
    steps.append((7.0, lambda: show_image(halftone)))
    steps.append((2.0, back_to_view3d))

    steps.append((2.0, lambda: set_(s, "scenario", "SOFT_STUDIO")))
    return steps


def run_steps(steps):
    index = {"i": 0}

    def tick():
        i = index["i"]
        if i >= len(steps):
            log("walkthrough done")
            return None
        dwell, action = steps[i]
        index["i"] = i + 1
        try:
            action()
        except Exception:
            log("step %d failed: %s" % (i, traceback.format_exc()))
            return None
        return dwell

    return tick


def setup_and_run():
    log("setup start")
    win = bpy.context.window_manager.windows[0]
    with bpy.context.temp_override(window=win, screen=win.screen, area=win.screen.areas[0]):
        sys.path.insert(0, os.path.join(REPO, "demo"))
        sys.path.insert(0, REPO)
        import make_demo  # noqa: E402
        import gaffer  # noqa: E402

        scene = make_demo.build_scene()
        scene.render.resolution_x = 1280
        scene.render.resolution_y = 720
        gaffer.register()
        bpy.ops.gaffer.build()
        set_views()
    steps = build_steps(scene)
    log("setup ok, %d steps" % len(steps))
    bpy.app.timers.register(run_steps(steps), first_interval=1.0)
    return None


def start_once():
    if bpy.app.driver_namespace.get(FLAG):
        return None
    bpy.app.driver_namespace[FLAG] = True
    try:
        setup_and_run()
    except Exception:
        log("setup failed: " + traceback.format_exc())
    return None


bpy.app.timers.register(start_once, first_interval=2.0)

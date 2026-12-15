"""Build and render the Gaffer demo scene.

Run from the repo root:

    /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
        --python demo/make_demo.py -- [--quick]

Outputs (demo/out/):
    stills/NN_<scenario>.png   one still per built-in scenario
    stills/graded.png          a scenario graded from a generated reference image
    gaffer_morph.mp4           scenario-to-scenario morph with the rig orbiting
    gaffer_demo.blend          the finished scene

--quick renders a few frames at low resolution for a fast check.
"""

import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")
STILLS = os.path.join(OUT, "stills")

sys.path.insert(0, REPO)
import gaffer  # noqa: E402
from gaffer.presets import SCENARIOS  # noqa: E402

QUICK = "--quick" in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else False
RES_X, RES_Y = (640, 360) if QUICK else (1280, 720)
SAMPLES = 16 if QUICK else 64

# Morph sequence: each scenario holds, then morphs into the next.
SEQUENCE = ["GOLDEN_HOUR", "NEON_NIGHT", "SOFT_STUDIO", "DRAMATIC", "MOONLIT", "OVERCAST"]
FPS = 24
HOLD = 12 if QUICK else 24      # frames
MORPH = 12 if QUICK else 48     # frames
RIG_ORBIT_DEG = 25.0


def build_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = RES_X
    scene.render.resolution_y = RES_Y
    scene.render.resolution_percentage = 100
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = SAMPLES

    def material(name, base, roughness, metallic=0.0):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (*base, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        return mat

    def add(obj_ref, mat, smooth=False, subdiv=0):
        obj_ref.data.materials.append(mat)
        if smooth:
            for poly in obj_ref.data.polygons:
                poly.use_smooth = True
        if subdiv:
            mod = obj_ref.modifiers.new("Subdivision", "SUBSURF")
            mod.levels = subdiv
            mod.render_levels = subdiv
        return obj_ref

    # Neutral props so the colored lights and world carry the look.
    floor = bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, 0))
    floor = bpy.context.view_layer.objects.active
    add(floor, material("Floor", (0.75, 0.75, 0.75), 0.9))

    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.9, location=(0, 0, 0.9), segments=64, ring_count=32)
    sphere = bpy.context.view_layer.objects.active
    sphere.name = "Sphere"
    add(sphere, material("Glossy", (0.9, 0.86, 0.8), 0.22), smooth=True)

    bpy.ops.mesh.primitive_cube_add(size=1.1, location=(-1.7, 0.7, 0.55))
    cube = bpy.context.view_layer.objects.active
    cube.name = "Cube"
    cube.rotation_euler = (0, 0, math.radians(25))
    add(cube, material("Matte", (0.6, 0.6, 0.65), 0.6))

    bpy.ops.mesh.primitive_monkey_add(size=1.4, location=(1.7, 0.5, 0.75))
    monkey = bpy.context.view_layer.objects.active
    monkey.name = "Monkey"
    # Suzanne faces -Y by default; turn her to face the camera.
    monkey.rotation_euler = (0, 0, math.radians(46))
    add(monkey, material("Clay", (0.8, 0.8, 0.8), 0.45), smooth=True, subdiv=1)

    bpy.ops.mesh.primitive_torus_add(major_radius=0.55, minor_radius=0.2, location=(0.2, -1.8, 0.2))
    torus = bpy.context.view_layer.objects.active
    torus.name = "Torus"
    add(torus, material("Chrome", (0.9, 0.9, 0.9), 0.15, metallic=1.0), smooth=True)

    # Camera tracks an empty at the subject.
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, 0.9))
    target = bpy.context.view_layer.objects.active
    target.name = "Subject Target"

    bpy.ops.object.camera_add(location=(6.6, -6.4, 3.0))
    cam = bpy.context.view_layer.objects.active
    cam.name = "Demo Camera"
    cam.data.lens = 50
    con = cam.constraints.new(type="TRACK_TO")
    con.target = target
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    scene.camera = cam

    return scene


def render_still(scene, path):
    scene.render.image_settings.media_type = "IMAGE"
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("STILL", path)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def morph_plan(frame):
    """Return (base scenario, target scenario, morph amount) for a 0-based frame."""
    n = len(SEQUENCE)
    seg_len = HOLD + MORPH
    i = frame // seg_len
    local = frame % seg_len
    a = SEQUENCE[i % n]
    b = SEQUENCE[(i + 1) % n]
    if local < HOLD:
        return a, a, 0.0
    return a, b, smooth((local - HOLD + 1) / MORPH)


def total_frames():
    # Hold the final scenario for one HOLD at the end.
    return (len(SEQUENCE) - 1) * (HOLD + MORPH) + HOLD


def make_reference_image():
    """Generated sunset-like reference: cool blue shadows to warm orange highlights."""
    w, h = 256, 144
    img = bpy.data.images.new("Gaffer Reference", width=w, height=h, alpha=True)
    px = []
    for y in range(h):
        for x in range(w):
            u = x / (w - 1)
            v = y / (h - 1)
            r = 0.15 + 0.75 * u
            g = 0.2 + 0.35 * (1 - abs(u - 0.5) * 2) * 0.6 + 0.1 * v
            b = 0.45 - 0.35 * u + 0.05 * (1 - v)
            px.extend([max(0.0, min(1.0, r)), max(0.0, min(1.0, g)), max(0.0, min(1.0, b)), 1.0])
    img.pixels.foreach_set(px)
    return img


def render_stills(scene, s):
    os.makedirs(STILLS, exist_ok=True)
    for idx, key in enumerate(SEQUENCE, start=1):
        s.scenario = key
        render_still(scene, os.path.join(STILLS, f"{idx:02d}_{key.lower()}.png"))

    ref = make_reference_image()
    s.scenario = "SOFT_STUDIO"
    s.ref_image = ref
    res = bpy.ops.gaffer.grade_reference()
    assert res == {"FINISHED"}, res
    print("GRADED world", tuple(round(v, 3) for v in s.world_color),
          "key", tuple(round(v, 3) for v in s.key_color),
          "contrast", round(s.contrast, 3))
    render_still(scene, os.path.join(STILLS, "graded.png"))
    bpy.data.images.remove(ref)


def render_bundles(scene, s):
    """Render the halftone looks through the Render Still operator, so the
    halftone pass is exercised end to end."""
    for look, style, name in (
        ("CARTOON_DAY", "HALFTONE_CEL", "cartoon_halftone"),
        ("COMIC_POP", "COMIC_HALFTONE", "comic_book"),
        ("VINTAGE_FILM", "HALFTONE_SOFT", "newsprint_vintage"),
    ):
        s.scenario = look
        s.shadow_style = style
        path = os.path.join(STILLS, f"{name}.png")
        res = bpy.ops.gaffer.render_still(filepath=path)
        assert res == {"FINISHED"}, res
        print("HALFTONE", style, path)
    # Plain comparison for the halftone still: same look and lights, no dot pass.
    s.scenario = "CARTOON_DAY"
    s.shadow_style = "CEL_CRISP"
    render_still(scene, os.path.join(STILLS, "cartoon_cel_plain.png"))
    s.shadow_style = "SOFT"
    s.scenario = "SOFT_STUDIO"


def render_morph(scene, s):
    frames = total_frames()
    scene.frame_start = 1
    scene.frame_end = frames
    scene.render.fps = FPS
    scene.render.fps_base = 1.0

    def on_frame(sc, *_):
        f = sc.frame_current - sc.frame_start
        base, target, t = morph_plan(f)
        s_ = sc.gaffer
        # Set the target first: morph_target has no update callback.
        s_.morph_target = target
        if s_.scenario != base:
            s_.scenario = base  # resets morph to 0 and applies the base look
        s_.morph = t
        rig = bpy.data.objects.get("Gaffer_Rig")
        if rig is not None:
            phase = 2.0 * math.pi * f / max(1, frames)
            rig.rotation_euler.z = math.radians(RIG_ORBIT_DEG) * math.sin(phase)

    bpy.app.handlers.frame_change_pre.append(on_frame)
    try:
        scene.frame_set(1)
        on_frame(scene)
        scene.render.image_settings.media_type = "VIDEO"
        scene.render.image_settings.file_format = "FFMPEG"
        ff = scene.render.ffmpeg
        ff.format = "MPEG4"
        ff.codec = "H264"
        ff.constant_rate_factor = "MEDIUM"
        ff.ffmpeg_preset = "GOOD"
        ff.audio_codec = "NONE"
        scene.render.filepath = os.path.join(OUT, "gaffer_morph.mp4")
        bpy.ops.render.render(animation=True)
        print("VIDEO", scene.render.filepath, "frames", frames)
    finally:
        bpy.app.handlers.frame_change_pre.remove(on_frame)


def main():
    os.makedirs(OUT, exist_ok=True)
    scene = build_scene()
    gaffer.register()

    bpy.ops.gaffer.build()
    s = scene.gaffer
    s.intensity = 1.0
    s.temperature = 6500.0

    render_stills(scene, s)
    render_bundles(scene, s)
    render_morph(scene, s)

    # Save with the morph handler removed and a neutral look.
    s.morph = 0.0
    s.scenario = "SOFT_STUDIO"
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "gaffer_demo.blend"))
    print("SAVED", os.path.join(OUT, "gaffer_demo.blend"))


if __name__ == "__main__":
    main()

"""Encode the frames from record_walkthrough.py into demo/out/gaffer_walkthrough.mp4.

Blender's own video sequencer and FFmpeg do the encoding. The frame rate is
the number of captured frames divided by the real capture time, so the video
plays at the same pace as the walkthrough did.

Run it in the background:

    /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
        --python demo/encode_walkthrough.py
"""

import glob
import json
import os
import tempfile

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("GAFFER_WALK_OUT", os.path.join(os.path.dirname(HERE), "demo", "out", "gaffer_walkthrough.mp4"))
FRAMES = os.path.join(tempfile.gettempdir(), "gaffer_walkthrough_frames")
TIMELINE = os.path.join(FRAMES, "timeline.json")

with open(TIMELINE) as f:
    timeline = json.load(f)

names = sorted(os.path.basename(p) for p in glob.glob(os.path.join(FRAMES, "f*.png")))
assert names, "no frames found; run record_walkthrough.py first"
count = len(names)
fps = count / float(timeline["elapsed"])

probe = bpy.data.images.load(os.path.join(FRAMES, names[0]), check_existing=False)
src_w, src_h = probe.size
bpy.data.images.remove(probe)
# Output is 1080p. Frames are Retina window captures, so scale them down.
width, height = 1920, 1080

scene = bpy.context.scene
scene.render.resolution_x = width
scene.render.resolution_y = height
scene.render.resolution_percentage = 100
scene.render.fps = int(round(fps * 100))
scene.render.fps_base = 100.0
scene.frame_start = 1
scene.frame_end = count

scene.sequence_editor_create()
strip = scene.sequence_editor.strips.new_image(
    name="walkthrough", filepath=os.path.join(FRAMES, names[0]), channel=1, frame_start=1,
    fit_method="ORIGINAL")
strip.directory = FRAMES
for name in names[1:]:
    strip.elements.append(name)
strip.frame_final_duration = count
strip.transform.scale_x = width / float(src_w)
strip.transform.scale_y = width / float(src_w)

scene.render.image_settings.media_type = "VIDEO"
scene.render.image_settings.file_format = "FFMPEG"
ff = scene.render.ffmpeg
ff.format = "MPEG4"
ff.codec = "H264"
ff.constant_rate_factor = "MEDIUM"
ff.ffmpeg_preset = "GOOD"
ff.audio_codec = "NONE"
os.makedirs(os.path.dirname(OUT), exist_ok=True)
scene.render.filepath = OUT
bpy.ops.render.render(animation=True)
print("ENCODED", OUT, count, "frames at", round(fps, 3), "fps")

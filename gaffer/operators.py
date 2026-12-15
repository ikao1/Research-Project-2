"""Gaffer operators - GUI actions that drive nodes/rig."""

import os
import tempfile

import bpy
from .nodes import ensure_world_nodes, apply_world_settings
from .rig import ensure_rig, apply_rig, FILL_NAME, RIM_NAME
from .presets import SCENARIOS, get_scenario, get_shadow_style
from .color_grade import grade_from_image
from .halftone import halftone_file
from . import properties


def set_live_preview(context):
    """Switch 3D viewports to a lighting-accurate Rendered shading so that
    world/light slider changes are visible immediately."""
    screen = getattr(context, "screen", None)
    if not screen:
        return
    for area in screen.areas:
        if area.type != 'VIEW_3D':
            continue
        for space in area.spaces:
            if space.type != 'VIEW_3D':
                continue
            try:
                space.shading.type = 'RENDERED'
                space.shading.use_scene_lights = True
                space.shading.use_scene_world = True
            except Exception:
                pass


def set_rendered_everywhere():
    """Switch every 3D viewport in every open window to Rendered shading.

    Solid shading ignores scene lights and the world, so slider and look
    changes are invisible there. Gaffer scenes open in Rendered shading.
    """
    for win in bpy.context.window_manager.windows:
        for area in win.screen.areas:
            if area.type != 'VIEW_3D':
                continue
            for space in area.spaces:
                if space.type != 'VIEW_3D':
                    continue
                try:
                    space.shading.type = 'RENDERED'
                    space.shading.use_scene_lights = True
                    space.shading.use_scene_world = True
                except Exception:
                    pass


def _is_gaffer_scene():
    return bpy.data.objects.get("Gaffer_Rig") is not None


@bpy.app.handlers.persistent
def _on_file_loaded(*_args):
    if _is_gaffer_scene():
        set_rendered_everywhere()


def _on_addon_ready():
    if _is_gaffer_scene():
        set_rendered_everywhere()
    return None


def _remove_stale_load_handlers():
    # Reloading the addon makes new function objects, so match by name.
    for h in list(bpy.app.handlers.load_post):
        if getattr(h, "__name__", "") == "_on_file_loaded":
            bpy.app.handlers.load_post.remove(h)


def _sync_scene_to_settings(scene):
    s = scene.gaffer
    apply_world_settings(scene, {
        "strength": s.world_strength * s.intensity,
        "color": s.world_color,
        "env_mix": s.env_mix,
        "contrast": s.contrast,
        "rotation": s.world_rotation,
    })
    apply_rig(scene)


class GAFFER_OT_build(bpy.types.Operator):
    bl_idname = "gaffer.build"
    bl_label = "Build/Refresh Gaffer"
    bl_description = "Create or refresh the Gaffer world nodes and light rig"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        scene = context.scene
        ensure_world_nodes(scene)
        ensure_rig(context)
        # apply current scenario
        s = scene.gaffer
        preset = get_scenario(s.scenario)
        # trigger scenario update by assigning (calls update)
        s.scenario = s.scenario
        _sync_scene_to_settings(scene)
        set_live_preview(context)
        self.report({'INFO'}, "Gaffer rig and nodes ready")
        return {'FINISHED'}


class GAFFER_OT_apply_scenario(bpy.types.Operator):
    bl_idname = "gaffer.apply_scenario"
    bl_label = "Apply Scenario"
    bl_description = "Apply the selected lighting scenario to nodes and rig"
    bl_options = {'REGISTER', 'UNDO'}

    scenario: bpy.props.StringProperty()

    def execute(self, context):
        s = context.scene.gaffer
        s.scenario = self.scenario or s.scenario
        return {'FINISHED'}


class GAFFER_OT_save_scenario(bpy.types.Operator):
    bl_idname = "gaffer.save_scenario"
    bl_label = "Save Current Look"
    bl_description = "Save the current lighting to the Scenario Library, named by the Name field"
    bl_options = {'REGISTER', 'UNDO'}

    name: bpy.props.StringProperty(name="Name", default="")

    def execute(self, context):
        s = context.scene.gaffer
        name = (self.name or s.library_name).strip() or f"Look {len(s.saved_scenarios) + 1}"
        item = s.saved_scenarios.add()
        item.name = name
        item.look = s.scenario
        item.world_color = s.world_color
        item.world_strength = s.world_strength
        item.env_mix = s.env_mix
        item.contrast = s.contrast
        item.world_rotation = s.world_rotation
        item.intensity = s.intensity
        item.temperature = s.temperature
        item.shadow_style = s.shadow_style
        item.key_energy = s.key_energy
        item.key_color = s.key_color
        item.key_offset = s.key_offset
        item.fill_energy = s.fill_energy
        item.fill_color = s.fill_color
        item.fill_offset = s.fill_offset
        item.rim_energy = s.rim_energy
        item.rim_color = s.rim_color
        item.rim_offset = s.rim_offset
        rig = bpy.data.objects.get("Gaffer_Rig")
        item.has_rig = rig is not None
        if rig is not None:
            item.rig_location = rig.location
            item.rig_rotation = rig.rotation_euler
            item.rig_scale = rig.scale
        s.saved_index = len(s.saved_scenarios) - 1
        s.library_name = ""
        self.report({'INFO'}, f"Saved look '{name}'")
        return {'FINISHED'}


class GAFFER_OT_load_scenario(bpy.types.Operator):
    bl_idname = "gaffer.load_scenario"
    bl_label = "Load Selected Look"
    bl_description = "Load the selected look from the Scenario Library"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        s = context.scene.gaffer
        if not s.saved_scenarios:
            self.report({'WARNING'}, "Library is empty. Type a name and press Save Current Look first.")
            return {'CANCELLED'}
        idx = min(max(s.saved_index, 0), len(s.saved_scenarios) - 1)
        item = s.saved_scenarios[idx]
        # Restore the look name first. Setting the look applies its values, and
        # the saved values below replace them. Entries saved before this field
        # have no look name and skip this step.
        if item.look in SCENARIOS:
            s.scenario = item.look
        s.world_color = item.world_color
        s.world_strength = item.world_strength
        s.env_mix = item.env_mix
        s.contrast = item.contrast
        s.world_rotation = item.world_rotation
        s.intensity = item.intensity
        s.temperature = item.temperature
        s.shadow_style = item.shadow_style
        s.key_energy = item.key_energy
        s.key_color = item.key_color
        s.key_offset = item.key_offset
        s.fill_energy = item.fill_energy
        s.fill_color = item.fill_color
        s.fill_offset = item.fill_offset
        s.rim_energy = item.rim_energy
        s.rim_color = item.rim_color
        s.rim_offset = item.rim_offset
        _sync_scene_to_settings(context.scene)
        rig = bpy.data.objects.get("Gaffer_Rig")
        if rig is not None and item.has_rig:
            rig.location = item.rig_location
            rig.rotation_euler = item.rig_rotation
            rig.scale = item.rig_scale
        self.report({'INFO'}, f"Loaded look '{item.name}'")
        return {'FINISHED'}


class GAFFER_OT_delete_scenario(bpy.types.Operator):
    bl_idname = "gaffer.delete_scenario"
    bl_label = "Delete Scenario"
    bl_description = "Delete selected saved scenario"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        s = context.scene.gaffer
        if not s.saved_scenarios:
            return {'CANCELLED'}
        idx = min(s.saved_index, len(s.saved_scenarios) - 1)
        name = s.saved_scenarios[idx].name
        s.saved_scenarios.remove(idx)
        s.saved_index = max(0, idx - 1)
        self.report({'INFO'}, f"Deleted '{name}'")
        return {'FINISHED'}


class GAFFER_OT_select_rig(bpy.types.Operator):
    bl_idname = "gaffer.select_rig"
    bl_label = "Select Rig"
    bl_description = "Select the Gaffer rig controller in the viewport"

    def execute(self, context):
        rig = bpy.data.objects.get("Gaffer_Rig")
        if not rig:
            self.report({'WARNING'}, "Build Gaffer first")
            return {'CANCELLED'}
        bpy.ops.object.select_all(action='DESELECT')
        rig.select_set(True)
        context.view_layer.objects.active = rig
        return {'FINISHED'}


class GAFFER_OT_grade_reference(bpy.types.Operator):
    bl_idname = "gaffer.grade_reference"
    bl_label = "Grade From Reference"
    bl_description = "Sample the reference image and drive lighting colors/contrast"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        s = context.scene.gaffer
        img = s.ref_image
        if not img:
            self.report({'WARNING'}, "Select a reference image first")
            return {'CANCELLED'}
        ok = grade_from_image(context.scene, img)
        if not ok:
            self.report({'WARNING'}, "Could not read image pixels")
            return {'CANCELLED'}
        # apply current values to nodes/rig
        from .rig import apply_rig
        from .nodes import apply_world_settings
        apply_world_settings(context.scene, {
            "strength": s.world_strength * s.intensity,
            "color": s.world_color,
            "env_mix": s.env_mix,
            "contrast": s.contrast,
            "rotation": s.world_rotation,
        })
        apply_rig(context.scene)
        self.report({'INFO'}, f"Graded from {img.name}")
        return {'FINISHED'}


class GAFFER_OT_live_preview(bpy.types.Operator):
    bl_idname = "gaffer.live_preview"
    bl_label = "Live Preview"
    bl_description = "Switch viewports to Rendered shading so world and light changes are visible"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        set_live_preview(context)
        s = context.scene.gaffer
        s.scenario = s.scenario
        self.report({'INFO'}, "Live preview (Rendered) enabled")
        return {'FINISHED'}


def _render_key_only(scene, path):
    """Render the key light alone on a transparent background, for the shadow mask.

    Fill, rim and the world are switched off and the film is made transparent.
    The Gaffer state is restored from the settings afterwards.
    """
    s = scene.gaffer
    world = scene.world
    bg = world.node_tree.nodes.get("GAFFER_BACKGROUND") if world and world.node_tree else None
    try:
        if bg is not None:
            bg.inputs["Strength"].default_value = 0.0
        for name in (FILL_NAME, RIM_NAME):
            light = bpy.data.objects.get(name)
            if light is not None:
                light.data.energy = 0.0
        scene.render.film_transparent = True
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
    finally:
        _sync_scene_to_settings(scene)


class GAFFER_OT_render_still(bpy.types.Operator):
    bl_idname = "gaffer.render_still"
    bl_label = "Render Still"
    bl_description = (
        "Render the current frame to a PNG. If the shadow style has a halftone "
        "pass, a key-only shadow pass is also rendered and the dots are applied "
        "to the file (renders only, not the viewport)"
    )
    bl_options = {'REGISTER'}

    filepath: bpy.props.StringProperty(
        name="Output",
        subtype='FILE_PATH',
        default="//gaffer_still.png",
    )

    def execute(self, context):
        scene = context.scene
        style = get_shadow_style(scene.gaffer.shadow_style)
        halftone = style.get("halftone")
        path = bpy.path.abspath(self.filepath)

        img = scene.render.image_settings
        saved = (img.media_type, img.file_format, img.color_mode)
        old_path = scene.render.filepath
        old_transparent = scene.render.film_transparent
        key_path = os.path.join(tempfile.gettempdir(), f"gaffer_key_{os.getpid()}.png")
        cell = None
        try:
            if halftone:
                # The halftone pass reads the files back, so write RGBA PNGs.
                img.media_type = 'IMAGE'
                img.file_format = 'PNG'
                img.color_mode = 'RGBA'
            scene.render.film_transparent = False
            scene.render.filepath = path
            bpy.ops.render.render(write_still=True)
            if halftone:
                _render_key_only(scene, key_path)
                cell = halftone_file(
                    path, key_path, halftone["cell"], halftone["threshold"], halftone["amount"]
                )
        finally:
            scene.render.filepath = old_path
            scene.render.film_transparent = old_transparent
            img.media_type, img.file_format, img.color_mode = saved
            if os.path.exists(key_path):
                os.remove(key_path)

        if cell:
            self.report({'INFO'}, f"Rendered {path} with halftone ({cell} px cells)")
        else:
            self.report({'INFO'}, f"Rendered {path}")
        return {'FINISHED'}


class GAFFER_OT_reset_all(bpy.types.Operator):
    bl_idname = "gaffer.reset_all"
    bl_label = "Reset All"
    bl_description = "Reset every Gaffer section to the default look (Soft Studio). The Scenario Library is kept"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        properties.reset_all(context.scene)
        self.report({'INFO'}, "Gaffer reset to defaults")
        return {'FINISHED'}


class GAFFER_OT_reset_section(bpy.types.Operator):
    bl_idname = "gaffer.reset_section"
    bl_label = "Reset Section"
    bl_description = "Reset this section to the default look"
    bl_options = {'REGISTER', 'UNDO'}

    section: bpy.props.EnumProperty(
        name="Section",
        items=(
            ("world", "World", ""),
            ("rig", "Rig", ""),
            ("lights", "Lights", ""),
            ("morph", "Morph", ""),
        ),
    )

    def execute(self, context):
        properties.reset_section(context.scene, self.section)
        return {'FINISHED'}


CLASSES = (
    GAFFER_OT_build,
    GAFFER_OT_apply_scenario,
    GAFFER_OT_save_scenario,
    GAFFER_OT_load_scenario,
    GAFFER_OT_delete_scenario,
    GAFFER_OT_select_rig,
    GAFFER_OT_grade_reference,
    GAFFER_OT_live_preview,
    GAFFER_OT_render_still,
    GAFFER_OT_reset_all,
    GAFFER_OT_reset_section,
)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    _remove_stale_load_handlers()
    bpy.app.handlers.load_post.append(_on_file_loaded)
    # The file may already be open when the addon is enabled, so also check once
    # the window exists.
    if not bpy.app.timers.is_registered(_on_addon_ready):
        bpy.app.timers.register(_on_addon_ready, first_interval=0.5)


def unregister():
    _remove_stale_load_handlers()
    if bpy.app.timers.is_registered(_on_addon_ready):
        bpy.app.timers.unregister(_on_addon_ready)
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)

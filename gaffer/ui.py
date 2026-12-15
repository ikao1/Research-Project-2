"""Gaffer N-panel UI.

Every icon comes from ICONS, so the test suite can check that each name exists
in the running Blender version.
"""

import bpy

from .presets import get_shadow_style

ICONS = {
    # Main panel and tools
    "main": "OUTLINER_OB_LIGHT",
    "build": "FILE_REFRESH",
    "live": "SHADING_RENDERED",
    "reset": "LOOP_BACK",
    "render": "RENDER_STILL",
    "info": "INFO",
    # Main controls
    "scenario": "COLOR",
    "shadow": "SHADING_SOLID",
    "intensity": "LIGHT_SUN",
    "temperature": "TEMP",
    "contrast": "SHARPCURVE",
    # World
    "world": "WORLD",
    "world_color": "COLOR",
    "world_strength": "WORLD_DATA",
    "world_rotation": "ORIENTATION_GIMBAL",
    "env_mix": "NODE_COMPOSITING",
    # Rig
    "rig": "OUTLINER_OB_EMPTY",
    "rig_location": "OBJECT_ORIGIN",
    "rig_rotation": "ORIENTATION_LOCAL",
    "rig_scale": "FULLSCREEN_ENTER",
    # Lights
    "lights": "LIGHT_AREA",
    "key": "LIGHT_SPOT",
    "fill": "LIGHT_AREA",
    "rim": "LIGHT_POINT",
    "light_energy": "LIGHT_DATA",
    "light_color": "COLOR",
    "light_offset": "OBJECT_ORIGIN",
    # Scenario library
    "library": "BOOKMARKS",
    "library_add": "ADD",
    "library_remove": "REMOVE",
    "library_load": "IMPORT",
    "list_item": "OUTLINER_OB_LIGHT",
    # Morph and grade
    "morph": "ARROW_LEFTRIGHT",
    "morph_target": "COLOR",
    "reference": "IMAGE_DATA",
    "grade": "EYEDROPPER",
    # Grease Pencil
    "gp": "OUTLINER_OB_GREASEPENCIL",
    "gp_new": "ADD",
    "gp_pick": "EYEDROPPER",
    "gp_layer": "LAYER_ACTIVE",
    "gp_add_layer": "LAYER_USED",
    "gp_opacity": "HIDE_OFF",
    "gp_thickness": "BRUSH_DATA",
    "gp_color": "COLOR",
    "gp_colorize": "MOD_TINT",
    "gp_blend": "NODETREE",
    "gp_lights": "OUTLINER_OB_LIGHT",
    "gp_front": "SHADING_WIRE",
}

# (label, icon key, energy prop, color prop, offset prop)
LIGHTS = (
    ("Key", "key", "key_energy", "key_color", "key_offset"),
    ("Fill", "fill", "fill_energy", "fill_color", "fill_offset"),
    ("Rim", "rim", "rim_energy", "rim_color", "rim_offset"),
)


def _reset_button(layout, section):
    op = layout.operator("gaffer.reset_section", text="", icon=ICONS["reset"], emboss=False)
    op.section = section


def _header(layout, icon_key, section=None):
    layout.label(icon=ICONS[icon_key])
    if section is not None:
        _reset_button(layout, section)


class GAFFER_UL_scenarios(bpy.types.UIList):
    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        layout.label(text=item.name, icon=ICONS["list_item"])


class GAFFER_PT_main(bpy.types.Panel):
    bl_label = "Gaffer"
    bl_idname = "GAFFER_PT_main"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Gaffer"

    def draw_header(self, context):
        self.layout.label(icon=ICONS["main"])

    def draw(self, context):
        layout = self.layout
        s = context.scene.gaffer
        row = layout.row(align=True)
        row.operator("gaffer.build", icon=ICONS["build"], text="Build")
        row.operator("gaffer.live_preview", icon=ICONS["live"], text="Live")
        row.operator("gaffer.reset_all", icon=ICONS["reset"], text="Reset")
        layout.prop(s, "scenario", icon=ICONS["scenario"])
        layout.prop(s, "shadow_style", icon=ICONS["shadow"])
        layout.prop(s, "intensity", slider=True, icon=ICONS["intensity"])
        layout.prop(s, "temperature", slider=True, icon=ICONS["temperature"])
        layout.prop(s, "contrast", slider=True, icon=ICONS["contrast"])
        layout.separator()
        if get_shadow_style(s.shadow_style).get("halftone"):
            layout.label(text="Halftone applies to Render Still output only", icon=ICONS["info"])
        layout.operator("gaffer.render_still", icon=ICONS["render"])


class GAFFER_PT_world(bpy.types.Panel):
    bl_label = "World"
    bl_idname = "GAFFER_PT_world"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Gaffer"
    bl_parent_id = "GAFFER_PT_main"
    bl_options = {'DEFAULT_CLOSED'}

    def draw_header(self, context):
        _header(self.layout, "world", "world")

    def draw(self, context):
        layout = self.layout
        s = context.scene.gaffer
        layout.prop(s, "world_color", icon=ICONS["world_color"])
        layout.prop(s, "world_strength", icon=ICONS["world_strength"])
        layout.prop(s, "world_rotation", icon=ICONS["world_rotation"])
        layout.prop(s, "env_mix", slider=True, icon=ICONS["env_mix"])


class GAFFER_PT_rig(bpy.types.Panel):
    bl_label = "Rig"
    bl_idname = "GAFFER_PT_rig"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Gaffer"
    bl_parent_id = "GAFFER_PT_main"
    bl_options = {'DEFAULT_CLOSED'}

    def draw_header(self, context):
        _header(self.layout, "rig", "rig")

    def draw(self, context):
        layout = self.layout
        layout.operator("gaffer.select_rig", icon=ICONS["rig"])
        rig = bpy.data.objects.get("Gaffer_Rig")
        if rig is None:
            layout.label(text="Build Gaffer first", icon=ICONS["info"])
            return
        layout.prop(rig, "location", icon=ICONS["rig_location"])
        layout.prop(rig, "rotation_euler", index=2, text="Rotation Z", icon=ICONS["rig_rotation"])
        layout.prop(rig, "scale", icon=ICONS["rig_scale"])
        layout.label(text="Also movable in the viewport (G / R / S)", icon=ICONS["info"])


class GAFFER_PT_lights(bpy.types.Panel):
    bl_label = "Lights"
    bl_idname = "GAFFER_PT_lights"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Gaffer"
    bl_parent_id = "GAFFER_PT_main"
    bl_options = {'DEFAULT_CLOSED'}

    def draw_header(self, context):
        _header(self.layout, "lights", "lights")

    def draw(self, context):
        layout = self.layout
        s = context.scene.gaffer
        for name, icon_key, energy, color, offset in LIGHTS:
            box = layout.box()
            box.label(text=name, icon=ICONS[icon_key])
            box.prop(s, energy, icon=ICONS["light_energy"])
            box.prop(s, color, icon=ICONS["light_color"])
            box.prop(s, offset, icon=ICONS["light_offset"])


class GAFFER_PT_library(bpy.types.Panel):
    bl_label = "Scenario Library"
    bl_idname = "GAFFER_PT_library"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Gaffer"
    bl_parent_id = "GAFFER_PT_main"
    bl_options = {'DEFAULT_CLOSED'}

    def draw_header(self, context):
        # No reset here: saved looks are data the user keeps.
        self.layout.label(icon=ICONS["library"])

    def draw(self, context):
        layout = self.layout
        s = context.scene.gaffer
        row = layout.row()
        row.template_list("GAFFER_UL_scenarios", "", s, "saved_scenarios", s, "saved_index", rows=4)
        col = row.column(align=True)
        col.operator("gaffer.save_scenario", icon=ICONS["library_add"], text="")
        col.operator("gaffer.delete_scenario", icon=ICONS["library_remove"], text="")
        layout.operator("gaffer.load_scenario", icon=ICONS["library_load"])


class GAFFER_PT_morph(bpy.types.Panel):
    bl_label = "Morph / Grade"
    bl_idname = "GAFFER_PT_morph"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Gaffer"
    bl_parent_id = "GAFFER_PT_main"
    bl_options = {'DEFAULT_CLOSED'}

    def draw_header(self, context):
        _header(self.layout, "morph", "morph")

    def draw(self, context):
        layout = self.layout
        s = context.scene.gaffer
        layout.prop(s, "morph_target", icon=ICONS["morph_target"])
        layout.prop(s, "morph", slider=True, icon=ICONS["morph"])
        layout.separator()
        layout.prop(s, "ref_image", icon=ICONS["reference"])
        layout.operator("gaffer.grade_reference", icon=ICONS["grade"])


class GAFFER_PT_grease_pencil(bpy.types.Panel):
    bl_label = "Grease Pencil"
    bl_idname = "GAFFER_PT_grease_pencil"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Gaffer"
    bl_parent_id = "GAFFER_PT_main"
    bl_options = {'DEFAULT_CLOSED'}

    def draw_header(self, context):
        _header(self.layout, "gp", "grease_pencil")

    def draw(self, context):
        layout = self.layout
        s = context.scene.gaffer
        row = layout.row(align=True)
        row.operator("gaffer.gp_create", icon=ICONS["gp_new"], text="New")
        row.operator("gaffer.gp_pick_active", icon=ICONS["gp_pick"], text="Pick Active")
        obj = s.gp_object
        if obj is None or obj.type != 'GREASEPENCIL':
            layout.label(text="Select a Grease Pencil object", icon=ICONS["info"])
            return
        box = layout.box()
        box.label(text=obj.name, icon=ICONS["gp"])
        layers = obj.data.layers
        box.label(text=f"Layers: {len(layers)}")
        if len(layers):
            idx = min(max(s.gp_layer_index, 0), len(layers) - 1)
            box.label(text=f"Active: {layers[idx].name}", icon=ICONS["gp_layer"])
            box.prop(s, "gp_layer_index", icon=ICONS["gp_layer"])
        box.operator("gaffer.gp_add_layer", icon=ICONS["gp_add_layer"], text="Add Layer")
        box.prop(s, "gp_layer_opacity", slider=True, icon=ICONS["gp_opacity"])
        box.prop(s, "gp_stroke_radius", slider=True, icon=ICONS["gp_thickness"])
        box.prop(s, "gp_tint_color", icon=ICONS["gp_color"])
        box.prop(s, "gp_colorize", slider=True, icon=ICONS["gp_colorize"])
        box.prop(s, "gp_blend_mode", icon=ICONS["gp_blend"])
        box.prop(s, "gp_use_lights", icon=ICONS["gp_lights"])
        box.prop(s, "gp_show_in_front", icon=ICONS["gp_front"])


CLASSES = (
    GAFFER_UL_scenarios,
    GAFFER_PT_main,
    GAFFER_PT_world,
    GAFFER_PT_rig,
    GAFFER_PT_lights,
    GAFFER_PT_library,
    GAFFER_PT_morph,
    GAFFER_PT_grease_pencil,
)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)

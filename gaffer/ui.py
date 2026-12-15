"""Gaffer N-panel UI."""

import bpy

from .presets import get_shadow_style


class GAFFER_UL_scenarios(bpy.types.UIList):
    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        layout.label(text=item.name, icon='LIGHT')


class GAFFER_PT_main(bpy.types.Panel):
    bl_label = "Gaffer"
    bl_idname = "GAFFER_PT_main"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Gaffer"

    def draw(self, context):
        layout = self.layout
        s = context.scene.gaffer
        row = layout.row(align=True)
        row.operator("gaffer.build", icon='TOOL_SETTINGS', text="Build / Refresh Gaffer")
        row.operator("gaffer.live_preview", icon='RESTRICT_VIEW_OFF', text="Live")
        layout.prop(s, "preset")
        layout.prop(s, "scenario")
        layout.prop(s, "shadow_style")
        layout.prop(s, "intensity", slider=True)
        layout.prop(s, "temperature")
        layout.prop(s, "contrast", slider=True)
        layout.separator()
        if get_shadow_style(s.shadow_style).get("halftone"):
            layout.label(text="Halftone applies to Render Still output only", icon='INFO')
        layout.operator("gaffer.render_still", icon='RENDER_STILL')


class GAFFER_PT_world(bpy.types.Panel):
    bl_label = "World"
    bl_idname = "GAFFER_PT_world"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Gaffer"
    bl_parent_id = "GAFFER_PT_main"
    bl_options = {'DEFAULT_CLOSED'}

    def draw(self, context):
        layout = self.layout
        s = context.scene.gaffer
        layout.prop(s, "world_color")
        layout.prop(s, "world_strength")
        layout.prop(s, "world_rotation")
        layout.prop(s, "env_mix", slider=True)


class GAFFER_PT_rig(bpy.types.Panel):
    bl_label = "Rig"
    bl_idname = "GAFFER_PT_rig"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Gaffer"
    bl_parent_id = "GAFFER_PT_main"
    bl_options = {'DEFAULT_CLOSED'}

    def draw(self, context):
        layout = self.layout
        layout.operator("gaffer.select_rig", icon='OBJECT_DATA')
        rig = bpy.data.objects.get("Gaffer_Rig")
        if rig is None:
            layout.label(text="Build Gaffer first", icon='INFO')
            return
        layout.prop(rig, "location")
        layout.prop(rig, "rotation_euler", index=2, text="Rotation Z")
        layout.prop(rig, "scale")
        layout.label(text="Also movable in the viewport (G / R / S)", icon='INFO')


class GAFFER_PT_lights(bpy.types.Panel):
    bl_label = "Lights"
    bl_idname = "GAFFER_PT_lights"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Gaffer"
    bl_parent_id = "GAFFER_PT_main"
    bl_options = {'DEFAULT_CLOSED'}

    def draw(self, context):
        layout = self.layout
        s = context.scene.gaffer
        for name, e, c, o in [
            ("Key", "key_energy", "key_color", "key_offset"),
            ("Fill", "fill_energy", "fill_color", "fill_offset"),
            ("Rim", "rim_energy", "rim_color", "rim_offset"),
        ]:
            box = layout.box()
            box.label(text=name)
            box.prop(s, e)
            box.prop(s, c)
            box.prop(s, o)


class GAFFER_PT_library(bpy.types.Panel):
    bl_label = "Scenario Library"
    bl_idname = "GAFFER_PT_library"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Gaffer"
    bl_parent_id = "GAFFER_PT_main"
    bl_options = {'DEFAULT_CLOSED'}

    def draw(self, context):
        layout = self.layout
        s = context.scene.gaffer
        row = layout.row()
        row.template_list("GAFFER_UL_scenarios", "", s, "saved_scenarios", s, "saved_index", rows=4)
        col = row.column(align=True)
        col.operator("gaffer.save_scenario", icon='ADD', text="")
        col.operator("gaffer.delete_scenario", icon='REMOVE', text="")
        layout.operator("gaffer.load_scenario", icon='IMPORT')


class GAFFER_PT_morph(bpy.types.Panel):
    bl_label = "Morph / Grade"
    bl_idname = "GAFFER_PT_morph"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Gaffer"
    bl_parent_id = "GAFFER_PT_main"
    bl_options = {'DEFAULT_CLOSED'}

    def draw(self, context):
        layout = self.layout
        s = context.scene.gaffer
        layout.prop(s, "morph_target")
        layout.prop(s, "morph", slider=True)
        layout.separator()
        layout.prop(s, "ref_image")
        layout.operator("gaffer.grade_reference", icon='COLOR')


class GAFFER_PT_grease_pencil(bpy.types.Panel):
    bl_label = "Grease Pencil"
    bl_idname = "GAFFER_PT_grease_pencil"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Gaffer"
    bl_parent_id = "GAFFER_PT_main"
    bl_options = {'DEFAULT_CLOSED'}

    def draw(self, context):
        layout = self.layout
        s = context.scene.gaffer
        row = layout.row(align=True)
        row.operator("gaffer.gp_create", icon='ADD', text="New")
        row.operator("gaffer.gp_pick_active", icon='RESTRICT_SELECT_OFF', text="Pick Active")
        obj = s.gp_object
        if obj is None or obj.type != 'GREASEPENCIL':
            layout.label(text="Select a Grease Pencil object", icon='INFO')
            return
        box = layout.box()
        box.label(text=obj.name, icon='COLOR')
        layers = obj.data.layers
        box.label(text=f"Layers: {len(layers)}")
        if len(layers):
            idx = min(max(s.gp_layer_index, 0), len(layers) - 1)
            box.label(text=f"Active: {layers[idx].name}")
            box.prop(s, "gp_layer_index")
        box.operator("gaffer.gp_add_layer", icon='ADD', text="Add Layer")
        box.prop(s, "gp_layer_opacity", slider=True)
        box.prop(s, "gp_stroke_radius", slider=True)
        box.prop(s, "gp_tint_color")
        box.prop(s, "gp_colorize", slider=True)
        box.prop(s, "gp_blend_mode")
        box.prop(s, "gp_use_lights")
        box.prop(s, "gp_show_in_front")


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

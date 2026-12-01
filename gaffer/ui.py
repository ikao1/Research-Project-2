"""Gaffer N-panel UI."""

import bpy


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
        layout.operator("gaffer.build", icon='TOOL_SETTINGS', text="Build / Refresh Gaffer")
        layout.prop(s, "scenario")
        layout.prop(s, "intensity", slider=True)
        layout.prop(s, "temperature")
        layout.prop(s, "contrast", slider=True)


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
        s = context.scene.gaffer
        layout.operator("gaffer.select_rig", icon='OBJECT_DATA')
        layout.prop(s, "rig_location")
        layout.prop(s, "rig_rotation")
        layout.prop(s, "rig_scale")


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


CLASSES = (
    GAFFER_UL_scenarios,
    GAFFER_PT_main,
    GAFFER_PT_world,
    GAFFER_PT_rig,
    GAFFER_PT_lights,
    GAFFER_PT_library,
    GAFFER_PT_morph,
)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)

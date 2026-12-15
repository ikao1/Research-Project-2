bl_info = {
    "name": "Gaffer - Stylized Lighting Tool",
    "author": "ikao1",
    "version": (0, 4, 0),
    "blender": (5, 2, 0),
    "location": "View3D > N-panel > Gaffer",
    "description": "GUI-driven stylized lighting scenarios that control world/light nodes and Grease Pencil directly",
    "category": "Lighting",
}

import importlib

from . import nodes, presets, color_grade, halftone, rig, greasepencil, properties, operators, ui

_modules = (nodes, presets, color_grade, halftone, rig, greasepencil, properties, operators, ui)


def register():
    for m in _modules:
        importlib.reload(m)
    properties.register()
    operators.register()
    ui.register()


def unregister():
    ui.unregister()
    operators.unregister()
    properties.unregister()


if __name__ == "__main__":
    register()

bl_info = {
    "name": "Gaffer - Stylized Lighting Tool",
    "author": "ikao1",
    "version": (0, 1, 0),
    "blender": (4, 0, 0),
    "location": "View3D > N-panel > Gaffer",
    "description": "GUI-driven stylized lighting scenarios that control world/light nodes directly",
    "category": "Lighting",
}

import importlib

from . import nodes, presets, color_grade, rig, properties, operators, ui

_modules = (nodes, presets, color_grade, rig, properties, operators, ui)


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

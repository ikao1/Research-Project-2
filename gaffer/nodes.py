"""Node management for Gaffer.

Creates and drives a deterministic World node setup. All GUI controls route
through these helpers so users never touch nodes directly.

World graph:

    Color (RGB) -------------------------------+
                                               Mix (A=color, B=sky,
    Sky (sun_rotation = world rotation) -------+     Factor=env_mix)
                                               -> Contrast (x k + offset)
                                               -> Clamp (>= 0)
                                               -> Background -> World Output
"""

import bpy

TAG = "GAFFER"


def _ensure_world(scene):
    world = scene.world
    if world is None:
        world = bpy.data.worlds.new("Gaffer World")
        scene.world = world
    if hasattr(world, "use_nodes"):
        world.use_nodes = True
    return world


def _nt(world):
    return world.node_tree


def _find(nt, name):
    return nt.nodes.get(name)


def _socket(sockets, identifier):
    """Look up a socket by its stable identifier (names repeat on Mix nodes)."""
    for sock in sockets:
        if sock.identifier == identifier:
            return sock
    raise KeyError(identifier)


def _named(nt, bl_idname, name, label=None, location=(0, 0)):
    node = _find(nt, name)
    if node is None or node.bl_idname != bl_idname:
        if node is not None:
            nt.nodes.remove(node)
        node = nt.nodes.new(bl_idname)
        node.name = name
        node.label = label or name.replace(f"{TAG}_", "").replace("_", " ").title()
        node.location = location
    return node


def _link(nt, out_socket, in_socket):
    if out_socket is None or in_socket is None:
        return
    for link in list(in_socket.links):
        if link.from_socket == out_socket:
            return
    # Managed inputs take exactly one link.
    for link in list(in_socket.links):
        nt.links.remove(link)
    nt.links.new(out_socket, in_socket)


def ensure_world_nodes(scene):
    """Create/update the managed world node graph and return key nodes."""
    world = _ensure_world(scene)
    nt = _nt(world)

    # Nodes from v0.2 that are no longer part of the chain.
    for stale in ("GAFFER_ENV", "GAFFER_MAPPING", "GAFFER_TEXCOORD"):
        node = _find(nt, stale)
        if node is not None:
            nt.nodes.remove(node)

    out = _named(nt, "ShaderNodeOutputWorld", f"{TAG}_OUTPUT", "Gaffer Output", (900, 0))
    bg = _named(nt, "ShaderNodeBackground", f"{TAG}_BACKGROUND", "Gaffer Background", (700, 0))
    clamp = _named(nt, "ShaderNodeVectorMath", f"{TAG}_CLAMP", "Gaffer Clamp", (500, 0))
    contrast = _named(nt, "ShaderNodeVectorMath", f"{TAG}_CONTRAST", "Gaffer Contrast", (300, 0))
    mix = _named(nt, "ShaderNodeMix", f"{TAG}_ENV_MIX", "Gaffer Color/Sky Mix", (100, 0))
    color = _named(nt, "ShaderNodeRGB", f"{TAG}_COLOR", "Gaffer Color", (-150, 150))
    sky = _named(nt, "ShaderNodeTexSky", f"{TAG}_SKY", "Gaffer Sky", (-150, -100))

    # Assigning an RNA property triggers an update even when the value is
    # unchanged, so only write the fixed settings when they differ.
    if mix.data_type != "RGBA":
        mix.data_type = "RGBA"
    if not mix.clamp_factor:
        mix.clamp_factor = True
    if contrast.operation != "MULTIPLY_ADD":
        contrast.operation = "MULTIPLY_ADD"
    if clamp.operation != "MAXIMUM":
        clamp.operation = "MAXIMUM"
    if tuple(clamp.inputs[1].default_value) != (0.0, 0.0, 0.0):
        clamp.inputs[1].default_value = (0.0, 0.0, 0.0)

    _link(nt, color.outputs["Color"], _socket(mix.inputs, "A_Color"))
    _link(nt, sky.outputs["Color"], _socket(mix.inputs, "B_Color"))
    _link(nt, _socket(mix.outputs, "Result_Color"), contrast.inputs[0])
    _link(nt, contrast.outputs[0], clamp.inputs[0])
    _link(nt, clamp.outputs[0], bg.inputs["Color"])
    _link(nt, bg.outputs["Background"], out.inputs["Surface"])

    out.is_active_output = True
    return {
        "world": world,
        "nt": nt,
        "output": out,
        "background": bg,
        "clamp": clamp,
        "contrast": contrast,
        "mix": mix,
        "color": color,
        "sky": sky,
    }


def apply_world_settings(scene, settings):
    """Drive world nodes from a settings dict. Keys are optional:
    strength, color, env_mix (0 = solid color, 1 = sky), contrast, rotation."""
    nodes = ensure_world_nodes(scene)
    bg = nodes["background"]
    color = nodes["color"]
    mix = nodes["mix"]
    contrast = nodes["contrast"]
    sky = nodes["sky"]

    if "strength" in settings:
        bg.inputs["Strength"].default_value = float(settings["strength"])
    if "color" in settings:
        c = settings["color"]
        color.outputs["Color"].default_value = (float(c[0]), float(c[1]), float(c[2]), 1.0)
    if "env_mix" in settings:
        _socket(mix.inputs, "Factor_Float").default_value = float(settings["env_mix"])
    if "contrast" in settings:
        # Contrast around a 0.5 pivot: out = (in - 0.5) * k + 0.5 = in * k + 0.5 * (1 - k)
        k = max(0.0, float(settings["contrast"]))
        off = 0.5 * (1.0 - k)
        contrast.inputs[1].default_value = (k, k, k)
        contrast.inputs[2].default_value = (off, off, off)
    if "rotation" in settings:
        # The sky's sun azimuth is the working rotation control (the sky's
        # Vector input is not exposed in Blender 5.x).
        sky.sun_rotation = float(settings["rotation"])


def ensure_light_node(light_obj):
    """Ensure a light uses nodes and has a Gaffer-controlled emission node."""
    light = light_obj.data
    if hasattr(light, "use_nodes"):
        light.use_nodes = True
    nt = light.node_tree
    if not nt:
        return None
    out = nt.nodes.get(f"{TAG}_LIGHT_OUTPUT")
    if not out:
        out = nt.nodes.new("ShaderNodeOutputLight")
        out.name = f"{TAG}_LIGHT_OUTPUT"
        out.location = (300, 0)
    emit = nt.nodes.get(f"{TAG}_EMISSION")
    if not emit:
        emit = nt.nodes.new("ShaderNodeEmission")
        emit.name = f"{TAG}_EMISSION"
        emit.location = (0, 0)
    # Relink only when needed. Removing and re-adding the same link on every
    # slider change makes EEVEE resync the light.
    surface = out.inputs["Surface"]
    if not (len(surface.links) == 1 and surface.links[0].from_node == emit):
        for l in list(surface.links):
            nt.links.remove(l)
        nt.links.new(emit.outputs["Emission"], surface)
    if not out.is_active_output:
        out.is_active_output = True
    return emit


def apply_light_settings(light_obj, color, energy):
    """Brightness and color live on the light data, which both EEVEE and Cycles
    read. The emission node keeps strength 1 so brightness is set in one place."""
    emit = ensure_light_node(light_obj)
    if emit:
        emit.inputs["Color"].default_value = (float(color[0]), float(color[1]), float(color[2]), 1.0)
        emit.inputs["Strength"].default_value = 1.0
    light_obj.data.energy = float(energy)
    light_obj.data.color = (float(color[0]), float(color[1]), float(color[2]))

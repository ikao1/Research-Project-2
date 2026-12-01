"""Node management for Gaffer.

Creates and drives a deterministic World node setup. All GUI controls route
through these helpers so users never touch nodes directly.
"""

import bpy

TAG = "GAFFER"
WORLD_GROUP = "Gaffer World Control"
LIGHT_GROUP = "Gaffer Light Control"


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
    # Keep single input for deterministic control, but don't nuke unrelated? 
    # For our managed inputs, enforce single link.
    for link in list(in_socket.links):
        nt.links.remove(link)
    nt.links.new(out_socket, in_socket)


def ensure_world_nodes(scene):
    """Create/update the managed world node graph and return key nodes."""
    world = _ensure_world(scene)
    nt = _nt(world)

    out = _named(nt, "ShaderNodeOutputWorld", f"{TAG}_OUTPUT", "Gaffer Output", (500, 0))
    bg = _named(nt, "ShaderNodeBackground", f"{TAG}_BACKGROUND", "Gaffer Background", (250, 0))
    env = _named(nt, "ShaderNodeTexEnvironment", f"{TAG}_ENV", "Gaffer Environment", (-250, 120))
    sky = _named(nt, "ShaderNodeTexSky", f"{TAG}_SKY", "Gaffer Sky", (-250, -120))
    mix = _named(nt, "ShaderNodeMix", f"{TAG}_ENV_MIX", "Gaffer Env Mix", (0, 0))
    mix.data_type = "RGBA"
    mix.clamp_factor = True
    gamma = _named(nt, "ShaderNodeGamma", f"{TAG}_CONTRAST", "Gaffer Contrast", (120, -160))
    mapping = _named(nt, "ShaderNodeMapping", f"{TAG}_MAPPING", "Gaffer Mapping", (-500, 0))
    tc = _named(nt, "ShaderNodeTexCoord", f"{TAG_TEXCOORD}" if False else f"{TAG}_TEXCOORD", "Gaffer TexCoord", (-700, 0))

    # Wire: texcoord -> mapping -> env/sky
    _link(nt, tc.outputs.get("Generated"), mapping.inputs.get("Vector"))
    _link(nt, mapping.outputs.get("Vector"), env.inputs.get("Vector"))
    _link(nt, mapping.outputs.get("Vector"), sky.inputs.get("Vector"))

    # Mix env/sky into background color through contrast
    # Mix: A=sky color, B=env color, factor picks env
    if "A" in mix.inputs:
        _link(nt, sky.outputs.get("Color"), mix.inputs["A"])
    if "B" in mix.inputs:
        _link(nt, env.outputs.get("Color"), mix.inputs["B"])
    mix_out = mix.outputs.get("Result") or mix.outputs.get("Color")
    _link(nt, mix_out, gamma.inputs.get("Color"))
    _link(nt, gamma.outputs.get("Color"), bg.inputs.get("Color"))
    _link(nt, bg.outputs.get("Background"), out.inputs.get("Surface"))

    out.is_active_output = True
    return {
        "world": world,
        "nt": nt,
        "output": out,
        "background": bg,
        "env": env,
        "sky": sky,
        "mix": mix,
        "gamma": gamma,
        "mapping": mapping,
        "texcoord": tc,
    }


def apply_world_settings(scene, settings):
    """Drive world nodes from a settings dict. Keys are optional."""
    nodes = ensure_world_nodes(scene)
    bg = nodes["background"]
    env = nodes["env"]
    sky = nodes["sky"]
    mix = nodes["mix"]
    gamma = nodes["gamma"]
    mapping = nodes["mapping"]

    if "strength" in settings:
        bg.inputs["Strength"].default_value = float(settings["strength"])
    if "color" in settings:
        c = settings["color"]
        bg.inputs["Color"].default_value = (float(c[0]), float(c[1]), float(c[2]), 1.0)
        # also tint mix result by setting mix A/B baseline when no env
    if "env_path" in settings:
        path = settings["env_path"]
        if path:
            try:
                img = bpy.data.images.load(path, check_existing=True)
                env.image = img
                mix.inputs["Factor"].default_value = 1.0
            except Exception:
                mix.inputs["Factor"].default_value = 0.0
        else:
            env.image = None
            mix.inputs["Factor"].default_value = 0.0
    if "use_sky" in settings:
        # when no env, factor 0 uses sky
        if not settings["use_sky"] and not env.image:
            # keep env mix at 0; sky still drives through A
            pass
    if "env_mix" in settings:
        mix.inputs["Factor"].default_value = float(settings["env_mix"])
    if "contrast" in settings:
        # Gamma node: >1 softens mid contrast, <1 increases; map intuitive control
        c = max(0.1, float(settings["contrast"]))
        gamma.inputs["Gamma"].default_value = 2.0 - c  # 1.0 contrast -> gamma 1
    if "rotation" in settings:
        mapping.inputs["Rotation"].default_value[2] = float(settings["rotation"])
    if "sky_turbidity" in settings and hasattr(sky, "sky_type"):
        try:
            sky.turbidity = float(settings["sky_turbidity"])
        except Exception:
            pass
    if "sky_strength" in settings:
        # sky strength is through its color/params; we control via background strength mainly
        pass

    # Store scenario color on background when env not active
    if "color" in settings and (not env.image) and mix.inputs["Factor"].default_value <= 0.0:
        # push color through sky node not directly possible; set bg color directly
        # disconnect mix? easier: set mix A to color
        if "A" in mix.inputs:
            c = settings["color"]
            mix.inputs["A"].default_value = (float(c[0]), float(c[1]), float(c[2]), 1.0)


def ensure_light_node(light_obj, role="KEY"):
    """Ensure a light uses nodes and has Gaffer-controlled emission."""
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
    # link
    for l in list(out.inputs["Surface"].links):
        nt.links.remove(l)
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    out.is_active_output = True
    return emit


def apply_light_settings(light_obj, color, energy):
    emit = ensure_light_node(light_obj)
    if emit:
        emit.inputs["Color"].default_value = (float(color[0]), float(color[1]), float(color[2]), 1.0)
        emit.inputs["Strength"].default_value = float(energy)
    # also set light data for viewport/Eevee consistency
    light_obj.data.energy = float(energy)
    light_obj.data.color = (float(color[0]), float(color[1]), float(color[2]))

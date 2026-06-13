import bpy

def create_tessellation_perfect_cube(
    name="Perfect_Tessellation_Cube",
    size=2.0,
    radius=0.3,
    segments=8,
    grid_resolution=6,
):
    """
    Creates a rounded cube with uniform quad density on every face for hardware tessellation.

    Pipeline:
      1. Cube primitive
      2. Uniform grid subdivide on all faces (replaces Voxel Remesh — same quad density, no stairstep faceting)
      3. Bevel for rounded edges
      4. Shade Smooth (not Auto Smooth — Auto Smooth splits normals at flat-to-bevel transitions)
    """
    if name in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)

    bpy.ops.mesh.primitive_cube_add(size=size, align="WORLD", location=(0, 0, 0))
    obj = bpy.context.active_object
    obj.name = name

    # Uniform square quads on all six faces (grid_resolution cuts => grid_resolution+1 quads per edge).
    # Voxel Remesh also densifies faces but approximates curves as stairsteps; edge subdivide keeps
    # flat faces flat and preserves smooth bevels after Shade Smooth.
    cuts = max(1, grid_resolution - 1)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.subdivide(number_cuts=cuts)
    bpy.ops.object.mode_set(mode="OBJECT")

    bevel = obj.modifiers.new(name="Edge_Roundness", type="BEVEL")
    bevel.width = radius
    bevel.segments = segments
    bevel.limit_method = "NONE"
    bevel.profile = 0.5

    bpy.context.view_layer.objects.active = obj
    for mod_name in [m.name for m in obj.modifiers]:
        bpy.ops.object.modifier_apply(modifier=mod_name)

    bpy.ops.object.shade_smooth()

    for mod in list(obj.modifiers):
        if mod.type == "NORM_EDIT" or "Smooth" in mod.name:
            obj.modifiers.remove(mod)

    return obj


create_tessellation_perfect_cube(size=2.0, radius=0.3, segments=8, grid_resolution=6)

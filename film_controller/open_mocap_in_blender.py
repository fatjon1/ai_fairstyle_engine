"""Open a Mixamo motion-captured FBX in Blender 5.3 GUI, normalize size to ~1.5m, frame it, and play live."""

import sys
from pathlib import Path
import bpy
from mathutils import Vector

argv = sys.argv
fbx_path = Path(argv[argv.index("--") + 1]) if "--" in argv else None

for obj in list(bpy.data.objects):
    if obj.name == "Cube":
        bpy.data.objects.remove(obj, do_unlink=True)

if fbx_path and fbx_path.exists():
    bpy.ops.import_scene.fbx(filepath=str(fbx_path))

# Normalize scale so the character is ~1.8m tall and centered at origin
armature = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
if meshes:
    min_z = min((o.matrix_world @ Vector(c)).z for o in meshes for c in o.bound_box)
    max_z = max((o.matrix_world @ Vector(c)).z for o in meshes for c in o.bound_box)
    h = max(max_z - min_z, 1e-4)
    factor = 1.8 / h
    target_obj = armature if armature else meshes[0]
    target_obj.scale = (target_obj.scale.x * factor, target_obj.scale.y * factor, target_obj.scale.z * factor)
    bpy.context.view_layer.update()

if armature:
    armature.display_type = "WIRE"
    armature.show_in_front = False

if bpy.data.actions:
    action = bpy.data.actions[0]
    bpy.context.scene.frame_start = int(action.frame_range[0])
    bpy.context.scene.frame_end = int(action.frame_range[1])
    bpy.context.scene.render.fps = 30

for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        for space in area.spaces:
            if space.type == "VIEW_3D":
                space.shading.type = "SOLID"
                space.shading.light = "STUDIO"

def _frame_and_play():
    if meshes:
        bpy.ops.object.select_all(action="DESELECT")
        for m in meshes:
            m.select_set(True)
        bpy.context.view_layer.objects.active = meshes[0]
        for area in bpy.context.screen.areas:
            if area.type == "VIEW_3D":
                region = next((r for r in area.regions if r.type == "WINDOW"), None)
                if region:
                    with bpy.context.temp_override(area=area, region=region):
                        bpy.ops.view3d.view_selected()
                    break
    bpy.ops.screen.animation_play()
    return None

bpy.app.timers.register(_frame_and_play, first_interval=0.8)

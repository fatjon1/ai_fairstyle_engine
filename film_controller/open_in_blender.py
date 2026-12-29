"""Import .glb or rigged .fbx into Blender 5.3 GUI with Material Preview + Pose Mode for Armature."""

import sys
from pathlib import Path
import bpy

argv = sys.argv
model_path = Path(argv[argv.index("--") + 1]) if "--" in argv else None

# Remove default cube
for obj in list(bpy.data.objects):
    if obj.name == "Cube":
        bpy.data.objects.remove(obj, do_unlink=True)

if model_path and model_path.exists():
    ext = model_path.suffix.lower()
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=str(model_path))
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=str(model_path))

# Make Armature visible in front and select it in Pose Mode
armature = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
if armature:
    armature.show_in_front = True
    bpy.context.view_layer.objects.active = armature
    armature.select_set(True)
    try:
        bpy.ops.object.mode_set(mode="POSE")
    except Exception:
        pass

# Switch 3D Viewport to Material Preview
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        for space in area.spaces:
            if space.type == "VIEW_3D":
                space.shading.type = "MATERIAL"

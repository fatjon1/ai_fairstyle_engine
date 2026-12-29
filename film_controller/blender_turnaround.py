"""
Blender 5.3 Headless Turnaround Renderer for AI Film Production Controller.

Usage:
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python blender_turnaround.py -- \
      --model D:\ai-fairytale-engine\film_controller\assets\characters\brave_baby.glb \
      --name "Brave Baby" \
      --char-id char_brave_baby

Generates:
  - front.png (head/upper body)
  - profile.png (side 90 deg)
  - three_quarter.png (45 deg)
  - full_body.png (full body front)
"""

import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True, help="Path to .glb, .gltf, .fbx, or .blend model")
    parser.add_argument("--out-dir", required=True, help="Output directory for PNG references")
    parser.add_argument("--res", type=int, default=1024, help="Square render resolution")
    return parser.parse_args(argv)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_model(model_path: Path):
    ext = model_path.suffix.lower()
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=str(model_path))
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=str(model_path))
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=str(model_path))
    elif ext == ".blend":
        bpy.ops.wm.open_mainfile(filepath=str(model_path))
    else:
        raise ValueError(f"Unsupported 3D format: {ext}")


def get_mesh_bounds():
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not meshes:
        raise RuntimeError("No mesh objects found in imported 3D model.")
    min_v = Vector((1e9, 1e9, 1e9))
    max_v = Vector((-1e9, -1e9, -1e9))
    for obj in meshes:
        for corner in obj.bound_box:
            wc = obj.matrix_world @ Vector(corner)
            min_v.x = min(min_v.x, wc.x)
            min_v.y = min(min_v.y, wc.y)
            min_v.z = min(min_v.z, wc.z)
            max_v.x = max(max_v.x, wc.x)
            max_v.y = max(max_v.y, wc.y)
            max_v.z = max(max_v.z, wc.z)
    center = (min_v + max_v) * 0.5
    size = max_v - min_v
    return center, size, min_v, max_v


def setup_studio(res: int):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in scene.render.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
    scene.render.resolution_x = res
    scene.render.resolution_y = res
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.78, 0.80, 0.84, 1.0)
        bg.inputs[1].default_value = 0.9

    def add_light(name, loc, energy, size=3.0):
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.size = size
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        bpy.context.collection.objects.link(lobj)
        lobj.location = loc
        return lobj

    add_light("KeyLight", (2.5, 3.0, 3.0), 450)
    add_light("FillLight", (-2.5, 2.5, 2.0), 220)
    add_light("RimLight", (0.0, -3.0, 2.8), 250)

    cam_data = bpy.data.cameras.new("StudioCam")
    cam_data.lens = 50
    cam_obj = bpy.data.objects.new("StudioCam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    return cam_obj


def point_camera_at(cam_obj, target: Vector):
    direction = target - cam_obj.location
    rot_quat = direction.to_track_quat("-Z", "Y")
    cam_obj.rotation_euler = rot_quat.to_euler()


def main():
    args = parse_args()
    model_path = Path(args.model).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    clear_scene()
    import_model(model_path)
    center, size, min_v, max_v = get_mesh_bounds()
    cam = setup_studio(args.res)

    height = max(size.z, 0.5)
    dist_full = height * 2.1
    dist_face = height * 1.15
    head_target = Vector((center.x, center.y, min_v.z + height * 0.72))

    shots = [
        ("full_body.png", Vector((center.x, center.y + dist_full, center.z)), center),
        ("front.png", Vector((center.x, center.y + dist_face, head_target.z)), head_target),
        ("profile.png", Vector((center.x + dist_face, center.y, head_target.z)), head_target),
        (
            "three_quarter.png",
            Vector((center.x + dist_full * 0.65, center.y + dist_full * 0.75, center.z + height * 0.05)),
            center,
        ),
    ]

    for fname, loc, target in shots:
        cam.location = loc
        point_camera_at(cam, target)
        bpy.context.scene.render.filepath = str(out_dir / fname)
        bpy.ops.render.render(write_still=True)
        print(f"Rendered: {out_dir / fname}")


if __name__ == "__main__":
    main()

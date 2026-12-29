"""Test Mixamo rig on brave_baby_rigged.fbx in Blender 5.3: animate waving arm + head tilt and render MP4."""

import math
import subprocess
from pathlib import Path

import bpy
from mathutils import Vector

BASE_DIR = Path(__file__).resolve().parent
FBX_PATH = BASE_DIR / "assets" / "characters" / "brave_baby_rigged.fbx"
FRAMES_DIR = BASE_DIR / "assets" / "renders" / "rig_test_frames"
OUT_MP4 = BASE_DIR / "assets" / "renders" / "brave_baby_rig_test.mp4"


def find_bone(pose_bones, suffix: str):
    suffix_low = suffix.lower()
    for pb in pose_bones:
        if pb.name.lower().endswith(suffix_low):
            return pb
    return None


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(FBX_PATH))

    armature = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    if not armature or not meshes:
        raise RuntimeError("Missing armature or mesh in rigged FBX!")

    print("Bones found:", [b.name for b in armature.pose.bones])

    # Compute bounding box for studio camera
    min_v = Vector((1e9, 1e9, 1e9))
    max_v = Vector((-1e9, -1e9, -1e9))
    for obj in meshes:
        for corner in obj.bound_box:
            wc = obj.matrix_world @ Vector(corner)
            min_v.x, min_v.y, min_v.z = min(min_v.x, wc.x), min(min_v.y, wc.y), min(min_v.z, wc.z)
            max_v.x, max_v.y, max_v.z = max(max_v.x, wc.x), max(max_v.y, wc.y), max(max_v.z, wc.z)
    center = (min_v + max_v) * 0.5
    height = max((max_v - min_v).z, 0.5)

    # Studio lights & camera
    scene = bpy.context.scene
    scene.render.engine = (
        "BLENDER_EEVEE_NEXT"
        if "BLENDER_EEVEE_NEXT" in [e.identifier for e in scene.render.bl_rna.properties["engine"].enum_items]
        else "BLENDER_EEVEE"
    )
    scene.render.resolution_x = 540
    scene.render.resolution_y = 960
    scene.render.fps = 24
    scene.frame_start = 1
    scene.frame_end = 48
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.72, 0.82, 0.94, 1.0)
        bg.inputs[1].default_value = 0.9

    for name, loc, energy in [
        ("Key", (2.0, -3.0, 3.0), 450),
        ("Fill", (-2.0, -2.5, 2.0), 220),
        ("Rim", (0.0, 3.0, 2.5), 250),
    ]:
        ld = bpy.data.lights.new(name, type="AREA")
        ld.energy = energy
        ld.size = 2.5
        lo = bpy.data.objects.new(name, ld)
        bpy.context.collection.objects.link(lo)
        lo.location = loc

    cam_d = bpy.data.cameras.new("Cam")
    cam_d.lens = 50
    cam = bpy.data.objects.new("Cam", cam_d)
    bpy.context.collection.objects.link(cam)
    cam.location = Vector((center.x, center.y - height * 2.4, center.z + height * 0.05))
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    # Animate pose bones: friendly wave + playful head tilt
    pb = armature.pose.bones
    r_arm = find_bone(pb, "RightArm")
    r_fore = find_bone(pb, "RightForeArm")
    l_arm = find_bone(pb, "LeftArm")
    head = find_bone(pb, "Head")

    for bone in [b for b in (r_arm, r_fore, l_arm, head) if b]:
        bone.rotation_mode = "XYZ"

    # Lower left arm relaxed
    if l_arm:
        l_arm.rotation_euler = (0.0, 0.0, math.radians(-40))
        l_arm.keyframe_insert("rotation_euler", frame=1)
        l_arm.keyframe_insert("rotation_euler", frame=48)

    # Wave right arm + forearm
    wave_keys = [(1, 0, 0), (12, 55, 40), (20, 65, 10), (28, 55, 45), (36, 65, 10), (48, 0, 0)]
    for fr, arm_deg, fore_deg in wave_keys:
        if r_arm:
            r_arm.rotation_euler = (0.0, 0.0, math.radians(arm_deg))
            r_arm.keyframe_insert("rotation_euler", frame=fr)
        if r_fore:
            r_fore.rotation_euler = (0.0, 0.0, math.radians(fore_deg))
            r_fore.keyframe_insert("rotation_euler", frame=fr)

    # Playful head tilt
    for fr, tilt in [(1, 0), (16, 12), (32, -12), (48, 0)]:
        if head:
            head.rotation_euler = (0.0, 0.0, math.radians(tilt))
            head.keyframe_insert("rotation_euler", frame=fr)

    FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(FRAMES_DIR / "frame_")
    bpy.ops.render.render(animation=True)

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-framerate",
            "24",
            "-i",
            str(FRAMES_DIR / "frame_%04d.png"),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "18",
            str(OUT_MP4),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"RIG TEST VIDEO READY: {OUT_MP4}")


if __name__ == "__main__":
    main()

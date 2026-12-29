"""Convert A-pose image -> Textured 3D .glb via Hunyuan3D-2 -> Render 4 Blender 5.3 turnarounds -> Register in Controller."""

import shutil
import subprocess
import sys
from pathlib import Path

from gradio_client import Client, handle_file

BASE_DIR = Path(__file__).resolve().parent
CHARS_DIR = BASE_DIR / "assets" / "characters"
BLENDER_EXE = Path(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")

IMAGE_PATH = CHARS_DIR / "brave_baby_apose.jpg"
OUT_GLB = CHARS_DIR / "brave_baby.glb"
TURNAROUND_DIR = CHARS_DIR / "brave_baby_refs"


def main():
    if not IMAGE_PATH.exists():
        sys.exit(f"Missing image: {IMAGE_PATH}")

    print("[1/3] Duke gjeneruar modelin 3D me tekstura (TencentARC/InstantMesh)...")
    client = Client("TencentARC/InstantMesh")
    proc_img = client.predict(
        input_image=handle_file(str(IMAGE_PATH)),
        do_remove_background=True,
        api_name="/preprocess",
    )
    proc_path = proc_img["path"] if isinstance(proc_img, dict) else proc_img
    print("  -> Duke gjeneruar 6 pamje (multi-view)...")
    mv_img = client.predict(
        input_image=handle_file(proc_path),
        sample_steps=75,
        sample_seed=42,
        api_name="/generate_mvs",
    )
    print("  -> Duke ndertuar skedarin 3D .glb...")
    obj_path, glb_path = client.predict(api_name="/make3d")
    src_glb = Path(glb_path)
    shutil.copy2(src_glb, OUT_GLB)
    print(f"[1/3] Modeli 3D u ruajt ne: {OUT_GLB} ({OUT_GLB.stat().st_size / 1024 / 1024:.2f} MB)")

    print("[2/3] Duke renderuar 4 pamjet e references me Blender 5.3...")
    TURNAROUND_DIR.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            str(BLENDER_EXE),
            "--background",
            "--python",
            str(BASE_DIR / "blender_turnaround.py"),
            "--",
            "--model",
            str(OUT_GLB),
            "--out-dir",
            str(TURNAROUND_DIR),
            "--res",
            "1024",
        ],
        check=True,
    )

    print("[3/3] Duke regjistruar dhe aprovuar personazhin ne Character Library...")
    sys.path.insert(0, str(BASE_DIR))
    from database import init_db
    from schemas import CharacterCreate
    from services.character_service import approve_character, create_character, get_character

    init_db()
    char_id = "char_brave_baby"
    if not get_character(char_id):
        create_character(
            CharacterCreate(
                id=char_id,
                name="Brave Baby",
                physical_description=(
                    "Adorable brave 1-to-2-year-old toddler boy in 3D Pixar style, big brown eyes, "
                    "messy dark brown hair, tilted tiny golden crown, sky-blue overalls with golden star patch, red sneakers."
                ),
                face_refs=[str(TURNAROUND_DIR / "front.png"), str(IMAGE_PATH)],
                front_ref=str(TURNAROUND_DIR / "front.png"),
                profile_ref=str(TURNAROUND_DIR / "profile.png"),
                full_body_ref=str(TURNAROUND_DIR / "full_body.png"),
                clothing_configs={"default": "sky-blue overalls with golden star patch, white tee, red sneakers, tiny golden crown"},
                voice_profile={"style": "playful baby giggles and sound effects (no dialogue)"},
                approved_assets=[
                    str(OUT_GLB),
                    str(IMAGE_PATH),
                    str(TURNAROUND_DIR / "front.png"),
                    str(TURNAROUND_DIR / "profile.png"),
                    str(TURNAROUND_DIR / "three_quarter.png"),
                    str(TURNAROUND_DIR / "full_body.png"),
                ],
            )
        )
    approve_character(char_id)
    print(f"\nGATI! Modeli 3D + 4 referencat Blender u regjistruan si '{char_id}' (Approved/Locked).")


if __name__ == "__main__":
    main()

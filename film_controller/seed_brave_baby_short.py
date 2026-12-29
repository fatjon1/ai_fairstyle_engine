"""Populate the live AI Film Production Controller with Short #1: Brave Baby vs The Giant Lion (6 shots, 30s, 9:16)."""

import httpx

BASE = "http://127.0.0.1:8010"

def main():
    with httpx.Client(base_url=BASE, timeout=60.0) as c:
        film = c.post(
            "/api/films",
            json={
                "title": "Brave Baby vs The Giant Lion (Short #1)",
                "aspect_ratio": "9:16",
                "budget_usd": 5.0,
                "project_bible": {
                    "style": "High-budget 3D Pixar Disney animated short",
                    "main_character_id": "char_brave_baby",
                    "palette": "Lush sunlit jungle greens, warm golden rays, sky-blue overalls, golden lion mane",
                    "format": "YouTube Shorts 9:16 vertical, no dialogue, visual comedy + SFX",
                },
                "screenplay": (
                    "HOOK (0-5s): Brave Baby sits fearlessly in a sunny jungle as a giant lion roars.\n"
                    "BEAT 2 (5-10s): Baby giggles and offers his pacifier.\n"
                    "BEAT 3 (10-15s): Lion sniffs the pacifier with goofy wide eyes.\n"
                    "BEAT 4 (15-20s): Baby pops the pacifier into the lion's mouth and boops its nose.\n"
                    "BEAT 5 (20-25s): Lion melts into a purring giant kitten.\n"
                    "FINALE (25-30s): Baby rides the lion's back like a tiny king while jungle animals cheer."
                ),
            },
        ).raise_for_status().json()
        print(f"Film created: {film['id']} — {film['title']}")

        scene = c.post(
            f"/api/films/{film['id']}/scenes",
            json={
                "scene_number": 1,
                "title": "The Jungle Encounter",
                "description": "Brave Baby tames a giant roaring lion with a pacifier.",
                "budget_usd": 4.5,
            },
        ).raise_for_status().json()
        print(f"Scene created: {scene['id']} (manifest: {scene['manifest_path']})")

        shots_spec = [
            (1, "kling_4_omni", "720p", True, "Wide 9:16 Pixar 3D shot in a sunlit jungle: a giant fluffy lion leans forward with a playful roar while Brave Baby sits fearlessly giggling and clapping, smooth camera push-in."),
            (2, "fal_minimax_h3_max", "768P", False, "Medium 9:16 Pixar 3D shot: Brave Baby beams with a cheeky smile and holds out a bright blue pacifier toward the giant lion, warm golden sunlight."),
            (3, "fal_minimax_h3_max", "768P", False, "Close-up 9:16 Pixar 3D shot: the giant lion freezes in comic surprise, leans in to sniff the pacifier with huge curious eyes, ears perking up."),
            (4, "kling_4_omni", "720p", True, "Medium 9:16 Pixar 3D hero shot: Brave Baby gently pops the pacifier into the lion's mouth and boops the lion's big nose, joyful expressive animation."),
            (5, "fal_minimax_h3_max", "768P", False, "Wide 9:16 Pixar 3D shot: the giant lion happily flops onto its side purring like a giant kitten while sucking the pacifier, flowers swaying."),
            (6, "kling_4_omni", "1080p", True, "Epic 9:16 Pixar 3D finale hero shot: Brave Baby sits proudly atop the smiling lion's fluffy back wearing his golden crown like a tiny jungle king as butterflies flutter around."),
        ]

        total_est = 0.0
        for num, prov, res, hero, prompt in shots_spec:
            sh = c.post(
                f"/api/scenes/{scene['id']}/shots",
                json={
                    "shot_number": num,
                    "prompt": prompt,
                    "character_ids": ["char_brave_baby"],
                    "provider": prov,
                    "resolution": res,
                    "duration_sec": 5,
                    "aspect_ratio": "9:16",
                    "is_hero_shot": hero,
                },
            ).raise_for_status().json()
            total_est += sh["estimated_cost_usd"]
            if sh["requires_approval"] and not sh["approved_by_user"]:
                c.post(f"/api/shots/{sh['id']}/approve").raise_for_status()
            gen = c.post(f"/api/shots/{sh['id']}/generate").raise_for_status().json()
            print(f"  Shot #{num} ({prov} {res}): est=${sh['estimated_cost_usd']:.2f} | status={gen['status']}")

        asm = c.post(
            f"/api/films/{film['id']}/assemble",
            json={
                "target_aspect_ratio": "9:16",
                "output_filename": "brave_baby_short_01_mock.mp4",
            },
        ).raise_for_status().json()

        print(f"\nTOTAL ESTIMATED REAL API COST (30s Short): ${total_est:.2f} (Mock actual spend: $0.00)")
        print(f"MOCK ASSEMBLED VIDEO: {asm['final_render_path']}")

if __name__ == "__main__":
    main()

"""Build the complete 6-minute (45 shots x 8s = 360s) Master Script for 'Princesha e Akullit dhe Dritës'."""

import json
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent / "princesha_akullit_6min"
OUT_DIR.mkdir(parents=True, exist_ok=True)
(OUT_DIR / "template_clips").mkdir(exist_ok=True)

STYLE_LOCK = (
    "Photorealistic live-action fantasy feature film (Chronicles of Narnia / Hollywood cinema look), "
    "shot on 35mm cinema lens, natural shallow depth of field, real glistening snow and translucent ice crystals, "
    "warm golden lantern light contrasting deep aurora-blue twilight, realistic textures, 16:9 widescreen, no text, no watermark."
)
HERO_LOCK = (
    "the real-life adorable young child from the reference image wearing a rich real velvet royal ice-blue "
    "winter cloak with delicate silver snowflake embroidery and soft white fur trim, natural skin and hair"
)

# 45 shots x 8s = 360s (6:00 exact). 30 TEMPLATE + 15 PERSONALIZED interleaved evenly!
SHOTS = [
    # === ACT 1: MBRETËRIA E NGRIRË & THIRRJA MAGJIKE (00:00 - 01:12, Shots 1-9) ===
    (1, "Act 1: Thirrja Magjike", "TEMPLATE",
     "Një herë e një kohë, përtej maleve të bardha, fshihej Mbretëria e Akullit dhe Dritës.",
     "Sweeping aerial 16:9 establishing shot flying over snow-covered pine mountains toward a breathtaking glowing crystal ice castle under twinkling northern stars."),
    (2, "Act 1: Thirrja Magjike", "TEMPLATE",
     "Një ditë dimri, një re e ftohtë gri uli ngjyrat e ylberit dhe gjithë qyteti i akullit ra në gjumë të thellë.",
     "Cinematic wide shot of a fairytale snowy village with frosty rooftops turning pale blue and quiet as a gentle swirling silver mist drifts across the square."),
    (3, "Act 1: Thirrja Magjike", "PERSONALIZED",
     "Por larg në një shtëpizë të ngrohtë, një yll i vogël i artë trokiti në dritaren e {EMRI}.",
     f"Warm cozy bedroom window at twilight: {HERO_LOCK} looks up in wide-eyed wonder as a tiny glowing golden star sprite hovers outside the frosty windowpane."),
    (4, "Act 1: Thirrja Magjike", "TEMPLATE",
     "Ylli i artë la një gjurmë vezulluese mbi borën e freskët, duke treguar rrugën drejt pyllit të argjendtë.",
     "Close-up low-angle shot of the glowing golden star sprite zipping playfully above fresh sparkling snow, leaving a shimmering trail of golden fairy dust."),
    (5, "Act 1: Thirrja Magjike", "PERSONALIZED",
     "Me zemër plot guxim, {EMRI} veshi pelerinën magjike dhe doli jashtë duke ndjekur dritën e yllit.",
     f"Medium tracking shot in a moonlit snowy garden: {HERO_LOCK} steps bravely into the soft snow, smiling with determination while following the floating golden star."),
    (6, "Act 1: Thirrja Magjike", "TEMPLATE",
     "Pemët e gjata të pishës shkëlqenin si kristale, ndërsa flokët e borës kërcenin butë në ajër.",
     "Enchanting slow glide through a magical snow-covered pine forest where icicles shimmer like diamonds and glowing firefly-snowflakes drift past the camera."),
    (7, "Act 1: Thirrja Magjike", "TEMPLATE",
     "Papritur, në mes të pyllit u shfaq një derë gjigande prej akulli të kaltër, e gdhendur me yje.",
     "Dramatic low-angle reveal of a monumental ornate glowing blue ice archway and frosted crystal door standing mysteriously in the snowy forest clearing."),
    (8, "Act 1: Thirrja Magjike", "PERSONALIZED",
     "{EMRI} zgjati dorën e vogël dhe preku derën e kristaltë — e cila u hap me një dritë të ngrohtë ylberi!",
     f"Hero medium shot: {HERO_LOCK} reaches out gently to touch the glowing carved ice door; warm golden-rainbow sparkles burst from her fingertips as the crystal doors swing open."),
    (9, "Act 1: Thirrja Magjike", "TEMPLATE",
     "Përtej derës hapej një botë mahnitëse plot ura akulli, drita vezulluese dhe male kristali.",
     "Breathtaking camera push-through the open ice doors revealing a vast sparkling frozen valley with bridges of crystal and the grand ice palace glowing in the distance."),

    # === ACT 2: TAKIMI ME SHOKËT MAGJIKË (01:12 - 02:24, Shots 10-18) ===
    (10, "Act 2: Shokët e Rrugës", "TEMPLATE",
     "Nga pas një peme të bardhë, doli një dre i vogël borë-bardhë me brirë që shkëlqenin si argjend.",
     "Adorable photorealistic real white baby reindeer calf with tiny glowing silver-frosted antlers stepping shyly out from behind snow-dusted real pine branches, expressive dark eyes."),
    (11, "Act 2: Shokët e Rrugës", "PERSONALIZED",
     "{EMRI} buzëqeshi ëmbël, u ul në gjunjë dhe e përkëdheli drerin e vogël, që u bë menjëherë shoku i saj më i mirë.",
     f"Heartwarming medium shot: {HERO_LOCK} kneels in the fluffy snow smiling warmly and gently pets the adorable white baby reindeer's nose; the reindeer nuzzles happily."),
    (12, "Act 2: Shokët e Rrugës", "TEMPLATE",
     "Një zog i vogël blu prej drite u ul mbi degën e akullt dhe këndoi një melodi që zgjoi jehonën e luginës.",
     "Close-up of a cute glowing sapphire-blue magical robin fluttering onto a frosted crystal branch and chirping sparkling musical notes into the winter air."),
    (13, "Act 2: Shokët e Rrugës", "TEMPLATE",
     "Së bashku ata u nisën drejt Urës së Ylberit të Ngrirë, e cila lidhte pyllin me Pallatin e Akullit.",
     "Wide scenic shot of a graceful arched bridge made of translucent ice crossing over a softly steaming turquoise winter river, magical mist rising."),
    (14, "Act 2: Shokët e Rrugës", "PERSONALIZED",
     "Duke qeshur me gëzim, {EMRI} eci mbi urën e kristaltë krah drerit të bardhë, ndërsa hapat e saj ndiznin drita.",
     f"Cinematic side-tracking shot: {HERO_LOCK} walks joyfully across the translucent ice bridge beside the white baby reindeer, glowing golden ripples lighting up beneath each footstep."),
    (15, "Act 2: Shokët e Rrugës", "TEMPLATE",
     "Poshtë urës, peshq të vegjël argjendi kërcenin mbi valët e kristalta duke i përshëndetur udhëtarët.",
     "Playful downward shot of shimmering silver fish leaping joyfully out of the clear turquoise river, splashing glowing water droplets into the air."),
    (16, "Act 2: Shokët e Rrugës", "TEMPLATE",
     "Në majë të kodrës së bardhë, një dhelpër e vogël artike luante me një top bore që rrotullohej vetë.",
     "Cute fluffy white arctic fox cub playfully pouncing on a glowing snowball in the sunlit snow, ears twitching with excitement."),
    (17, "Act 2: Shokët e Rrugës", "PERSONALIZED",
     "Dhelpra e vogël vrapoi pranë {EMRI} dhe i dhuroi një fener të vogël me dritë të artë për rrugën.",
     f"Sweet close-up: {HERO_LOCK} giggles happily as the cute fluffy white arctic fox nudges a glowing miniature golden lantern into her hands."),
    (18, "Act 2: Shokët e Rrugës", "TEMPLATE",
     "Tani ekipi magjik ishte gati — drita e fenerit ndriçoi rrugën drejt portës madhështore të pallatit.",
     "Epic wide shot of the grand crystalline staircase winding up to the towering glowing ice palace under a swirling pastel aurora sky."),

    # === ACT 3: PALLATI I KRISTALTË & SFIDA (02:24 - 03:36, Shots 19-27) ===
    (19, "Act 3: Pallati i Kristaltë", "TEMPLATE",
     "Brenda pallatit të kristaltë, sallat gjigande shkëlqenin si pasqyra, por ishin të qeta dhe pa ngjyra.",
     "Majestic slow glide through a colossal cathedral-like ice palace hall with soaring crystal pillars, frozen chandeliers, and soft blue reflections."),
    (20, "Act 3: Pallati i Kristaltë", "PERSONALIZED",
     "{EMRI} shikoi lart plot habi, teksa feneri i saj i artë mbushi muret e akullit me shkëlqim të ngrohtë.",
     f"Dramatic low-angle medium shot inside the vast crystal hall: {HERO_LOCK} holds up the glowing golden lantern, turning around in awe as warm golden reflections dance across the ice walls."),
    (21, "Act 3: Pallati i Kristaltë", "TEMPLATE",
     "Në qendër të sallës qëndronte Ylli i Ylberit, i mbyllur brenda një flluske të madhe akulli të heshtur.",
     "Cinematic push-in on a magnificent glowing seven-colored star suspended above a crystal pedestal, encased inside a smooth frosted sphere of ice."),
    (22, "Act 3: Pallati i Kristaltë", "TEMPLATE",
     "Një erë e ftohtë rrotulloi flokë bore nëpër sallë, duke u përpjekur ta mbante yllin në gjumë.",
     "Swirling gust of sparkling blue snow and silver frost spiraling gracefully around the crystal pedestal inside the grand hall."),
    (23, "Act 3: Pallati i Kristaltë", "PERSONALIZED",
     "Por {EMRI} nuk u frikësua fare — ajo buzëqeshi me guxim dhe eci drejt qendrës së sallës.",
     f"Heroic tracking shot: {HERO_LOCK} steps boldly forward through the gently swirling snowflakes toward the crystal pedestal, her blue cape fluttering cinematically, confident warm smile."),
    (24, "Act 3: Pallati i Kristaltë", "TEMPLATE",
     "Dreri i bardhë dhe dhelpra e vogël qëndruan pranë saj, duke i dhënë kurajë me sytë e tyre plot dashuri.",
     "Warm medium shot of the white baby reindeer, fluffy arctic fox, and glowing blue robin standing loyally together watching with proud encouraging expressions."),
    (25, "Act 3: Pallati i Kristaltë", "TEMPLATE",
     "Flluska e akullit filloi të dridhej lehtë, sikur po priste prekjen e një zemre të pastër e plot mirësi.",
     "Extreme close-up of the frosted ice sphere around the rainbow star beginning to shimmer with warm golden cracks of light."),
    (26, "Act 3: Pallati i Kristaltë", "PERSONALIZED",
     "{EMRI} afroi të dyja duart te flluska e akullit dhe pëshpëriti një dëshirë të bukur për gjithë botën.",
     f"Emotional cinematic close-up: {HERO_LOCK} places both tiny hands gently on the glowing crystal sphere, closing her eyes with a serene loving smile as warm rainbow light illuminates her face."),
    (27, "Act 3: Pallati i Kristaltë", "TEMPLATE",
     "Në atë çast, flluska e akullit u shndërrua në mijëra flutura drite që u ngritën drejt qiellit!",
     "Spectacular magical burst: the ice sphere dissolves into thousands of glowing rainbow crystal butterflies swirling upward through the towering glass dome."),

    # === ACT 4: RIKTHIMI I NGJYRAVE & MAGJIA E YLBERIT (03:36 - 04:48, Shots 28-36) ===
    (28, "Act 4: Magjia e Ylberit", "TEMPLATE",
     "Një valë magjike me ngjyrat e ylberit shpërtheu nga kupola e pallatit dhe mbuloi gjithë horizontin!",
     "Epic aerial shot of a breathtaking wave of glowing rainbow aurora light bursting out from the crystal palace dome and sweeping across the snowy mountains."),
    (29, "Act 4: Magjia e Ylberit", "PERSONALIZED",
     "{EMRI} qeshi me gjithë shpirt dhe zgjati krahët ndërsa fluturat magjike kërcenin rreth saj!",
     f"Joyful 360-degree arc shot on the palace balcony: {HERO_LOCK} spins happily with arms outstretched, laughing brightly as glowing rainbow butterflies dance all around her."),
    (30, "Act 4: Magjia e Ylberit", "TEMPLATE",
     "Çatitë e ngrira të qytetit u pikturuan menjëherë me ngjyra të ngrohta — rozë, ari, kaltër dhe vjollcë!",
     "Magical wide shot over the fairytale winter village as waves of rainbow sparkles sweep over the snowy rooftops, painting the lanterns and roofs in vibrant warm colors."),
    (31, "Act 4: Magjia e Ylberit", "TEMPLATE",
     "Fenerët në çdo rrugicë u ndezën vetë, dhe lule të arta dimri çelën kudo mbi borën e butë.",
     "Enchanting street-level glide through the waking fairytale village as golden streetlamps flare to life and glowing crystal flowers bloom magically out of the snow."),
    (32, "Act 4: Magjia e Ylberit", "PERSONALIZED",
     "Nga ballkoni i pallatit, {EMRI} hodhi një dorë pluhuri ylberi që ndriçoi edhe yjet më të largët.",
     f"Cinematic hero shot on the crystal balcony overlooking the glowing village: {HERO_LOCK} playfully blows shimmering golden-rainbow stardust from her palms out into the starry sky."),
    (33, "Act 4: Magjia e Ylberit", "TEMPLATE",
     "Të gjitha kafshët e pyllit — lepuj, ketra, bufë dhe drerë — dolën duke kërcyer nga gëzimi.",
     "Joyful wide snowy meadow scene of real photorealistic woodland animals—fluffy white rabbits, red squirrels, snowy baby owls, and white deer—hopping playfully in the shimmering aurora-lit snow."),
    (34, "Act 4: Magjia e Ylberit", "TEMPLATE",
     "Mbi pallat, fishekzjarre magjike prej dritash ylberi vizatuan zemra dhe yje gjigande në qiell.",
     "Spectacular night-sky shot of dazzling magical rainbow fireworks bursting in shapes of glowing stars and hearts behind the crystal ice castle."),
    (35, "Act 4: Magjia e Ylberit", "PERSONALIZED",
     "Një kurorë e vogël prej kristali dhe drite u ul butësisht mbi kokën e {EMRI} — heroina e mbretërisë!",
     f"Magical close-up: a delicate shimmering crystal tiara floats down gently onto {HERO_LOCK}'s head, making her eyes sparkle with pure joy and pride."),
    (36, "Act 4: Magjia e Ylberit", "TEMPLATE",
     "Muzika e gëzimit jehonte kudo në luginë, teksa gjithë mbretëria festonte rikthimin e dritës.",
     "Sweeping crane shot over the illuminated crystal palace courtyard filled with floating golden lanterns rising peacefully into the aurora sky."),

    # === ACT 5: FESTA & KTHIMI NË SHTËPI (04:48 - 06:00, Shots 37-45) ===
    (37, "Act 5: Festa & Mbyllja", "TEMPLATE",
     "Në oborrin e madh të pallatit u shtrua një festë përrallore me drita, këngë dhe ëmbëlsira magjike.",
     "Warm festive shot of the crystal courtyard decorated with glowing fairy lights, ice sculptures, and floating golden sparkles."),
    (38, "Act 5: Festa & Mbyllja", "PERSONALIZED",
     "{EMRI} vallëzoi e lumtur në mes të oborrit me drerin e bardhë dhe dhelprën e vogël pranë saj.",
     f"Delightful medium shot: {HERO_LOCK} wearing her sparkling crystal crown dances joyfully in the glowing snow alongside the white baby reindeer and fluffy arctic fox."),
    (39, "Act 5: Festa & Mbyllja", "TEMPLATE",
     "Zogu blu i dritës fluturoi rreth tyre duke lënë pas një kurorë të bukur yjesh vezullues.",
     "Graceful shot of the glowing blue robin swooping in joyful circles, trailing ribbons of shimmering golden stardust across the festive courtyard."),
    (40, "Act 5: Festa & Mbyllja", "TEMPLATE",
     "Kur nata u bë e qetë dhe e ëmbël, Ylli i Artë u kthye për ta shoqëruar heroinën drejt shtëpisë.",
     "Serene shot of the friendly little golden star sprite bobbing softly near the glowing crystal doors, twinkling warmly."),
    (41, "Act 5: Festa & Mbyllja", "PERSONALIZED",
     "{EMRI} i përqafoi fort shokët e saj magjikë dhe u premtoi se do t'i vizitonte sërish në ëndrrat e saj.",
     f"Touching emotional medium shot: {HERO_LOCK} gives a warm loving hug to the white baby reindeer and arctic fox, waving sweetly goodbye."),
    (42, "Act 5: Festa & Mbyllja", "TEMPLATE",
     "Dera e akullit u mbyll ngadalë pas një shtegu yjesh, ndërsa pylli i bardhë buzëqeshte nën hënë.",
     "Peaceful wide shot of the ornate blue crystal doors softly closing as warm aurora light glows peacefully over the snowy pines."),
    (43, "Act 5: Festa & Mbyllja", "TEMPLATE",
     "Në dhomën e ngrohtë, drita e hënës hynte butë nga dritarja, ndërsa jashtë binte borë e qetë.",
     "Cozy peaceful bedroom interior bathed in soft moonlight, tiny magical sparkles gently fading near the frosty windowpane."),
    (44, "Act 5: Festa & Mbyllja", "PERSONALIZED",
     "Dhe kështu, {EMRI} mbeti përgjithmonë Princesha më e dashur dhe më guximtare e Akullit dhe Dritës!",
     f"Warm Hollywood fantasy finale close-up portrait: {HERO_LOCK} wearing a delicate real crystal tiara smiles warmly directly at the camera, waving goodbye as slow-motion real golden-lit snowflakes drift past."),
    (45, "Act 5: Festa & Mbyllja", "TEMPLATE",
     "Sepse magjia më e madhe në botë është gjithmonë mirësia dhe zemra jote e bukur!",
     "Final cinematic pull-back rising from the glowing crystal ice castle into the vast starry northern-lights sky as golden sparkles gently fade out."),
]


def main():
    assert len(SHOTS) == 45
    t_count = sum(1 for s in SHOTS if s[2] == "TEMPLATE")
    p_count = sum(1 for s in SHOTS if s[2] == "PERSONALIZED")
    assert t_count == 30 and p_count == 15

    records = []
    md = [
        "# Master Script (6 Minuta): Princesha e Akullit dhe Dritës",
        "",
        f"* **Kohëzgjatja totale:** 45 skena × 8s = **6:00 minuta** (`16:9`, `Veo 3.1 - Lite`)",
        f"* **Skena `TEMPLATE` (bëhen 1 herë):** **{t_count}** skena (300 kredite njëherësh)",
        f"* **Skena `PERSONALIZED` (për çdo klient):** **{p_count}** skena (150 kredite / porosi)",
        f"* **Stili Fiks:** `{STYLE_LOCK}`",
        "",
        "---",
        "",
    ]

    for num, act, slot, narr, prompt in SHOTS:
        start_s = (num - 1) * 8
        end_s = num * 8
        tr = f"{start_s//60:02d}:{start_s%60:02d}–{end_s//60:02d}:{end_s%60:02d}"
        full_prompt = f"{prompt} {STYLE_LOCK}"
        rec = {
            "shot_number": num,
            "time_range": tr,
            "act": act,
            "slot_type": slot,
            "duration_sec": 8,
            "narration_sq": narr,
            "flow_prompt": full_prompt,
            "clip_filename": f"tpl_{num:02d}.mp4" if slot == "TEMPLATE" else f"child_{num:02d}.mp4",
        }
        records.append(rec)

        badge = "🧊 TEMPLATE (1 herë)" if slot == "TEMPLATE" else "👑 PERSONALIZED (Fëmija)"
        md.extend([
            f"### Shot {num:02d} ({tr}) — {badge} | *{act}*",
            f"* **Skedari:** `{rec['clip_filename']}`",
            f"* **Narracioni (Shqip):** \"{narr}\"",
            "```text",
            full_prompt,
            "```",
            "",
        ])

    (OUT_DIR / "master_script.json").write_text(json.dumps({"title": "Princesha e Akullit dhe Dritës", "duration_sec": 360, "shots": records}, indent=2, ensure_ascii=False), encoding="utf-8")
    (OUT_DIR / "MASTER_SCRIPT_6MIN.md").write_text("\n".join(md), encoding="utf-8")
    print(f"Created 6-min Master Script: {len(records)} shots ({t_count} TEMPLATE + {p_count} PERSONALIZED) in {OUT_DIR}")


if __name__ == "__main__":
    main()

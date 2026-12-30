#!/usr/bin/env python3
"""Seed EP002: 'Lilo and the Moon Lantern' (45 scenes, 5 acts) into Lilo Studio Manager.

Adds new Universe Bible entities (Little Blue Owl, 5 twilight/night environments,
Moon Lantern & Moon Dewdrops), inserts all 45 Google Flow-ready scenes into SQLite,
creates SC001..SC045 folders, and exports a clean Markdown production script.
"""

import json
import pathlib

from config import (
    DEFAULT_PROJECT_SLUG,
    ensure_episode_dirs,
    ensure_scene_dirs,
    universe_dir,
)
from database import db_session, init_db, utcnow

EP_ID = "EP002"
EP_TITLE = "Lilo and the Moon Lantern"
EP_PREMISE = (
    "At twilight, the magical lanterns of the enchanted forest suddenly go dim, leaving a tiny "
    "blue baby owl afraid of the dark. Together with the Golden Baby Dragon and the Golden "
    "Butterfly, Lilo follows a trail of fireflies to the Ancient Moon Tree, gathers three glowing "
    "moonlight dewdrops, and rekindles the warm night lights of the forest."
)

NEW_CHARACTERS = [
    (
        "CHAR_BABY_OWL",
        "Little Blue Owl",
        "New companion introduced in EP002",
        "Tiny fluffy pastel-blue baby owl with a rounded plush body, soft cream-white belly feathers, "
        "large expressive golden-amber eyes, tiny feather ear tufts, small rounded wings, tiny orange beak, "
        "and cute childlike Pixar proportions.",
        "Maintain exact pastel-blue plumage, cream belly, large golden-amber eyes, tiny beak, and childlike size (slightly smaller than the Golden Baby Dragon) in every scene.",
        "Introduced in Scene 06 frightened of the dark; gains courage by Act 4 and flies happily beside Lilo and the dragon in Act 5.",
    ),
]

NEW_ENVIRONMENTS = [
    (
        "ENV_TWILIGHT_GARDEN",
        "Cottage Garden at Twilight",
        "Lilo's stone cottage and flower garden bathed in deep violet-orange twilight sky, with warm glowing windows and tiny garden lanterns.",
        "Warm sunset fading into indigo twilight, golden cottage windows",
    ),
    (
        "ENV_GLOWING_GLADE",
        "Lantern Glade",
        "Small enchanted forest clearing lined with tiny hanging fairy lanterns suspended from mossy branches.",
        "Soft twilight turning dim blue when lanterns flicker out, later glowing warm gold",
    ),
    (
        "ENV_FIREFLY_PATH",
        "Firefly Forest Path",
        "Winding twilight woodland path illuminated by bioluminescent blue mushrooms, silver moss, and drifting golden fireflies.",
        "Magical indigo night with warm golden firefly trails and soft cyan mushroom glow",
    ),
    (
        "ENV_MOON_LAKE",
        "Starlight Mirror Lake",
        "Calm crystal-clear forest lake reflecting the crescent moon and stars like a mirror, framed by glowing lily pads and willow branches.",
        "Deep midnight blue, silver moonlight reflections, gentle mist",
    ),
    (
        "ENV_MOON_TREE",
        "The Ancient Moon Tree",
        "Colossal silver-barked ancient tree in a sacred clearing with a crystalline crescent-moon lantern cradle hanging from its heart branch.",
        "Luminous silver-blue twilight transforming into radiant warm golden-moonlight",
    ),
]

NEW_OBJECTS = [
    (
        "OBJ_MOON_LANTERN",
        "Golden Moon Lantern",
        "Small ornate brass-and-glass fairy lantern carried by Lilo to guide the friends through the dark forest.",
        "Found dim in Scene 08; sparks softly with dragon fire in Scene 10; glows fully bright from Scene 33 to Scene 45.",
    ),
    (
        "OBJ_SILVER_DEWDROP",
        "Silver Moonlight Dewdrop",
        "First glowing moonlight orb resting on a giant luminous lily pad at Starlight Mirror Lake.",
        "Collected in Scene 22 and placed into the Moon Lantern.",
    ),
    (
        "OBJ_AQUA_DEWDROP",
        "Aqua Starlight Dewdrop",
        "Second glowing moonlight orb nestled inside a crystal hollow beneath a weeping willow.",
        "Collected in Scene 25 and placed into the Moon Lantern.",
    ),
    (
        "OBJ_GOLD_DEWDROP",
        "Golden Firefly Dewdrop",
        "Third glowing moonlight orb carried gently by dancing fireflies near the Moon Tree roots.",
        "Collected in Scene 28 and placed into the Moon Lantern.",
    ),
]

ACTS = [
    (1, "When the Lights Go Out", "At twilight, Lilo notices the forest lanterns dim, reunites with the Golden Dragon, and meets a frightened Little Blue Owl.", 1, 9),
    (2, "The Lantern Quest Begins", "Lilo lights a small Moon Lantern with the dragon's spark and leads the owl into the firefly forest.", 10, 18),
    (3, "Three Dewdrops of Light", "At Starlight Mirror Lake and the Willow Hollow, the friends gently gather the three moonlight dewdrops.", 19, 27),
    (4, "The Ancient Moon Tree", "They reach the Ancient Moon Tree, place the lantern in its cradle, and rekindle the magical night lights across the whole forest.", 28, 36),
    (5, "A Gentle Goodnight", "The Little Blue Owl finds its courage, the forest glows peacefully, and Lilo walks home for a cozy bedtime.", 37, 45),
]

# Tuple format:
# (num, title, env, chars, objs, prompt, camera, audio, ending, dialogue_sq, dialogue_en)
SCENES = [
    # ACT 1 (01-09)
    (1, "Twilight Over the Cottage", "ENV_TWILIGHT_GARDEN", ["CHAR_LILO"], [],
     "Create a cinematic establishing shot of Lilo's cozy stone cottage nestled in the enchanted forest at twilight. The sky glows deep purple and soft orange as the first stars appear. Warm golden light shines from the cottage windows and tiny hanging garden lanterns sway gently in the evening breeze.",
     "Slow wide forward dolly descending toward the stone cottage garden.",
     "Gentle twilight lullaby orchestra, soft crickets, distant evening breeze.",
     "Camera settles facing the wooden front door as warm light spills through a crack as it begins to open.",
     "", ""),
    (2, "Lilo Steps Into the Evening", "ENV_TWILIGHT_GARDEN", ["CHAR_LILO"], [],
     "Continue directly as the wooden cottage door opens inward. Lilo steps out onto the stone pathway wearing his exact rust-red shirt, blue denim overalls with the smiling sun, green glasses, and tan boots. He looks up at the starry twilight sky with wonder and smiles softly.",
     "Medium frontal shot slowly tracking backward as Lilo walks onto the garden path.",
     "Soft footsteps on stone, crickets chirping, gentle harp music.",
     "Lilo pauses beside a glowing garden lantern and notices it flicker unexpectedly.",
     "Uau! Sa yje të bukur!", "Wow! Such beautiful stars!"),
    (3, "The Flickering Lanterns", "ENV_TWILIGHT_GARDEN", ["CHAR_LILO", "CHAR_GOLDEN_BUTTERFLY"], [],
     "Continue with Lilo looking closely at the garden lantern. One by one, the tiny fairy lanterns along the garden path flicker and dim into soft shadows. The magical golden butterfly flutters down from the twilight air and hovers near Lilo's green glasses, glowing gently.",
     "Medium close-up pushing in gently on Lilo, the dimming lantern, and the glowing butterfly.",
     "Soft magical chime fading down, delicate wing flutter, curious pizzicato strings.",
     "The golden butterfly drifts toward the wooden garden gate while Lilo turns to watch it.",
     "Oh! Pse u fikën dritat?", "Oh! Why did the lights go out?"),
    (4, "A Familiar Golden Friend", "ENV_FOREST_GATE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_GOLDEN_BUTTERFLY"], [],
     "Continue at the wooden garden gate in twilight. As Lilo opens the gate, the tiny golden baby dragon glides down joyfully from the canopy with a warm trail of sparkles and lands softly in front of Lilo. Lilo's face lights up with a huge happy smile as he hugs his little dragon friend.",
     "Medium three-quarter shot following Lilo through the gate as the dragon lands.",
     "Soft gate creak, joyful little dragon chirp, warm reuniting orchestral swell.",
     "Lilo and the golden dragon pull back from their hug and look together into the dim twilight forest.",
     "Miku im i vogël! Sa u gëzova që erdhe!", "My little friend! I'm so happy you came!"),
    (5, "Into the Dimming Woods", "ENV_GLOWING_GLADE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_GOLDEN_BUTTERFLY"], [],
     "Continue as Lilo and the golden baby dragon walk carefully into Lantern Glade. Above them, mossy branches hold rows of tiny glass fairy lanterns that have gone dark. Soft blue moonlight filters through the leaves, creating a mysterious yet cozy fairy-tale night.",
     "Wide smooth tracking shot moving behind Lilo and the dragon into the glade.",
     "Soft footsteps on mossy earth, gentle night wind, mysterious celesta melody.",
     "Lilo stops near a mossy tree trunk and tilts his head as a tiny frightened hoot echoes nearby.",
     "", ""),
    (6, "The Little Blue Owl", "ENV_GLOWING_GLADE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], [],
     "Continue with Lilo looking gently toward a hollow at the base of a mossy oak tree. Peeking out from behind glowing ferns is a tiny fluffy pastel-blue baby owl with huge golden-amber eyes, trembling slightly and hiding its face behind one little wing.",
     "Slow cinematic push-in toward the hollow revealing the adorable frightened baby owl.",
     "Soft tiny owl hoot, gentle rustling leaves, tender woodwind music.",
     "Lilo kneels softly in front of the hollow, smiling warmly at the tiny blue owl.",
     "Mos ki frikë, vogëlush. Pse po fshihesh?", "Don't be afraid, little one. Why are you hiding?"),
    (7, "Afraid of the Dark", "ENV_GLOWING_GLADE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], [],
     "Continue with Lilo kneeling warmly before the little blue owl. The tiny owl steps forward one small hop, looks up at the dark unlit hanging lanterns above, and lets out a soft sad hoot while pulling its wings close. The golden dragon gently nudges the owl's wing to comfort it.",
     "Medium close-up framing Lilo, the tiny blue owl, and the golden dragon at eye level.",
     "Gentle sad owl hoot, soft sympathetic dragon coo, tender piano notes.",
     "The little blue owl looks hopefully at Lilo and points one small blue wing toward a dim lantern resting on the moss.",
     "Pylli u errësua dhe ti ke frikë, apo jo?", "The forest got dark and you're scared, aren't you?"),
    (8, "The Dim Moon Lantern", "ENV_GLOWING_GLADE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], ["OBJ_MOON_LANTERN"],
     "Continue as Lilo reaches gently for a small ornate brass-and-glass Moon Lantern resting on a mossy stone. Inside the lantern, only a faint silver ember glimmers weakly. Lilo holds it carefully with both hands and examines the tiny crescent-moon carving on its top.",
     "Close-up transitioning to medium shot as Lilo lifts the ornate Moon Lantern.",
     "Soft metallic clink, faint crystalline chime, curious gentle strings.",
     "Lilo holds the dim Moon Lantern at chest height while the dragon leans in curiously.",
     "Shiko! Ky është një fener magjik!", "Look! This is a magical lantern!"),
    (9, "A Spark of Courage", "ENV_GLOWING_GLADE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], ["OBJ_MOON_LANTERN"],
     "Continue with Lilo holding the Moon Lantern. The golden baby dragon puffs its cheeks and breathes a tiny, harmless swirl of warm golden sparkles onto the glass. The lantern glows softly with a warm cozy amber light—enough to light their path—and the little blue owl gasps with delight.",
     "Medium close-up illuminated by the sudden warm golden glow from the lantern onto all three faces.",
     "Cute tiny sparkle whoosh, magical bell chime, warm hopeful orchestral swell.",
     "Lilo smiles warmly and extends his free hand toward the little blue owl, ready to begin their journey.",
     "Mos u shqetëso! Do ta ndezim prapë gjithë pyllin bashkë!", "Don't worry! We'll light up the whole forest together!"),

    # ACT 2 (10-18)
    (10, "The Firefly Guides", "ENV_FIREFLY_PATH", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL", "CHAR_GOLDEN_BUTTERFLY"], ["OBJ_MOON_LANTERN"],
     "Continue as Lilo stands holding the softly glowing Moon Lantern. The golden butterfly flutters ahead, and a ribbon of tiny golden fireflies rises from the wildflowers, forming a shimmering trail winding deeper into the twilight forest.",
     "Wide cinematic shot pulling back to reveal the glowing ribbon of fireflies stretching down the path.",
     "Delicate sparkling chimes, soft night ambience, adventurous fairy-tale music.",
     "Lilo begins walking along the firefly path with the dragon on his left and the little blue owl hopping eagerly beside his right boot.",
     "Ndiqni xixëllonjat! Ato po na tregojnë rrugën!", "Follow the fireflies! They're showing us the way!"),
    (11, "Walking the Firefly Path", "ENV_FIREFLY_PATH", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], ["OBJ_MOON_LANTERN"],
     "Continue on the winding Firefly Forest Path. Lilo walks carefully with natural toddler steps holding the glowing Moon Lantern ahead of him. Bioluminescent cyan mushrooms line the roots of giant trees, and fireflies dance playfully around the little blue owl's head.",
     "Smooth side-tracking cinematic shot matching Lilo's gentle walking pace.",
     "Soft footsteps, playful twinkling bells, gentle orchestral adventure theme.",
     "The little blue owl trips lightly over a tiny mossy root and flutters its wings clumsily.",
     "", ""),
    (12, "Learning to Be Brave", "ENV_FIREFLY_PATH", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], ["OBJ_MOON_LANTERN"],
     "Continue as the little blue owl lands softly on a cushion of glowing moss, looking embarrassed. The golden baby dragon giggles kindly and helps the owl up with its paw. Lilo kneels, pats the owl gently on the head, and the owl puffs up proudly with a cute determined expression.",
     "Medium shot at toddler eye level with warm lantern light and soft cyan mushroom bokeh.",
     "Cute tiny squeak, soft giggle, warm encouraging flute melody.",
     "The little blue owl hops onto Lilo's left shoulder for a moment, peering bravely forward.",
     "Bravo vogëlush! Je shumë trim!", "Good job, little one! You are so brave!"),
    (13, "The Glowing Mushroom Arch", "ENV_FIREFLY_PATH", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], ["OBJ_MOON_LANTERN"],
     "Continue as the three friends walk beneath a natural archway of twisted mossy roots decorated with softly pulsing blue and lavender mushrooms. Warm light from Lilo's Moon Lantern blends with the cool cyan glow, illuminating smiling expressions on all three friends.",
     "Slow cinematic forward dolly passing under the luminous root archway.",
     "Magical soft humming chimes, gentle footsteps, wonder-filled strings.",
     "Beyond the archway, the trees begin to open toward a shimmering silver horizon.",
     "", ""),
    (14, "The Wooden Bridge by Moonlight", "ENV_WOODEN_BRIDGE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], ["OBJ_MOON_LANTERN"],
     "Continue as Lilo, the golden dragon, and the little blue owl arrive at the familiar old wooden bridge, now bathed in silver moonlight. Below the bridge, the forest stream sparkles with reflected starlight and drifting fireflies.",
     "Wide three-quarter shot showing the moonlit wooden bridge and sparkling stream below.",
     "Gentle babbling water, soft wooden plank creaks, serene night orchestra.",
     "Lilo steps carefully onto the first wooden plank, holding the Moon Lantern steady.",
     "Kujdes mbi urë, miqtë e mi!", "Careful on the bridge, my friends!"),
    (15, "A Funny Shadow", "ENV_WOODEN_BRIDGE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], ["OBJ_MOON_LANTERN"],
     "Continue in the middle of the wooden bridge. The golden dragon holds its wings wide in front of Lilo's lantern, casting a giant silly dragon shadow on a mossy boulder across the stream. At first the little blue owl jumps in surprise, then realizes it's just a shadow and hoots with happy laughter.",
     "Medium shot showing the bridge, the playful dragon, and the giant cute shadow on the rock.",
     "Playful woodwind trill, cheerful child giggle, cute owl hoot-laugh.",
     "All three friends laugh together on the bridge, the owl no longer scared of shadows.",
     "Haha! Është vetëm hija jote!", "Haha! It's just your shadow!"),
    (16, "The Whispering Wind", "ENV_FIREFLY_PATH", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL", "CHAR_GOLDEN_BUTTERFLY"], ["OBJ_MOON_LANTERN"],
     "Continue stepping off the far end of the bridge. A gentle silver breeze sweeps through the tall grass, carrying glowing dandelion seeds across the path. The golden butterfly circles the Moon Lantern once and darts ahead toward a shimmering clearing.",
     "Smooth rear tracking shot following the glowing dandelion seeds and butterfly.",
     "Soft breeze rustling leaves, twinkling wind-chime tones, airy strings.",
     "Lilo shields his eyes gently from the sparkles and sees a vast glowing lake through the trees.",
     "", ""),
    (17, "First Sight of Starlight Lake", "ENV_MOON_LAKE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], ["OBJ_MOON_LANTERN"],
     "Continue as the three friends emerge from the trees onto the mossy shore of Starlight Mirror Lake. The calm water reflects the glowing crescent moon and thousands of stars like a liquid sky. Giant glowing lily pads float gently near the bank.",
     "Wide sweeping cinematic reveal panning across the breathtaking moonlit lake.",
     "Soft lapping water, shimmering harp arpeggios, magical awe-inspiring strings.",
     "Lilo stops in amazement at the water's edge, noticing three glowing beams reflected in the lake.",
     "Uau! Liqeni duket si qiell me yje!", "Wow! The lake looks like a starry sky!"),
    (18, "The Lantern's Secret", "ENV_MOON_LAKE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], ["OBJ_MOON_LANTERN"],
     "Continue at the shore of Starlight Mirror Lake. Lilo's Moon Lantern suddenly pulses gently, showing three tiny empty crystal slots around its brass rim. Three faint trails of fireflies point toward three glowing spots: a lily pad on the lake, a willow hollow, and a mossy root archway.",
     "Close-up on the Moon Lantern's three glowing empty slots, then pulling back to Lilo and his friends.",
     "Three distinct musical bell notes, soft magical hum, gentle wonder music.",
     "Lilo looks at the glowing silver orb shimmering on a lily pad near the shore and points excitedly.",
     "Feneri ka nevojë për tri pika drite!", "The lantern needs three drops of light!"),

    # ACT 3 (19-27)
    (19, "The Silver Lily Pad", "ENV_MOON_LAKE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], ["OBJ_MOON_LANTERN", "OBJ_SILVER_DEWDROP"],
     "Continue along the edge of Starlight Mirror Lake. Just a short distance from the shore, resting in the center of a giant luminous lily pad, sits a radiant Silver Moonlight Dewdrop glowing like liquid starlight. Gentle ripples shimmer around it.",
     "Medium shot over Lilo's shoulder framing the glowing silver dewdrop on the lily pad.",
     "Gentle water ripples, delicate silver chime, soft anticipatory strings.",
     "Lilo reaches forward carefully from the mossy bank, realizing it is just slightly too far for his hand.",
     "Shiko pikën e parë të argjendtë!", "Look at the first silver drop!"),
    (20, "Stepping Stones of Light", "ENV_MOON_LAKE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], ["OBJ_MOON_LANTERN", "OBJ_SILVER_DEWDROP"],
     "Continue at the lake edge. The golden baby dragon hovers playfully above the water, tapping three smooth flat stepping stones with its tiny paws. Each stone lights up softly beneath the moonlight, forming a safe little path right up to the giant lily pad.",
     "Medium tracking shot following the dragon as it hops across the stepping stones.",
     "Soft splash, three musical stone chimes, cheerful playful harp.",
     "Lilo smiles gratefully and takes his first careful step onto the glowing stepping stone.",
     "", ""),
    (21, "Reaching the Silver Dewdrop", "ENV_MOON_LAKE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], ["OBJ_MOON_LANTERN", "OBJ_SILVER_DEWDROP"],
     "Continue as Lilo balances carefully across the three smooth stones with arms out slightly, carrying the Moon Lantern in one hand. He kneels gently at the last stone and extends his fingers toward the glowing Silver Moonlight Dewdrop.",
     "Medium close-up capturing Lilo's gentle concentration and the silver reflections on his glasses.",
     "Gentle water lapping, shimmering crystalline resonance, tender strings.",
     "The Silver Moonlight Dewdrop floats delicately off the lily pad into Lilo's open palm.",
     "", ""),
    (22, "The First Light Ignites", "ENV_MOON_LAKE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], ["OBJ_MOON_LANTERN", "OBJ_SILVER_DEWDROP"],
     "Continue as Lilo gently guides the Silver Moonlight Dewdrop into the first crystal slot of the Moon Lantern. A warm wave of silver-gold light bursts softly outward, making the lantern shine noticeably brighter. The little blue owl flaps its wings happily.",
     "Close-up on the lantern igniting, pulling back to show all three friends smiling in the brighter glow.",
     "Rich magical bell chord, warm sparkle shimmer, uplifting orchestral phrase.",
     "Lilo steps back onto the mossy shore and looks toward the weeping willow glowing softly nearby.",
     "Njëra u gjet! Tani le të gjejmë të dytën!", "One found! Now let's find the second one!"),
    (23, "The Weeping Willow Hollow", "ENV_MOON_LAKE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], ["OBJ_MOON_LANTERN", "OBJ_AQUA_DEWDROP"],
     "Continue as Lilo, the dragon, and the little blue owl approach an ancient weeping willow beside the lake. Long curtains of glowing silver-green willow vines hang down like a magical veil, concealing a soft aqua-blue light pulsing inside a hollow trunk.",
     "Smooth forward tracking shot pushing gently toward the shimmering willow curtain.",
     "Soft rustling willow leaves, mysterious aquatic chime, gentle flute.",
     "Lilo gently parts the glowing willow vines with his hand to peek inside.",
     "", ""),
    (24, "The Owl's Brave Flight", "ENV_MOON_LAKE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], ["OBJ_MOON_LANTERN", "OBJ_AQUA_DEWDROP"],
     "Continue inside the willow hollow. High up on a delicate crystal shelf rests the glowing Aqua Starlight Dewdrop—too narrow for Lilo or the dragon to climb. The little blue owl takes a deep brave breath, spreads its small blue wings, and flutters steadily upward toward the glowing orb.",
     "Medium low-angle shot tracking upward with the little blue owl's brave flight.",
     "Soft determined owl hoot, gentle wingbeats, inspiring gentle orchestral rise.",
     "The little blue owl gently cradles the Aqua Starlight Dewdrop in its tiny feet and glides back down.",
     "Ti mund t'ia dalësh, vogëlush!", "You can do it, little one!"),
    (25, "The Second Light Ignites", "ENV_MOON_LAKE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], ["OBJ_MOON_LANTERN", "OBJ_AQUA_DEWDROP"],
     "Continue as the little blue owl lands proudly in front of Lilo and drops the glowing Aqua Starlight Dewdrop into Lilo's hands. Lilo places it into the second slot of the Moon Lantern. Brilliant aqua-and-gold light swirls inside the glass as Lilo cheers warmly for the owl.",
     "Medium close-up lit by radiant aqua-gold lantern light across their joyful faces.",
     "Harmonious crystalline chime, happy owl chirp, warm triumphant strings.",
     "The Moon Lantern casts a bright beam forward along the path leading toward a colossal glowing silhouette.",
     "Sa i zoti je! Tani na mbetet vetëm pika e fundit!", "How clever you are! Now only the last drop remains!"),
    (26, "The Firefly Meadow", "ENV_FIREFLY_PATH", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL", "CHAR_GOLDEN_BUTTERFLY"], ["OBJ_MOON_LANTERN", "OBJ_GOLD_DEWDROP"],
     "Continue as the three friends step into a magical clearing near the roots of a colossal silver tree. Hundreds of golden fireflies swirl in a slow joyful spiral around a floating Golden Firefly Dewdrop hovering gently above a bed of glowing bluebells.",
     "Wide cinematic shot circling smoothly around the swirling golden firefly spiral.",
     "Sparkling chorus of delicate bells, soft night breeze, magical orchestral crescendo.",
     "Lilo and the dragon walk slowly toward the swirling fireflies, holding the Moon Lantern forward.",
     "", ""),
    (27, "The Third Dewdrop Joins", "ENV_MOON_TREE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], ["OBJ_MOON_LANTERN", "OBJ_GOLD_DEWDROP"],
     "Continue as the fireflies part gracefully like a curtain. The Golden Firefly Dewdrop drifts gently down on its own and settles into the third and final slot of Lilo's Moon Lantern. All three slots glow together in a dazzling warm harmony of silver, aqua, and gold.",
     "Close-up on the fully illuminated Moon Lantern, slowly pulling back to reveal the friends in awe.",
     "Full magical chord of chimes and harp, warm glowing hum, emotional strings.",
     "Lilo raises his gaze upward toward the towering Ancient Moon Tree directly in front of them.",
     "Të tria dritat u bashkuan!", "All three lights are together!"),

    # ACT 4 (28-36)
    (28, "The Ancient Moon Tree", "ENV_MOON_TREE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], ["OBJ_MOON_LANTERN"],
     "Continue from Lilo looking upward. Reveal the breathtaking Ancient Moon Tree standing in the heart of the forest: an enormous silver-barked tree with luminous blue-silver leaves reaching toward the starry sky. Hanging gently from its lowest heart branch is an ornate crescent-moon cradle.",
     "Slow vertical tilt-up revealing the majestic scale of the Ancient Moon Tree.",
     "Majestic gentle choir-like strings, soft shimmering leaves, magical awe.",
     "Camera settles on the crescent-moon cradle waiting softly above Lilo's reach.",
     "Ja ku është Pema e Hënës!", "There is the Moon Tree!"),
    (29, "Approaching the Heart Branch", "ENV_MOON_TREE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], ["OBJ_MOON_LANTERN"],
     "Continue as Lilo walks up the natural mossy steps formed by the giant roots of the Moon Tree, carefully holding the brilliantly glowing Moon Lantern. The golden dragon and the little blue owl flutter side by side right beside him.",
     "Medium tracking shot following Lilo climbing the gentle mossy root steps.",
     "Soft footsteps on moss, gentle wing flutters, warm anticipatory orchestral music.",
     "Lilo reaches the top mossy ledge directly beneath the hanging crescent-moon cradle.",
     "", ""),
    (30, "Lifting the Moon Lantern Together", "ENV_MOON_TREE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], ["OBJ_MOON_LANTERN"],
     "Continue beneath the crescent-moon cradle. Lilo stretches both arms up high with the glowing Moon Lantern, while the golden dragon and the little blue owl gently lift the handle from each side together, guiding the lantern smoothly upward into the cradle.",
     "Medium close-up emphasizing teamwork as all three friends lift the glowing lantern together.",
     "Warm shimmering chime, gentle effort sounds, rising inspiring orchestra.",
     "The Moon Lantern clicks softly into the center of the crescent-moon cradle.",
     "Së bashku mund t'ia dalim!", "Together we can do it!"),
    (31, "The Heart of the Tree Awakens", "ENV_MOON_TREE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], ["OBJ_MOON_LANTERN"],
     "Continue the exact moment the Moon Lantern settles into the cradle. A radiant pulse of warm golden-silver light shoots up through the silver trunk and spreads out through every branch of the Ancient Moon Tree, making thousands of leaves shimmer like starlight.",
     "Wide cinematic shot pulling back as the entire Ancient Moon Tree lights up in golden-silver brilliance.",
     "Powerful gentle chime wave, soaring orchestral swell, shimmering magical sparkles.",
     "A glowing wave of golden light ripples outward from the tree into the surrounding forest.",
     "", ""),
    (32, "Lanterns Rekindle Across the Woods", "ENV_GLOWING_GLADE", ["CHAR_GOLDEN_BUTTERFLY"], [],
     "Continue following the golden wave of light gliding smoothly through the enchanted forest. Every dark hanging fairy lantern along the mossy branches bursts back into warm cozy golden light one after another, chasing away the heavy shadows.",
     "Smooth cinematic flying tracking shot following the wave of light through the glade.",
     "Cascading warm glass chimes, joyful soaring strings, magical breeze.",
     "The light wave sweeps over the wooden bridge and across Starlight Mirror Lake.",
     "", ""),
    (33, "Starlight Lake Glows", "ENV_MOON_LAKE", ["CHAR_GOLDEN_BUTTERFLY"], [],
     "Continue as the golden wave of light glides across Starlight Mirror Lake and the weeping willow. Every lily pad blooms softly with warm luminescence and the water reflects a dazzling mosaic of stars and golden forest lanterns.",
     "Wide gliding aerial shot skimming gently across the luminous lake.",
     "Sparkling harp cascade, serene night water, uplifting fairy-tale orchestra.",
     "The wave of warm light returns toward the Ancient Moon Tree clearing.",
     "", ""),
    (34, "A Forest Full of Warmth", "ENV_MOON_TREE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], ["OBJ_MOON_LANTERN"],
     "Continue back at the Ancient Moon Tree clearing. Lilo, the golden baby dragon, and the little blue owl look around in pure joy as the entire forest around them glows warmly with hundreds of rekindled fairy lanterns and dancing fireflies.",
     "Slow 180-degree cinematic orbit around the three happy friends bathed in warm golden night light.",
     "Joyful triumphant gentle orchestra, happy dragon chirp, cheerful owl hoot.",
     "Lilo jumps lightly with excitement and claps his hands together.",
     "Ia dolëm! Pylli po ndriçon prapë!", "We did it! The forest is shining again!"),
    (35, "The Owl's Happy Flight", "ENV_MOON_TREE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], ["OBJ_MOON_LANTERN"],
     "Continue in the glowing Moon Tree clearing. No longer afraid of the night, the little blue owl spreads its wings proudly and flies in a joyful playful loop around Lilo and the golden dragon, trailing tiny sparkles of silver-blue stardust.",
     "Medium tracking shot following the little blue owl's joyful circular flight around Lilo.",
     "Happy melodic owl hoots, sparkling chimes, playful waltz-like woodwinds.",
     "The little blue owl lands gently in front of Lilo and bows its tiny head gratefully.",
     "", ""),
    (36, "A Firefly Thank You", "ENV_MOON_TREE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], ["OBJ_MOON_LANTERN"],
     "Continue as the little blue owl nuzzles gently against Lilo's cheek with a sweet grateful chirp. A tiny glowing miniature moon-charm made of soft golden light floats down from the Moon Tree and settles warmly near Lilo's pocket beside the embroidered sun.",
     "Warm intimate close-up of Lilo smiling with rosy cheeks as the little owl nuzzles him.",
     "Sweet affectionate owl chirp, tender lullaby music box chimes.",
     "Lilo hugs both the little blue owl and the golden dragon softly.",
     "Faleminderit që u bëre miku ynë!", "Thank you for becoming our friend!"),

    # ACT 5 (37-45)
    (37, "The Golden Night Dance", "ENV_MOON_TREE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL", "CHAR_GOLDEN_BUTTERFLY"], ["OBJ_MOON_LANTERN"],
     "Continue in the luminous clearing. The golden baby dragon, the little blue owl, and the golden butterfly fly together in a gentle joyful dance above Lilo while fireflies twinkle like tiny stars all around them. Lilo spins slowly, giggling with delight.",
     "Medium wide shot smoothly pulling back as the magical friends dance in warm golden light.",
     "Playful magical lullaby dance, child laughter, sparkling bells.",
     "The dance slows peacefully as Lilo lets out a small cute sleepy yawn.",
     "", ""),
    (38, "Time to Head Home", "ENV_FIREFLY_PATH", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL", "CHAR_GOLDEN_BUTTERFLY"], [],
     "Continue as Lilo begins walking peacefully back along the now warmly lit Firefly Forest Path. Every hanging lantern along the path glows softly gold, making the night forest feel completely safe, cozy, and welcoming.",
     "Smooth side tracking shot walking gently beside Lilo, the dragon, and the fluttering owl.",
     "Soft footsteps, peaceful crickets, gentle calming orchestral lullaby.",
     "Lilo smiles sleepily as they approach the wooden bridge glowing with warm lanterns.",
     "Tani është koha të kthehemi në shtëpi.", "Now it's time to go back home."),
    (39, "Crossing the Lantern Bridge", "ENV_WOODEN_BRIDGE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], [],
     "Continue as Lilo, the golden dragon, and the little blue owl cross the wooden bridge together. Warm golden lanterns illuminate the wooden railings and cast golden ribbons across the calm sparkling stream below.",
     "Wide serene shot framing the three friends crossing the warm glowing bridge.",
     "Gentle stream water, soft footsteps, soothing flute and harp.",
     "They reach the far side of the bridge where the familiar path leads toward Lilo's cottage.",
     "", ""),
    (40, "Back at Lantern Glade", "ENV_GLOWING_GLADE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], [],
     "Continue as they pass through Lantern Glade, now completely illuminated with warm golden fairy lanterns. The little blue owl flutters happily up to its cozy mossy oak branch, looking down proudly with bright fearless golden-amber eyes.",
     "Medium shot looking up gently as the little blue owl perches safely on its glowing branch.",
     "Happy peaceful owl hoot, gentle night breeze, warm tender strings.",
     "Lilo waves up warmly at the little blue owl perched beneath a glowing lantern.",
     "Natën e mirë, buf i vogël trim!", "Goodnight, brave little owl!"),
    (41, "The Owl's Goodnight", "ENV_GLOWING_GLADE", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_BABY_OWL"], [],
     "Continue with the little blue owl flapping both tiny wings in a sweet goodbye wave from its glowing branch. The golden dragon waves its paw back, and together Lilo and the dragon continue softly toward the wooden garden gate.",
     "Medium close-up on the smiling little owl waving, then gently panning down to Lilo walking on.",
     "Soft sweet owl hoot, gentle twinkling bells, warm lullaby strings.",
     "The cozy warm windows of Lilo's stone cottage appear just beyond the garden gate.",
     "", ""),
    (42, "At the Garden Gate", "ENV_TWILIGHT_GARDEN", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_GOLDEN_BUTTERFLY"], [],
     "Continue at the wooden garden gate outside Lilo's cottage. All the garden lanterns are glowing warmly again. Lilo turns to the golden baby dragon, kneels gently, and gives his loyal dragon friend a warm goodnight hug.",
     "Warm medium shot framed by the glowing garden flowers and cozy cottage behind them.",
     "Tender soft hug sound, gentle dragon purr-chirp, heartfelt lullaby piano.",
     "Lilo stands up smiling as the golden dragon rises softly into the starry air.",
     "Natën e mirë, miku im! Shihemi nesër!", "Goodnight, my friend! See you tomorrow!"),
    (43, "Into the Starry Sky", "ENV_TWILIGHT_GARDEN", ["CHAR_LILO", "CHAR_GOLDEN_DRAGON", "CHAR_GOLDEN_BUTTERFLY"], [],
     "Continue as the tiny golden baby dragon hovers lovingly for a second, waves its little paw, and glides gracefully back toward the glowing enchanted forest leaving a soft trail of golden sparkles in the starry sky. Lilo waves happily from the garden path.",
     "Medium rear three-quarter shot over Lilo's shoulder watching the golden dragon fly toward the glowing woods.",
     "Soft magical wingbeats, shimmering sparkles, peaceful nostalgic strings.",
     "Lilo turns warmly toward his cozy stone cottage door.",
     "", ""),
    (44, "Home Safe and Warm", "ENV_TWILIGHT_GARDEN", ["CHAR_LILO", "CHAR_GOLDEN_BUTTERFLY"], [],
     "Continue as Lilo walks up the stone pathway to his cottage door. The golden butterfly lands softly for a brief second on the glowing lantern beside the door, shimmering warmly. Lilo opens the wooden door, looks back once with a sweet sleepy smile, and steps inside.",
     "Slow smooth dolly pulling gently back as Lilo enters the warm glowing cottage.",
     "Soft wooden door opening and closing gently, soothing music box lullaby.",
     "The wooden door closes softly while warm golden light glows peacefully from the cottage windows.",
     "", ""),
    (45, "The Light Inside Every Heart", "ENV_TWILIGHT_GARDEN", ["CHAR_GOLDEN_BUTTERFLY"], [],
     "Continue from the cozy cottage nestled in the glowing enchanted forest under a sparkling starry sky and crescent moon. The camera slowly rises above the treetops, revealing the entire enchanted forest shimmering peacefully with thousands of warm golden lanterns and fireflies. Fade gently to black at the very end. No text, credits, logos, or watermarks.",
     "Slow majestic crane-up rising above the cottage and the luminous night forest.",
     "Warm serene lullaby orchestra concluding with a soft celesta chord and gentle crickets.",
     "Slow peaceful fade to black over the starry glowing forest.",
     "Sepse edhe nata më e errët ndriçohet menjëherë, kur kemi pranë një mik me zemër të ngrohtë.",
     "Because even the darkest night shines bright the moment we have a kind-hearted friend beside us."),
]


def export_markdown_script(ep_path: pathlib.Path) -> pathlib.Path:
    lines = [
        f"# {EP_ID} — {EP_TITLE}",
        "",
        f"> **Premise:** {EP_PREMISE}",
        "> **Format:** 45 scenes × ~8 seconds (16:9, 24 fps) — Google Flow Semi-Automated Pipeline",
        "",
        "---",
        "",
    ]
    cur_act = 0
    for sc in SCENES:
        num, title, env, chars, objs, prompt, cam, aud, endf, d_sq, d_en = sc
        act = next(a for a in ACTS if a[3] <= num <= a[4])
        if act[0] != cur_act:
            cur_act = act[0]
            lines.append(f"## ACT {act[0]} — {act[1].upper()}")
            lines.append(f"*{act[2]}*")
            lines.append("")
        lines.append(f"### SCENE {num:02d} – {title.upper()}")
        lines.append(f"- **Environment:** `{env}` | **Characters:** {', '.join(f'`{c}`' for c in chars)}" + (f" | **Objects:** {', '.join(f'`{o}`' for o in objs)}" if objs else ""))
        lines.append("")
        lines.append("**VIDEO PROMPT**")
        lines.append(prompt)
        lines.append("")
        if d_en:
            lines.append(f"**DIALOGUE (ENGLISH):** \"{d_en}\"")
        lines.append(f"**CAMERA:** {cam}")
        lines.append(f"**AUDIO:** {aud}")
        lines.append(f"**ENDING FRAME:** {endf}")
        lines.append("")
        lines.append("---")
        lines.append("")
    out = ep_path / "script" / "EP002_Lilo_and_the_Moon_Lantern.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def main() -> None:
    init_db()
    now = utcnow()
    ep_path = ensure_episode_dirs(EP_ID, DEFAULT_PROJECT_SLUG)
    (universe_dir(DEFAULT_PROJECT_SLUG) / "characters" / "little-blue-owl").mkdir(parents=True, exist_ok=True)

    with db_session() as conn:
        for cid, name, role, app_txt, id_rules, st_rules in NEW_CHARACTERS:
            conn.execute(
                """INSERT OR REPLACE INTO characters
                   (id, project_id, name, role, canonical_appearance, identity_rules, story_state_rules, version, status, created_at, updated_at)
                   VALUES (?, 'PRJ_LILO_WONDER_TALES', ?, ?, ?, ?, ?, 1, 'approved', ?, ?)""",
                (cid, name, role, app_txt, id_rules, st_rules, now, now),
            )
        for eid, name, desc, light in NEW_ENVIRONMENTS:
            conn.execute(
                """INSERT OR REPLACE INTO environments
                   (id, project_id, name, description, lighting_palette, version, status, created_at, updated_at)
                   VALUES (?, 'PRJ_LILO_WONDER_TALES', ?, ?, ?, 1, 'approved', ?, ?)""",
                (eid, name, desc, light, now, now),
            )
        for oid, name, use, rules in NEW_OBJECTS:
            conn.execute(
                """INSERT OR REPLACE INTO objects
                   (id, project_id, name, story_use, state_rules, version, status, created_at, updated_at)
                   VALUES (?, 'PRJ_LILO_WONDER_TALES', ?, ?, ?, 1, 'approved', ?, ?)""",
                (oid, name, use, rules, now, now),
            )

        conn.execute(
            """INSERT OR REPLACE INTO episodes
               (id, project_id, episode_number, title, premise, aspect_ratio, target_clip_seconds, planned_scene_count, status, created_at, updated_at)
               VALUES (?, 'PRJ_LILO_WONDER_TALES', 2, ?, ?, '16:9', 8.0, 45, 'ready_for_flow', ?, ?)""",
            (EP_ID, EP_TITLE, EP_PREMISE, now, now),
        )
        for act_num, title, fn, s_start, s_end in ACTS:
            conn.execute(
                """INSERT OR REPLACE INTO acts (id, episode_id, act_number, title, story_function, start_scene, end_scene)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (f"{EP_ID}_ACT{act_num}", EP_ID, act_num, title, fn, s_start, s_end),
            )

        prev_end = ""
        for sc in SCENES:
            num, title, env, chars, objs, prompt, cam, aud, endf, d_sq, d_en = sc
            scene_id = f"{EP_ID}_SC{num:03d}"
            act_num = next(a[0] for a in ACTS if a[3] <= num <= a[4])
            ensure_scene_dirs(EP_ID, num, DEFAULT_PROJECT_SLUG)

            conn.execute(
                """INSERT OR REPLACE INTO scenes (
                       id, episode_id, act_number, scene_number, title, duration_seconds, aspect_ratio,
                       source_description, video_prompt, camera_direction, audio_direction, ending_frame_note,
                       dialogue_albanian, dialogue_english, characters_json, environment_id, objects_json,
                       continuity_in, continuity_out, flow_prompt_version, status, created_at, updated_at
                   ) VALUES (?, ?, ?, ?, ?, 8.0, '16:9', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 'ready_for_flow', ?, ?)""",
                (
                    scene_id, EP_ID, act_num, num, title, prompt[:200], prompt, cam, aud, endf,
                    "", d_en, json.dumps(chars), env, json.dumps(objs), prev_end, endf, now, now,
                ),
            )
            conn.execute(
                """INSERT OR IGNORE INTO scene_prompt_versions
                   (scene_id, version, video_prompt, camera_direction, audio_direction, ending_frame_note, dialogue_albanian, notes, created_at)
                   VALUES (?, 1, ?, ?, ?, ?, ?, 'Initial EP002 script', ?)""",
                (scene_id, prompt, cam, aud, endf, d_sq, now),
            )
            prev_end = endf

    md_path = export_markdown_script(ep_path)
    (ep_path / "episode.json").write_text(
        json.dumps({"id": EP_ID, "title": EP_TITLE, "premise": EP_PREMISE, "scenes": len(SCENES), "created_at": now}, indent=2),
        encoding="utf-8",
    )
    print(f"Seeded {EP_ID} ({len(SCENES)} scenes) + exported script: {md_path}")


if __name__ == "__main__":
    main()

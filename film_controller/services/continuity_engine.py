"""
Serialized Continuity Engine — Season 1: Brave Baby: King of the Jungle
10 Episodes x 5 Shots (8s each) = 40s YouTube Shorts per day -> 6m 40s seamless Long-Form Movie.

Every Shot N has an explicit `end_state` that flows directly into Shot N+1's `start_state`,
and every Episode K Shot 5 ends with a visual bridge that opens Episode K+1 Shot 1.
"""

import json
import sys
from pathlib import Path
from typing import Any, Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import CHARACTERS_DIR, DAILY_PACKS_DIR, SCENES_DIR
from database import get_db, utc_now

LIGHTING_LOCK = (
    "Warm golden morning sunbeams filtering through lush emerald jungle canopy, "
    "soft Pixar Disney 3D feature-film lighting, rich subsurface scattering, crisp 9:16 vertical."
)
BABY_LOCK = (
    "Brave Baby from the reference image (adorable 1-2 year old toddler boy with messy dark brown hair, "
    "tilted tiny golden crown, white tee, sky-blue overalls with a golden star patch, red sneakers)"
)

SEASON_1_EPISODES: List[Dict[str, Any]] = [
    {
        "episode_number": 1,
        "title": "The Lion Who Forgot How to Smile",
        "moral_theme": "Kindness melts anger",
        "companion_name": "Leo the Giant Lion",
        "bridge_from_prev": "Opening of Season 1 in the sunlit emerald jungle.",
        "bridge_to_next": "Soft crying echoes from behind the riverside ferns; a tiny gray elephant trunk peeks out.",
        "shots": [
            {
                "shot_number": 1,
                "start_state": "Sunny mossy jungle clearing; Brave Baby sits happily playing with a golden butterfly.",
                "action": "A giant fluffy golden lion steps out from the ferns and lets out a booming roar, blowing Brave Baby's hair back; instead of crying, Brave Baby claps and giggles fearlessly.",
                "end_state": "The giant lion stands towering over the giggling baby, leaning his massive face close.",
                "camera_motion": "Smooth cinematic push-in from wide clearing to medium two-shot.",
                "audio_cue": "Birds chirping, deep playful lion roar, bright adorable baby giggle and tiny claps.",
            },
            {
                "shot_number": 2,
                "start_state": "Exact continuation: giant golden lion leans close over Brave Baby on the mossy jungle floor.",
                "action": "Brave Baby beams with a cheeky smile, pulls a glowing sky-blue pacifier from his overall pocket, and holds it up right to the lion's nose; the lion freezes in comical surprise with wide curious eyes.",
                "end_state": "Lion's nose is inches from the glowing blue pacifier; Brave Baby's arm is extended smiling.",
                "camera_motion": "Gentle arc from side-medium to expressive close-up on the lion's wide eyes and pacifier.",
                "audio_cue": "Soft sparkle chime on pacifier, comical puzzled lion sniff, baby happy babble.",
            },
            {
                "shot_number": 3,
                "start_state": "Exact continuation: lion's nose inches from the blue pacifier held by Brave Baby.",
                "action": "Brave Baby gently pops the blue pacifier into the giant lion's mouth and boops his big pink nose; the lion's fierce brow instantly melts into pure bliss and he flops onto his side purring like a giant kitten.",
                "end_state": "Giant lion lies happily on his side on the soft grass sucking the pacifier, tail wagging slowly beside Brave Baby.",
                "camera_motion": "Smooth downward tilt following the lion flopping onto the mossy grass.",
                "audio_cue": "Cute pop sound, gentle nose boop, deep warm comical purring and baby laughter.",
            },
            {
                "shot_number": 4,
                "start_state": "Exact continuation: purring giant lion lies on the grass beside laughing Brave Baby.",
                "action": "The lion gently scoops Brave Baby onto his fluffy golden back with his paw and stands up proudly; Brave Baby adjusts his tilted golden crown and cheers like a tiny jungle king.",
                "end_state": "Brave Baby sits triumphantly atop the smiling lion's back in the sunlit clearing.",
                "camera_motion": "Heroic low-angle rise as the lion stands up with Brave Baby on his back.",
                "audio_cue": "Warm triumphant playful orchestral swell, joyful baby cheer.",
            },
            {
                "shot_number": 5,
                "start_state": "Exact continuation: Brave Baby rides proudly on the smiling lion's back in the clearing.",
                "action": "They celebrate with a joyful high-five; then in the final 3 seconds, both freeze and look toward the sparkling jungle river where soft crying is heard and a tiny trembling baby elephant trunk peeks out from behind wet reeds.",
                "end_state": "Brave Baby and the lion gaze curiously toward the riverbank where the baby elephant's trunk peeks through the ferns.",
                "camera_motion": "Slow pan right from the celebrating duo to reveal the trembling baby elephant trunk by the river.",
                "audio_cue": "Happy giggle fading into gentle rushing river and a tiny sad elephant trumpet.",
            },
        ],
    },
    {
        "episode_number": 2,
        "title": "The Elephant Afraid of Water",
        "moral_theme": "Courage is trying with a friend",
        "companion_name": "Ellie the Baby Elephant",
        "bridge_from_prev": "Continues directly from Ep 1 Shot 5: Brave Baby on the lion's back looking at the baby elephant by the river.",
        "bridge_to_next": "A cheeky little brown monkey swings down from a vine and snatches Brave Baby's golden crown!",
        "shots": [
            {
                "shot_number": 1,
                "start_state": "Exact continuation from Ep 1: Brave Baby rides the smiling golden lion up to the sparkling jungle riverbank where a tiny baby elephant hides nervously behind ferns.",
                "action": "The baby elephant dips one toe into the shallow clear water, yelps comically at a tiny splash, and hides behind its big floppy ears while Brave Baby climbs down gently.",
                "end_state": "Brave Baby stands on the mossy riverbank facing the shy baby elephant hiding behind its ears, lion watching warmly behind.",
                "camera_motion": "Smooth tracking shot walking toward the sunlit riverbank.",
                "audio_cue": "Gentle river babble, tiny water splash, cute shy elephant squeak.",
            },
            {
                "shot_number": 2,
                "start_state": "Exact continuation: Brave Baby faces the shy baby elephant hiding behind its big ears at the riverbank.",
                "action": "Brave Baby marches fearlessly into the ankle-deep sparkling water, splashes playfully with his red sneakers, and laughs as rainbow droplets fly into the air.",
                "end_state": "Brave Baby stands knee-deep in shimmering water holding out both hands invitingly to the peeking elephant.",
                "camera_motion": "Low-angle water-level push-in showing sparkling droplets.",
                "audio_cue": "Playful water splashes, bright joyful baby giggles.",
            },
            {
                "shot_number": 3,
                "start_state": "Exact continuation: Brave Baby holds out hands from shallow sparkling water; baby elephant peeks out.",
                "action": "Encouraged by Brave Baby's smile and a gentle nudge from the golden lion, the baby elephant takes a brave step into the water, realizes it feels wonderful, and sprays a shimmering rainbow fountain from its trunk.",
                "end_state": "Rainbow mist arches over the laughing baby elephant, Brave Baby, and the lion.",
                "camera_motion": "Sweeping upward tilt following the rainbow water fountain.",
                "audio_cue": "Joyful water spray whoosh, triumphant cute elephant trumpet, giggles.",
            },
            {
                "shot_number": 4,
                "start_state": "Exact continuation: rainbow water spray sparkles over Brave Baby, baby elephant, and golden lion.",
                "action": "The happy baby elephant lifts Brave Baby gently with its trunk, gives him a playful spin, and sets him back atop the lion's back; all three laugh together as best friends.",
                "end_state": "Brave Baby sits happily on the lion with the proud baby elephant walking right beside them.",
                "camera_motion": "Warm circular dolly around the new trio of friends.",
                "audio_cue": "Cheerful xylophone melody, happy baby cheers and elephant trumpeting.",
            },
            {
                "shot_number": 5,
                "start_state": "Exact continuation: Brave Baby on the lion walking with the happy baby elephant along the sunlit trail.",
                "action": "They march joyfully forward; in the final 3 seconds, a mischievous little brown monkey swings down on a jungle vine, playfully plucks the tiny golden crown right off Brave Baby's head, and perches on a high branch giggling.",
                "end_state": "Cheeky monkey holds the shiny golden crown on a high branch while Brave Baby, lion, and elephant look up in comical shock.",
                "camera_motion": "Quick dynamic whip-tilt up to the cheeky monkey on the vine.",
                "audio_cue": "Vine whoosh, comical boing, mischievous monkey chatter.",
            },
        ],
    },
    {
        "episode_number": 3,
        "title": "The Crown-Stealing Monkey",
        "moral_theme": "Sharing turns mischief into friendship",
        "companion_name": "Milo the Cheeky Monkey",
        "bridge_from_prev": "Continues directly from Ep 2 Shot 5: cheeky monkey on a high branch holding Brave Baby's golden crown.",
        "bridge_to_next": "Monkey points excitedly ahead to a broken wooden bridge over a misty canyon.",
        "shots": [
            {
                "shot_number": 1,
                "start_state": "Exact continuation from Ep 2: cheeky brown monkey wears Brave Baby's golden crown on a branch while Brave Baby, lion, and baby elephant look up.",
                "action": "The monkey does a silly royal dance on the branch mimicking a king; Brave Baby bursts out laughing and claps instead of getting angry, surprising the monkey.",
                "end_state": "Monkey pauses mid-dance, tilting his head curiously down at the laughing baby.",
                "camera_motion": "Playful tilt between the dancing monkey and the clapping baby.",
                "audio_cue": "Goofy monkey chatter, bright baby laughter and claps.",
            },
            {
                "shot_number": 2,
                "start_state": "Exact continuation: curious monkey looks down from the branch at laughing Brave Baby.",
                "action": "Brave Baby pulls a shiny golden banana from a nearby bush and holds it up as a friendly trade; the monkey's eyes turn into huge starry hearts and he slides down a hanging vine.",
                "end_state": "Monkey lands right in front of Brave Baby, staring happily at the banana.",
                "camera_motion": "Smooth downward tracking shot following the monkey sliding down the vine.",
                "audio_cue": "Slide whistle down the vine, happy monkey squeak.",
            },
            {
                "shot_number": 3,
                "start_state": "Exact continuation: monkey stands in front of Brave Baby holding the golden crown while eyeing the banana.",
                "action": "Brave Baby happily shares the banana; the touched monkey carefully places the golden crown back on Brave Baby's head, straightens it, and hugs Brave Baby's cheek.",
                "end_state": "Crown sits proudly on Brave Baby's head; monkey hugs him happily as lion and elephant smile.",
                "camera_motion": "Warm intimate close-up on the crown placement and hug.",
                "audio_cue": "Gentle heartwarming harp chime, happy monkey purr and giggle.",
            },
            {
                "shot_number": 4,
                "start_state": "Exact continuation: Brave Baby wearing his crown with monkey perched on his shoulder, lion and elephant beside them.",
                "action": "The monkey hops proudly onto the baby elephant's head as the scout of the group, saluting Brave Baby; the four friends march joyfully deeper into the sunlit jungle.",
                "end_state": "The four-friend parade (Brave Baby on lion, monkey on elephant) marches enthusiastically down the golden path.",
                "camera_motion": "Heroic side-tracking shot along the flower-lined jungle trail.",
                "audio_cue": "Upbeat playful adventure percussion and happy animal sounds.",
            },
            {
                "shot_number": 5,
                "start_state": "Exact continuation: the four friends march down the jungle trail.",
                "action": "They reach the edge of a sparkling canyon and stop suddenly in the final 3 seconds: the wooden rope bridge ahead is broken in half, and across the gap stands a shy, super-tall baby giraffe peeking through the treetops.",
                "end_state": "The four friends stand at the broken canyon bridge looking up at the shy tall giraffe across the gap.",
                "camera_motion": "Wide dramatic pull-back revealing the broken bridge and tall giraffe.",
                "audio_cue": "Wind through canyon, creaking rope bridge, curious baby gasp.",
            },
        ],
    },
    {
        "episode_number": 4,
        "title": "The Shy Giraffe's Bridge",
        "moral_theme": "Everyone has a special gift",
        "companion_name": "Gigi the Tall Giraffe",
        "bridge_from_prev": "Continues directly from Ep 3 Shot 5: broken canyon bridge with the shy giraffe across the gap.",
        "bridge_to_next": "A glowing rainbow feather floats down from the sky toward a sparkling crystal cave.",
        "shots": [
            {
                "shot_number": 1,
                "start_state": "Exact continuation from Ep 3: Brave Baby, lion, elephant, and monkey stand before the broken rope bridge looking across at the shy giraffe.",
                "action": "The tall giraffe tries to hide its super-long neck behind a tiny skinny tree, blushing comically; Brave Baby waves warmly with both hands calling the giraffe over.",
                "end_state": "Shy giraffe peeks out from behind the tiny tree with hopeful big eyes.",
                "camera_motion": "Smooth pan across the sunlit canyon gap to the blushing giraffe.",
                "audio_cue": "Soft breeze, cute shy giraffe hum, cheerful baby wave.",
            },
            {
                "shot_number": 2,
                "start_state": "Exact continuation: giraffe peeks out across the canyon; Brave Baby waves encouragingly.",
                "action": "Brave Baby points cheerfully to the giraffe's long neck and mimics a slide with his hands; the giraffe's eyes light up with a brilliant idea and she steps boldly to the canyon edge.",
                "end_state": "Giraffe stands proudly at the canyon edge ready to help.",
                "camera_motion": "Medium push-in showing the giraffe's growing confidence.",
                "audio_cue": "Lightbulb chime, happy baby cheer.",
            },
            {
                "shot_number": 3,
                "start_state": "Exact continuation: confident giraffe stands at the canyon edge.",
                "action": "The giraffe gracefully stretches her long neck all the way across the canyon gap like a living slide-bridge; Brave Baby giggles and slides safely across onto the grassy other side, followed by the monkey!",
                "end_state": "Brave Baby lands softly on the lush grass on the far side of the canyon, clapping joyfully.",
                "camera_motion": "Dynamic tracking shot gliding alongside Brave Baby sliding across.",
                "audio_cue": "Joyful whoosh slide sound, bright baby giggles and monkey cheers.",
            },
            {
                "shot_number": 4,
                "start_state": "Exact continuation: Brave Baby and monkey cheer on the far side while lion leaps across and elephant hops over safely.",
                "action": "Brave Baby hugs the tall giraffe's neck warmly; the giraffe beams with pride, nuzzles Brave Baby's golden crown, and joins the growing jungle team.",
                "end_state": "All five friends stand united on the sunny meadow side of the canyon.",
                "camera_motion": "Warm rising crane shot celebrating the five friends.",
                "audio_cue": "Heartwarming strings swell, happy giggles.",
            },
            {
                "shot_number": 5,
                "start_state": "Exact continuation: the five friends celebrate on the sunlit meadow.",
                "action": "In the final 3 seconds, a shimmering rainbow feather drifts down in slow motion right onto Brave Baby's nose; they look up to see a bright rainbow parrot fluttering excitedly toward a glowing crystal cave.",
                "end_state": "Brave Baby holds the glowing rainbow feather looking toward the fluttering parrot near the crystal cave.",
                "camera_motion": "Slow-motion follow of the floating rainbow feather then tilt to the cave.",
                "audio_cue": "Magical shimmer chime, playful parrot squawk echoing.",
            },
        ],
    },
    {
        "episode_number": 5,
        "title": "The Mix-Up Parrot",
        "moral_theme": "Listening carefully solves any puzzle",
        "companion_name": "Pip the Rainbow Parrot",
        "bridge_from_prev": "Continues directly from Ep 4 Shot 5: Brave Baby holding the rainbow feather looking at the parrot near the crystal cave.",
        "bridge_to_next": "Parrot leads them out to a sunny clearing where a giant baby turtle is stuck upside-down on its shell.",
        "shots": [
            {
                "shot_number": 1,
                "start_state": "Exact continuation from Ep 4: Brave Baby holds the rainbow feather as the colorful parrot flutters excitedly at the entrance of a sunlit vine arch.",
                "action": "The silly rainbow parrot tries to guide them but keeps spinning in circles and mixing up left and right comically, making the monkey and baby giggle.",
                "end_state": "Parrot lands dizzy on a mossy rock right in front of Brave Baby.",
                "camera_motion": "Playful tracking of the looping parrot landing near Brave Baby.",
                "audio_cue": "Funny fluttering wings, comical dizzy bird chirp, baby giggles.",
            },
            {
                "shot_number": 2,
                "start_state": "Exact continuation: dizzy rainbow parrot sits on a mossy rock in front of Brave Baby.",
                "action": "Brave Baby gently hands back the glowing rainbow feather and puts a finger to his lips softly to listen; the parrot calms down, takes a deep breath, and happily chirps a clear musical melody.",
                "end_state": "Calm smiling parrot perched happily on Brave Baby's outstretched arm.",
                "camera_motion": "Soft close-up on the heartwarming moment between baby and parrot.",
                "audio_cue": "Gentle flute-like bird melody, soft magical chime.",
            },
            {
                "shot_number": 3,
                "start_state": "Exact continuation: smiling parrot on Brave Baby's arm singing a clear tune.",
                "action": "The parrot flutters gently ahead leading Brave Baby, lion, elephant, monkey, and giraffe along a glowing trail of colorful jungle flowers that bloom as they pass.",
                "end_state": "The six friends walk joyfully down the blooming flower path.",
                "camera_motion": "Magical sweeping steadicam following the blooming flower trail.",
                "audio_cue": "Playful marimba and flute adventure music, chirping.",
            },
            {
                "shot_number": 4,
                "start_state": "Exact continuation: the six friends walk down the blooming flower path.",
                "action": "The parrot lands proudly on top of Brave Baby's golden crown like a royal feathered crest; Brave Baby laughs with delight as all the animals cheer.",
                "end_state": "Brave Baby with parrot perched on his crown smiling proudly with the whole team.",
                "camera_motion": "Joyful medium close-up pulling slightly back.",
                "audio_cue": "Cheerful parrot whistle, happy baby laughter.",
            },
            {
                "shot_number": 5,
                "start_state": "Exact continuation: Brave Baby with parrot on his crown leading the team out of the flower path.",
                "action": "In the final 3 seconds, the parrot points ahead into a sunlit glade where a giant adorable mossy turtle is stuck upside-down on its shiny shell, wiggling its tiny legs helplessly.",
                "end_state": "The team stares in comical concern at the upside-down giant turtle wiggling its legs.",
                "camera_motion": "Smooth reveal pan to the wiggling upside-down turtle.",
                "audio_cue": "Funny wobbling shell sound, cute turtle squeak.",
            },
        ],
    },
    {
        "episode_number": 6,
        "title": "The Turtle's Heavy Shell",
        "moral_theme": "Together we are unstoppable",
        "companion_name": "Toby the Giant Turtle",
        "bridge_from_prev": "Continues directly from Ep 5 Shot 5: giant turtle stuck upside-down in the sunlit glade.",
        "bridge_to_next": "Dark playful wind swirls colorful leaves as a sudden jungle leaf-storm begins.",
        "shots": [
            {
                "shot_number": 1,
                "start_state": "Exact continuation from Ep 5: upside-down giant turtle wiggles its legs in the glade as Brave Baby and his five animal friends approach.",
                "action": "The giant lion tries pushing the heavy shell alone and comically bounces backward into soft bushes; Brave Baby giggles and rallies everyone together.",
                "end_state": "Lion pops out of the bush with a flower on his nose; Brave Baby waves everyone into a huddle.",
                "camera_motion": "Comedic wide shot capturing the lion's gentle bounce.",
                "audio_cue": "Boing bounce sound, bush rustle, bright baby giggle.",
            },
            {
                "shot_number": 2,
                "start_state": "Exact continuation: Brave Baby rallies the lion, elephant, monkey, giraffe, and parrot around the upside-down turtle.",
                "action": "Brave Baby points cheerfully so every friend takes a spot around the shell—lion pushes, elephant lifts with trunk, giraffe pulls a vine, and Brave Baby pushes with all his tiny might.",
                "end_state": "All six friends strain together in a hilarious determined teamwork pose against the shell.",
                "camera_motion": "Dynamic low-angle orbit around the teamwork huddle.",
                "audio_cue": "Rhythmic playful heave-ho percussion, funny effort grunts.",
            },
            {
                "shot_number": 3,
                "start_state": "Exact continuation: all six friends push together against the turtle's shell.",
                "action": "With one big collective push and a cheer from Brave Baby, the giant turtle rolls cleanly upright with a joyful splash of sparkles and pops his happy wise head out smiling!",
                "end_state": "Giant turtle stands upright smiling warmly at the cheering friends.",
                "camera_motion": "Exciting follow of the rolling shell landing upright.",
                "audio_cue": "Whoosh-thump, magical sparkle chime, joyful cheers.",
            },
            {
                "shot_number": 4,
                "start_state": "Exact continuation: grateful giant turtle smiles at Brave Baby and friends.",
                "action": "The turtle happily reveals a glowing golden leaf-map etched on a smooth stone pointing toward the 'Valley of Light'; Brave Baby claps excitedly as the turtle joins the adventure.",
                "end_state": "All seven friends gather around the glowing stone map smiling.",
                "camera_motion": "Warm zoom-in on the glowing map and smiling faces.",
                "audio_cue": "Enchanting celesta bells, happy baby awe.",
            },
            {
                "shot_number": 5,
                "start_state": "Exact continuation: the seven friends look up from the glowing stone map.",
                "action": "In the final 3 seconds, a dramatic gust of golden wind sweeps through the treetops, lifting a swirling tornado of glowing autumn-colored jungle leaves across their path.",
                "end_state": "Swirling golden leaves fill the air as Brave Baby holds onto his crown bravely.",
                "camera_motion": "Dramatic rising wind-swept wide shot.",
                "audio_cue": "Swirling magical wind whoosh, rustling leaves.",
            },
        ],
    },
    {
        "episode_number": 7,
        "title": "The Storm of Golden Leaves",
        "moral_theme": "Never give up when the wind blows",
        "companion_name": "The Whole Team",
        "bridge_from_prev": "Continues directly from Ep 6 Shot 5: swirling golden leaf storm sweeps across the jungle trail.",
        "bridge_to_next": "The leaves clear to reveal a gigantic sleepy brown bear blocking the trail with a honey pot.",
        "shots": [
            {
                "shot_number": 1,
                "start_state": "Exact continuation from Ep 6: swirling golden leaves blow across the jungle trail as Brave Baby holds his crown tight.",
                "action": "The playful wind lifts the tiny monkey off his feet, but the tall giraffe gently catches him with her neck while the giant turtle shields Brave Baby under his sturdy mossy shell.",
                "end_state": "Friends huddle safely together behind the giant turtle and lion as leaves swirl around.",
                "camera_motion": "Dynamic handheld-style cinematic sweep through flying leaves.",
                "audio_cue": "Whooshing wind, playful monkey yelp, reassuring lion hum.",
            },
            {
                "shot_number": 2,
                "start_state": "Exact continuation: friends huddled safely behind the turtle as golden leaves whirl.",
                "action": "Brave Baby refuses to hide—he steps out smiling, holds up his glowing golden crown, and turns the wind into a game, catching swirling golden leaves and laughing.",
                "end_state": "Brave Baby stands bravely giggling with golden leaves dancing in a halo around him.",
                "camera_motion": "Heroic slow-motion push-in on Brave Baby smiling in the swirling leaves.",
                "audio_cue": "Uplifting magical strings, bright fearless baby laughter.",
            },
            {
                "shot_number": 3,
                "start_state": "Exact continuation: golden leaves dance around laughing Brave Baby.",
                "action": "Inspired by Brave Baby's joy, the elephant blows a playful puff of air, the parrot swirls colorful petals, and the whole team dances through the leaf storm together.",
                "end_state": "The wind calms into a gentle shower of shimmering golden leaves falling peacefully.",
                "camera_motion": "Joyful sweeping arc around the dancing animal team.",
                "audio_cue": "Joyful playful flute melody, soft rustling golden leaves.",
            },
            {
                "shot_number": 4,
                "start_state": "Exact continuation: gentle golden leaves settle onto the sunlit jungle path.",
                "action": "Sunbeams burst brightly through the clearing canopy; Brave Baby shakes a leaf off his nose and giggles as the lion gives him a proud nuzzle.",
                "end_state": "The whole team stands refreshed on the bright sunlit trail ahead.",
                "camera_motion": "Warm pull-back revealing the bright cleared path.",
                "audio_cue": "Warm sunbeam chime, happy giggles.",
            },
            {
                "shot_number": 5,
                "start_state": "Exact continuation: the seven friends look down the newly cleared trail.",
                "action": "In the final 3 seconds, the path ahead is completely blocked by a gigantic, fluffy, snoring brown bear fast asleep on his back hugging a glowing wooden honey pot.",
                "end_state": "The giant snoring bear blocks the trail while Brave Baby and friends stare in comical awe.",
                "camera_motion": "Slow comedic push-in toward the huge snoring bear.",
                "audio_cue": "Deep funny comical bear snore rattling nearby leaves.",
            },
        ],
    },
    {
        "episode_number": 8,
        "title": "The Sleepy Honey Bear",
        "moral_theme": "Generosity opens every path",
        "companion_name": "Barnaby the Giant Bear",
        "bridge_from_prev": "Continues directly from Ep 7 Shot 5: gigantic snoring bear blocking the trail with his honey pot.",
        "bridge_to_next": "Bear parts the bushes to reveal a glittering starry stream leading into the Valley of Light.",
        "shots": [
            {
                "shot_number": 1,
                "start_state": "Exact continuation from Ep 7: giant fluffy brown bear snores loudly across the jungle trail hugging a honey pot.",
                "action": "The tiny monkey tiptoes up to tickle the bear's giant paw; the bear lets out a massive comical sneeze that blows a dandelion cloud everywhere, then rolls right back to sleep.",
                "end_state": "Dandelion fluff floats over the giggling baby and startled monkey.",
                "camera_motion": "Comedic medium shot capturing the giant sneeze.",
                "audio_cue": "Comical huge bear sneeze, dandelion whoosh, baby giggles.",
            },
            {
                "shot_number": 2,
                "start_state": "Exact continuation: dandelion fluff settles around Brave Baby and the sleeping bear.",
                "action": "Brave Baby notices the bear's honey pot is empty! With a kind smile, Brave Baby taps the elephant and parrot, who happily gather fresh glowing jungle berries and golden honey-flowers.",
                "end_state": "Brave Baby holds a brimming basket of glowing berries and sweet golden honey-blossoms.",
                "camera_motion": "Warm quick-paced tracking of the friends gathering treats.",
                "audio_cue": "Playful pizzicato strings, cheerful bird chirps.",
            },
            {
                "shot_number": 3,
                "start_state": "Exact continuation: Brave Baby holds the sweet glowing treats near the sleeping bear's nose.",
                "action": "A delicious golden aroma swirls up to the bear's twitching nose; his eyes pop wide open with pure joy, he sits up grinning warmly, and shares the berries with Brave Baby.",
                "end_state": "Giant bear smiles happily eating glowing berries alongside giggling Brave Baby.",
                "camera_motion": "Smooth close-up following the golden scent trail to the bear's smiling face.",
                "audio_cue": "Happy sniff, magical chime, warm friendly bear chuckle.",
            },
            {
                "shot_number": 4,
                "start_state": "Exact continuation: happy giant bear sits smiling with Brave Baby and friends.",
                "action": "The grateful bear gives Brave Baby a gentle giant bear-hug and happily stands up to join the team as their strongest protector.",
                "end_state": "The giant bear stands proudly behind Brave Baby and the seven friends.",
                "camera_motion": "Warm low-angle hero shot of the giant friendly bear.",
                "audio_cue": "Warm brass and strings swell, joyful baby giggle.",
            },
            {
                "shot_number": 5,
                "start_state": "Exact continuation: giant bear stands with the team on the trail.",
                "action": "In the final 3 seconds, the bear gently parts two huge flowering bushes to reveal a breathtaking sparkling stream filled with floating golden starlight leading to the Valley of Light!",
                "end_state": "The friends gaze in wonder at the glowing starry stream ahead.",
                "camera_motion": "Breathtaking reveal push-through the parted bushes.",
                "audio_cue": "Shimmering magical harp glissando, awestruck baby 'oooh'.",
            },
        ],
    },
    {
        "episode_number": 9,
        "title": "The Stream of Fallen Stars",
        "moral_theme": "Helping each other makes magic happen",
        "companion_name": "The Full Jungle Team",
        "bridge_from_prev": "Continues directly from Ep 8 Shot 5: the friends gazing at the glowing starry stream.",
        "bridge_to_next": "The glowing stars rise into the sky and light up Brave Baby's golden crown, calling the whole jungle!",
        "shots": [
            {
                "shot_number": 1,
                "start_state": "Exact continuation from Ep 8: Brave Baby and all seven animal friends stand beside the shimmering stream of floating golden stars.",
                "action": "Tiny glowing star-sprites bob in the water trying to float back up into the sky; Brave Baby kneels by the bank and gently scoops one up in his tiny hands with wonder.",
                "end_state": "A warm glowing golden star floats happily right above Brave Baby's tiny palms.",
                "camera_motion": "Magical close-up on the glowing star reflecting in Brave Baby's big brown eyes.",
                "audio_cue": "Delicate twinkling star chimes, soft baby awe.",
            },
            {
                "shot_number": 2,
                "start_state": "Exact continuation: glowing star hovers over Brave Baby's hands by the stream.",
                "action": "Brave Baby giggles and gently tosses the star upward; it zooms into the sky with a sparkling trail! Seeing how to help, the elephant sprays stars skyward and the bear and giraffe lift more stars up.",
                "end_state": "Dozens of glowing golden stars swirl upward above the laughing animal team.",
                "camera_motion": "Sweeping upward crane shot following the rising stars.",
                "audio_cue": "Sparkling ascending chime arpeggios, joyful giggles.",
            },
            {
                "shot_number": 3,
                "start_state": "Exact continuation: golden stars swirl upward over the valley.",
                "action": "The monkey swings from vines tossing stars, the parrot carries a ribbon of starlight, and Brave Baby rides on the lion's back waving his hands as a rainbow aurora lights up the jungle valley.",
                "end_state": "The entire Valley of Light glows with warm golden stars and soft rainbow aurora.",
                "camera_motion": "Epic wide sweeping Pixar shot across the illuminated valley.",
                "audio_cue": "Sweeping Disney-style orchestral swell, twinkling chimes.",
            },
            {
                "shot_number": 4,
                "start_state": "Exact continuation: rainbow aurora and golden stars illuminate the Valley of Light.",
                "action": "A beam of warm golden starlight gently touches Brave Baby's tiny golden crown, making it sparkle brightly as every animal bows playfully in delight.",
                "end_state": "Brave Baby's crown shines with soft magical golden light as he beams happily.",
                "camera_motion": "Heroic close-up push-in on Brave Baby's sparkling crown and smile.",
                "audio_cue": "Magical golden chord, warm joyful baby laugh.",
            },
            {
                "shot_number": 5,
                "start_state": "Exact continuation: Brave Baby's sparkling golden crown lights up the valley.",
                "action": "In the final 3 seconds, the golden beacon sends rings of shimmering light across the treetops, and dozens of cute jungle animals from every corner begin running toward the clearing for a grand celebration!",
                "end_state": "Glowing meadow fills with arriving smiling jungle animals cheering toward Brave Baby.",
                "camera_motion": "Grand rising aerial shot revealing the gathering jungle parade.",
                "audio_cue": "Festive jungle drums starting up, joyful animal cheers.",
            },
        ],
    },
    {
        "episode_number": 10,
        "title": "The Little King's Grand Parade",
        "moral_theme": "Friendship is the greatest treasure of all",
        "companion_name": "The Entire Jungle Kingdom",
        "bridge_from_prev": "Continues directly from Ep 9 Shot 5: the entire jungle gathering in the glowing Valley of Light.",
        "bridge_to_next": "Season 1 Finale — a single shimmering snowflake drifts past Brave Baby's crown, teasing Season 2: Kingdom of Ice!",
        "shots": [
            {
                "shot_number": 1,
                "start_state": "Exact continuation from Ep 9: the glowing Valley of Light is filled with cheering jungle animals welcoming Brave Baby and his seven best friends.",
                "action": "A grand royal parade begins! Brave Baby rides proudly atop the smiling giant golden lion, waving happily as flowers and golden petals rain down around them.",
                "end_state": "Brave Baby waves from the lion's back at the head of the festive jungle parade.",
                "camera_motion": "Cinematic frontal tracking shot gliding ahead of the joyful parade.",
                "audio_cue": "Festive joyful Pixar parade orchestra, cheers and baby giggles.",
            },
            {
                "shot_number": 2,
                "start_state": "Exact continuation: festive jungle parade led by Brave Baby on the lion.",
                "action": "Right behind them, the baby elephant sprays a sparkling rainbow arch, the cheeky monkey juggles bananas on the giant bear's shoulders, and the giraffe and turtle march proudly.",
                "end_state": "All seven animal companions celebrate together in hilarious harmony under the rainbow arch.",
                "camera_motion": "Wide sweeping pan showcasing every companion from Episodes 1-9.",
                "audio_cue": "Playful brass fanfare, elephant trumpet, monkey giggles.",
            },
            {
                "shot_number": 3,
                "start_state": "Exact continuation: the animal friends celebrate under the rainbow arch.",
                "action": "The parade reaches a sunlit flower hill; the lion kneels gently so Brave Baby hops off and gives a big warm group hug to the lion, elephant, bear, monkey, giraffe, parrot, and turtle.",
                "end_state": "Heartwarming giant group hug with Brave Baby giggling right in the center.",
                "camera_motion": "Warm slow circular dolly around the giant group hug.",
                "audio_cue": "Emotional heartwarming strings swell, happy giggles.",
            },
            {
                "shot_number": 4,
                "start_state": "Exact continuation: heartwarming group hug on the flower hill.",
                "action": "The giant bear and lion lift Brave Baby high into the golden sunlight while the rainbow parrot circles overhead and colorful butterflies burst into the sky in a Pixar movie finale.",
                "end_state": "Brave Baby laughs triumphantly high in the air framed by golden sunbeams and butterflies.",
                "camera_motion": "Epic rising crane shot with golden lens flare.",
                "audio_cue": "Grand triumphant orchestral finale chord, joyful baby laugh.",
            },
            {
                "shot_number": 5,
                "start_state": "Exact continuation: Brave Baby smiles warmly at the camera as golden butterflies flutter around him.",
                "action": "Brave Baby waves goodbye to the viewer with a big adorable wink and giggle; in the final 3 seconds, a single sparkling blue magical snowflake drifts down past his golden crown, hinting at Season 2!",
                "end_state": "Brave Baby gazes in delighted wonder at the glowing blue snowflake floating in front of his nose.",
                "camera_motion": "Gentle intimate close-up pulling softly back as the snowflake glimmers.",
                "audio_cue": "Warm gentle music fade, magical crystalline snowflake chime.",
            },
        ],
    },
]


def build_flow_prompt(shot: Dict[str, Any]) -> str:
    return (
        f"3D Pixar Disney animated movie scene. {BABY_LOCK}. "
        f"CONTINUITY START: {shot['start_state']} "
        f"ACTION: {shot['action']} "
        f"END FRAME: {shot['end_state']} "
        f"CAMERA: {shot['camera_motion']} "
        f"LIGHTING: {LIGHTING_LOCK} "
        f"AUDIO: {shot['audio_cue']}"
    )


def seed_season_1_series() -> Dict[str, Any]:
    """Create Season 1 (10 Episodes x 5 Shots = 50 shots) in SQLite and export all 10 Daily Flow Packs."""
    series_id = "series_brave_baby_s1"
    now = utc_now()
    world_bible = {
        "series_title": "Brave Baby: King of the Jungle",
        "season": 1,
        "main_character_id": "char_brave_baby",
        "main_character_ref": str(CHARACTERS_DIR / "brave_baby_apose.jpg"),
        "lighting_lock": LIGHTING_LOCK,
        "format": "10 Episodes x 40s (5 x 8s Veo 3.1 Lite clips/day = 50 free daily Flow credits) -> 6m 40s Long-Form Movie",
    }

    with get_db() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO series (id, title, season_number, main_character_id, world_bible_json, status, created_at, updated_at)
            VALUES (?, ?, 1, 'char_brave_baby', ?, 'active', ?, ?)
            """,
            (series_id, world_bible["series_title"], json.dumps(world_bible), now, now),
        )

    exported_packs: List[str] = []

    for ep in SEASON_1_EPISODES:
        ep_num = ep["episode_number"]
        ep_id = f"ep_{ep_num:02d}"
        film_id = f"film_s1_ep{ep_num:02d}"
        scene_id = f"scene_s1_ep{ep_num:02d}"
        ep_dir = SCENES_DIR / f"s1_ep{ep_num:02d}"
        ep_dir.mkdir(parents=True, exist_ok=True)
        pack_md = DAILY_PACKS_DIR / f"ep{ep_num:02d}_flow_pack.md"
        pack_json = DAILY_PACKS_DIR / f"ep{ep_num:02d}_flow_pack.json"

        with get_db() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO films (id, title, project_bible_json, screenplay, budget_usd, aspect_ratio, status, created_at, updated_at)
                VALUES (?, ?, ?, ?, 0.0, '9:16', 'planned', ?, ?)
                """,
                (
                    film_id,
                    f"S1E{ep_num:02d}: {ep['title']}",
                    json.dumps(world_bible),
                    f"Moral: {ep['moral_theme']}\nBridge From: {ep['bridge_from_prev']}\nBridge To: {ep['bridge_to_next']}",
                    now,
                    now,
                ),
            )
            conn.execute(
                """
                INSERT OR REPLACE INTO scenes (id, film_id, scene_number, title, description, budget_usd, status, manifest_path, created_at, updated_at)
                VALUES (?, ?, 1, ?, ?, 0.0, 'planned', ?, ?, ?)
                """,
                (scene_id, film_id, ep["title"], ep["moral_theme"], str(pack_json), now, now),
            )
            conn.execute(
                """
                INSERT OR REPLACE INTO episodes (
                    id, series_id, film_id, episode_number, title, moral_theme, companion_name,
                    bridge_from_prev, bridge_to_next, daily_pack_path, status, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'planned', ?, ?)
                """,
                (
                    ep_id,
                    series_id,
                    film_id,
                    ep_num,
                    ep["title"],
                    ep["moral_theme"],
                    ep["companion_name"],
                    ep["bridge_from_prev"],
                    ep["bridge_to_next"],
                    str(pack_md),
                    now,
                    now,
                ),
            )

        md_lines = [
            f"# Sezoni 1 — Episodi {ep_num:02d}: {ep['title']}",
            "",
            f"* **Mesazhi:** {ep['moral_theme']}",
            f"* **Shoku i Episodit:** {ep['companion_name']}",
            f"* **Lidhja nga Episodi i Mëparshëm:** {ep['bridge_from_prev']}",
            f"* **Ura drejt Episodit tjetër:** {ep['bridge_to_next']}",
            f"* **Cilësimet në Google Flow:** `Video → Ingredients → Veo 3.1 - Lite → 9:16 → x1` (5 × 10 = **50 kredite falas ditore**)",
            f"* **Dosja e klipeve:** `{ep_dir}` (`shot1.mp4` ... `shot5.mp4`)",
            "",
            "---",
            "",
        ]

        json_shots = []
        for sh in ep["shots"]:
            snum = sh["shot_number"]
            shot_id = f"shot_s1_ep{ep_num:02d}_{snum:02d}"
            full_prompt = build_flow_prompt(sh)

            if snum == 1 and ep_num == 1:
                ing_note = "`brave_baby_apose.jpg`"
            elif snum == 1 and ep_num > 1:
                ing_note = f"`brave_baby_apose.jpg` + `s1_ep{ep_num-1:02d}/shot5_last_frame.jpg` *(nga Episodi {ep_num-1:02d}!)*"
            else:
                ing_note = f"`brave_baby_apose.jpg` + `s1_ep{ep_num:02d}/shot{snum-1}_last_frame.jpg`"

            with get_db() as conn:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO shots (
                        id, scene_id, film_id, shot_number, prompt, character_ids_json,
                        provider, resolution, duration_sec, aspect_ratio, reference_images_json,
                        enable_audio, estimated_cost_usd, status,
                        start_state, end_state, camera_motion, lighting_lock, audio_cue,
                        created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, 'google_flow_veo31_free', '720p', 8, '9:16', ?, 1, 0.0, 'planned', ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        shot_id,
                        scene_id,
                        film_id,
                        snum,
                        full_prompt,
                        json.dumps(["char_brave_baby"]),
                        json.dumps([str(CHARACTERS_DIR / "brave_baby_apose.jpg")]),
                        sh["start_state"],
                        sh["end_state"],
                        sh["camera_motion"],
                        LIGHTING_LOCK,
                        sh["audio_cue"],
                        now,
                        now,
                    ),
                )

            md_lines.extend(
                [
                    f"## Shot {snum} (8 sekonda — 10 kredite)",
                    f"* **Ingredients:** {ing_note}",
                    f"* **Start:** {sh['start_state']}",
                    f"* **End:** {sh['end_state']}",
                    "",
                    "**Prompt (Copy-Paste në Google Flow):**",
                    "```text",
                    full_prompt,
                    "```",
                    "",
                ]
            )
            json_shots.append({**sh, "shot_id": shot_id, "ingredients_hint": ing_note, "flow_prompt": full_prompt})

        md_lines.extend(
            [
                "---",
                "## Pas shkarkimit të çdo klipi:",
                f"1. Nxirr kornizën e fundit për Shot-in pasardhës: `extract_last_frame.bat` (ose `python services/flow_packager.py last-frame --episode {ep_num} --shot N`)",
                f"2. Pasi mbarojnë 5 klipet, monto Short-in 40s: `python services/flow_packager.py assemble-episode --episode {ep_num}`",
            ]
        )
        pack_md.write_text("\n".join(md_lines), encoding="utf-8")
        pack_json.write_text(
            json.dumps(
                {
                    "series_id": series_id,
                    "episode_number": ep_num,
                    "title": ep["title"],
                    "moral_theme": ep["moral_theme"],
                    "companion_name": ep["companion_name"],
                    "bridge_from_prev": ep["bridge_from_prev"],
                    "bridge_to_next": ep["bridge_to_next"],
                    "shots": json_shots,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        exported_packs.append(str(pack_md))

    return {
        "series_id": series_id,
        "episodes_created": len(SEASON_1_EPISODES),
        "total_shots": len(SEASON_1_EPISODES) * 5,
        "daily_packs": exported_packs,
    }


def list_series_episodes(series_id: str = "series_brave_baby_s1") -> List[Dict[str, Any]]:
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM episodes WHERE series_id = ? ORDER BY episode_number ASC",
            (series_id,),
        ).fetchall()
    return [dict(r) for r in rows]


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from database import init_db
    init_db()
    res = seed_season_1_series()
    print(f"Seeded {res['episodes_created']} episodes ({res['total_shots']} shots) -> {DAILY_PACKS_DIR}")

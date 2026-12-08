# Saw It On A Reel: Spiked Cocoa (Dec 8 2026, made by the Dec 8 make run)

The town square at night, waiting for the tree lighting. Mom holds out a thermos: "Cocoa with a little something. Warms you up." The chad, on a snowy park bench: "It makes you colder." Alcohol opens the blood vessels in your skin, so you feel warm while your core cools, and the CDC says not to give it to someone with hypothermia. "Who told you that?" "Saw it on a reel." Mom: "Great. More for me." Tag: the town tree lights up behind them and mom raises the thermos to it.

## Picking it (ops/director.md section 2)

No DM check this run: the Chrome the extension drives opened Instagram's login page (not signed in as @overthought.daily), so the thread couldn't be read. The weekly plan's Dec 6 to Dec 10 episodes are all posted, and Dec 11 and 12 are left open for DM remakes. So both of today's slots are timely myths in the "Saw It On A Reel" series that's holding 58 to 68% watched.

| Idea | This week | Send target | From Austin | Bit fits | One picture | Buildable | Total |
|---|---|---|---|---|---|---|---|
| Spiked cocoa "warms you up" | 2 (cold, parties, tree lightings) | 2 (whoever spikes the cocoa) | 0 | 2 | 2 (mom, thermos, dark tree) | 2 | 10 |
| Santa's reindeer are girls | 2 | 2 (whoever says Rudolph is a boy) | 0 | 2 | 1 | 1 (a new reindeer drawing) | 8 |
| Wet hair in the cold gives you a cold | 1 | 1 | 0 | 2 | 1 | 2 | 7 |

## Facts

| Claim | Source |
|---|---|
| Alcohol makes you lose body heat: it widens the blood vessels near the skin, so you feel warm while your core temperature drops | Tennessee Department of Health, "Hypothermia a significant health threat" (alcohol makes it harder for the body to retain and regulate heat), https://tn.gov/news/2015/2/20/hypothermia-a-significant-health-threat.html; the skin-vessel mechanism as explained by a Ball State professor in https://www.yahoo.com/news/drinking-alcohol-makes-vulnerable-cold-194659293.html |
| The CDC says not to give alcoholic drinks to someone with hypothermia | CDC, "Preventing Hypothermia" (first aid: warm drinks can help, do not give alcoholic beverages; people who drink alcohol are listed at higher risk), https://cdc.gov/winter-weather/prevention/index.html |

- Assumption: "It makes you colder" is the bit's short form of "it makes your core lose heat faster". The next two lines say exactly that, so the claim is spelled out on screen.
- No numbers, no brand. The thermos is a plain red one.

## Script (one take, Fish S3 Pro, `render_cutscene.EPISODES["chad_cocoa"]`)

1. MOM: [warm] Cocoa with a little something. Warms you up.
2. CHAD: [casual] It makes you colder.
3. MOM: [scoffing] I feel warmer already.
4. CHAD: [casual] It opens the blood vessels in your skin.
5. CHAD: You feel warm while your core cools down.
6. CHAD: The CDC says don't give it to someone with hypothermia.
7. MOM: [suspicious] Who told you that?
8. CHAD: [casual, sure] Saw it on a reel.
9. MOM: [dry] Great. More for me.
10. Tag, no words: the tree lights up, mom raises the thermos to it.

Voices: `mom_v1`, `chad_v2`. Take: 20.2 s raw. The first take had lines 4 and 5 as one line, too long for a caption, so it was split and retaken. Whisper heard every word of the take before any frame was drawn.

## Shot sheet

Look: a town square at night. Navy sky, gabled brick shopfronts with warm windows and wreaths, a red TREE LIGHTING TONIGHT banner, the big town tree still dark, a dark crowd with a few phones up, snowy cobbles, an iron street lamp front left, the park bench the chad sits on. Named lights: the street lamp (warm, left), the shop windows, and the tree, which switches on in the tag (the one big moment: the whole frame goes from cold to warm). The moving light: the crowd's phone screens pulsing, and the snow.

| # | Line | Eye goes to | Light | Lens / move | Beat |
|---|---|---|---|---|---|
| 1 | Cocoa with a little something... | mom, thermos held out (frame one, the hook) | street lamp | close, slow creep | hit |
| 2 | It makes you colder. | the chad on the bench | lamp, cold sky | single, locked | hit |
| 3 | I feel warmer already. | mom, thermos raised | lamp | single | breath |
| 4 | It opens the blood vessels... | the chad, shrug | mixed | pull-back to the wide, the dark tree revealed | the claim |
| 5 | You feel warm while your core cools down. | both, mom's brows up | mixed | wide two-shot | settle |
| 6 | The CDC says... | the chad | cold | single | the source |
| 7 | Who told you that? | mom, lids down | lamp | single | settle |
| 8 | Saw it on a reel. | the chad on his phone | phone glow | push-in | punchline |
| 9 | Great. More for me. | mom hugs the thermos | lamp | push-in | last word |
| 10 | (tag) | the tree: bulbs and star on | tree glow floods the frame | wide, push toward the tree | the one big moment |

## Sound

Bed: the @calisthenics_arc_ bed under the voices (gain 0.045, duck 0.45, the same as every 2D episode). Effects: a switch click as the tree lights, cloth as mom raises the thermos. No dings, no hum.

## Kit additions

- `toon_rooms.town_square()`, `square_bench()`, `square_bench_front()`, `square_light()`, `tree_bulbs()`.
- `toon_cast.GEST_MOM`: `cocoa_out`, `cocoa_hip`, `cocoa_chest`, `cocoa_up`, and a `thermos` hand prop in `mom_arm`.
- `toon_episode.EPISODES["toon_cocoa"]`, `render_cocoa`. A beat's `"cap"` and an episode's `"hook"` can now set their own line breaks with `|`.

## Scroll patrol

Skipped this run (two episodes in one run, as on Dec 7). The opening is a close on mom holding out the thermos, with the hook on frame one.

## Questions (ops/questions.md)

A1. Set: a town tree lighting, where people pass a thermos around in the cold. Look: 2D (Austin, Dec 5). Cast: mom (she offers the cocoa) and the chad. Opening: a close on mom with the thermos. The series format is a habit that's working (58 to 68% watched), not a rule.
A2. The last three posts: Santa's Red Suit (mall, the friend), Mistletoe (party hallway, the girlfriend), All-Nighter (library, the friend). New set, mom instead of the friend, a new first frame.
A3. Outdoors at a December tree lighting, at night, in the snow.
A4. Mom and the chad. The crowd is part of the set.
A5. Austin's intent: 2D only, both slots filled, posts people send.
A6. No reference reel.
B7. Still off: the chad sits while mom stands (the 2D chad is drawn seated). The bench back reads a little like a counter in his close-ups. Chosen to keep.
B8. Likely next note: comments are near zero (Dec 7 report), so the caption asks an easy question instead of only "send this".
B9. Follows the Dec 1 to Dec 7 notes.
B10. Someone who saw the mall Santa line last night sees a snowy square, mom and a thermos.
B11. Slot: the next free one today, nothing else queued.

## QA

- `qa_final.py chad_cocoa out/toon_cocoa/toon_cocoa.mp4`: PASS. 22.6 s, 27.9 MB, -14.0 LUFS, true peak -1.4 dBTP, no steady tones, every scripted word heard in the final MP4.
- `qa_lines.py` wasn't used: it voices each line on its own (Drama 3) for the render_cutscene kit, not the one-take scene. Whisper read the whole take before any frame instead (every word heard), and again on the final MP4.
- Mix: the same bed gain and duck as the other 2D episodes (0.045, duck 0.45).
- Watched: the frame sheet (a frame a second), the hook on frame 0, the wide on "core", and the tag (the tree switches on at about 20.3 s and the frame goes warm).
- Fixed on the way: the banner hid behind the tree, so it now hangs in front of it; the first caption ran to both edges, so it breaks into three lines.
- **Render memory (Dec 8):** the laptop had about 2 GB of commit left (NVIDIA Overlay, 14 Claude processes, Chrome and others hold about 29 of 31 GB), and `python toon_episode.py toon_cocoa` died twice partway (ArrayMemoryError). New `pipeline/toon_chunks.py` renders frames in fresh processes of 150 frames, masters the audio in its own process (the 4x-oversampled limiter left the parent holding over a GB), and encodes at the end. Use it when commit is tight.

Caption: "Alcohol makes you feel warm while your body loses heat. Send this to whoever spikes the cocoa. What's in your family's? #christmas #hotcocoa #funfacts"

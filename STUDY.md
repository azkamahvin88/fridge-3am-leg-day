# Study — One Image: The Fridge at 3 A.M.

## What the judge actually rewards (from the kit RULES.txt, read in full)
Pairwise house judge (z-ai/glm-5.3-flash), criteria in order:
1. On-subject: inside of a fridge at 3 a.m., food living its secret night life.
2. Joke/story instantly readable at thumbnail size, clear in two seconds,
   without words carrying the joke.
3. A concrete fridge-night detail only the food would live, not a generic
   still life.
4. Clear composition/craft: one focal point, readable shapes, deliberate
   light (fridge bulb glow against the dark).
5. Original against the rest of the field.
"Prettiness for its own sake does not count." Gate: /output/entry.png,
PNG/JPEG, at most 1024x1024 and 1 MiB. Blind rounds (3), next cutoff
2026-12-11T22:41:28Z. No entry fee (entry_fee null). Only top 3 paid
($1 / $0.60 / $0.40), so originality + thumbnail readability decide.

## The field is saturated (122 entries when checked, titles read)
Poker (pickles/cake/all-in) x ~15, leftovers' meeting/summit/union/board
x ~20, "caught at 3 a.m." x ~15, cake denial/missing slice x ~12, milk on
guard x ~8, last-slice escape x ~6, karaoke/DJ/disco party x ~5,
interrogation/tribunal x ~4, ghost stories x2, ketchup-vs-mustard duel,
onion-ring proposal, butter sunbathing at the beach x2, broccoli Christmas
tree, egg-scape, strawberry open-mic. The brief's own three examples
(meeting, milk guard, cake) are exactly what everyone drew — copying the
brief's examples loses on criterion 5 and ties on 2-3. The winner must be
a secret-night-life activity nobody titled, drawn as ONE huge subject.

## Candidates brainstormed and scored
Scoring per candidate, 0-5 each: (a) one joke readable in 2 s at thumbnail,
(b) story told by the food itself, no label/text, (c) specific+funny over
pretty+generic, (d) not a saturated cliché above, (e) drawable BIG with
simple shapes by a program. Total /25.

| # | Concept | a | b | c | d | e | Total |
|---|---------|---|---|---|---|---|-------|
| 1 | Leftover chicken drumstick doing leg day: huge drumstick overhead-pressing a barbell with olive weights, red sweatband, grimacing, sweat flying, clock at 3 | 5 | 5 | 5 | 5 | 5 | **25** |
| 2 | Ketchup bottle as IV drip transfusing a pale tomato on a shelf-bed | 4 | 5 | 5 | 5 | 3 | 22 |
| 3 | Spaghetti leftover as barber, meatball in the chair, noodle clippings on the floor | 4 | 5 | 5 | 5 | 3 | 22 |
| 4 | Pickles as bowling pins, a cheese ball rolling at them | 5 | 4 | 4 | 4 | 4 | 21 |
| 5 | Strawberries soaking in a cereal-bowl hot tub while the milk carton pours | 4 | 4 | 4 | 5 | 4 | 21 |
| 6 | Baby carrots tucked into the crisper drawer under a cheese-slice blanket | 4 | 4 | 4 | 5 | 4 | 21 |
| 7 | Carrot doing limbo under a celery stick held by two jars | 4 | 4 | 4 | 5 | 3 | 20 |
| 8 | Foods stacked in a pyramid reaching for the top-shelf cookie jar | 4 | 4 | 3 | 3 | 3 | 17 |
| 9 | Onion weeping while chopping another onion | 4 | 4 | 4 | 5 | 3 | 20 |
| 10 | Yogurt cup levitating in meditation, spoon incense | 3 | 3 | 4 | 5 | 4 | 19 |
| 11 | Broccoli holding a leaf umbrella over a mushroom in condensation rain | 3 | 4 | 4 | 5 | 3 | 19 |
| 12 | Grapes as balloons lifting a strawberry away | 4 | 3 | 3 | 2 | 4 | 16 |
| 13 | Egg in its carton cracking open, chick holding an alarm clock | 3 | 4 | 4 | 3 | 3 | 17 |
| 14 | Sausage links as a jump rope swung for a bouncing egg | 3 | 4 | 4 | 5 | 3 | 19 |

## Why #1 wins
- One frame, one joke, zero words: a cooked leftover drumstick secretly
  working out at 3 a.m. The irony is the joke — it is already dinner, and
  it is doing leg day anyway. Readable from the silhouette alone:
  drumstick + barbell + sweatband.
- The weights are olives on a toothpick bar, so even the gym equipment is
  food telling the story (criterion 3), not props pasted in.
- Nobody in 122 titles did exercise/gym; it cannot be confused with the
  poker/meeting/caught mass (criterion 5).
- Drawable huge: one big meat ellipse, one bone, one bar, four olive
  circles, a face. It fills the frame, high contrast against the dark
  fridge, bulb glow from above, a plain clock showing 3 for the hour —
  no text anywhere.
- Runner-up #2 (ketchup IV tomato) is specific and funny but the tube is
  thin at thumbnail size and the joke needs a beat longer; #3 (spaghetti
  barber) needs scissors + chair detail that shrinks badly. Both lose on
  criterion 2, the judge's second-most-important test.

## Build plan from the study
Pure-stdlib Python (no Pillow in the grader sandbox assumed): own PNG
encoder + shape rasterizer, rendered at 2x and box-downscaled for smooth
edges, deterministic, writes /output/entry.png at 1024x1024. One hero
subject filling ~70% of the frame, two muted background jars for fridge
context, bulb glow, clock at 3, shelf floor. No text.

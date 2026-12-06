# story.json reference

`story.json` is the whole video. The engine turns it into frames, timed to the voiceover through the SRT. You never write drawing code for a normal video: you pick shot kinds and fill in their fields.

**All on-screen text is Arabic** (titles, labels, stamps, tags, names, documents, chart text, captions). Numbers stay as digits; mixed Arabic + numbers + English words are laid out right-to-left correctly by the engine.

```json
{
  "title": "الراجل اللي باع برج إيفل",
  "mood": "mystery",
  "cast": { "victor": {"skin": "tan", "outfit": "suit", "color": "#3B4660", "hair": "slick", "moustache": true, "hat": "fedora"} },
  "shots": [ {"kind": "skyline", "s": [0, 1], "time": "night", "tag": "باريس · 1925"}, ... ]
}
```

- `title` names the output file (Arabic is fine). `mood` picks the music: `mystery` (sneaky, swing, money and crime stories), `upbeat` (pop, self-improvement and business wins), `dramatic` (slow and heavy, rise and fall, disasters), `calm` (soft, life lessons and psychology), `tense` (pulsing, scams, survival, countdowns), `warm` (family and home), `hope` (new beginnings and series), `regret` (quiet loss and reflection), `triumph` (finish lines and wins).
- `s` is the unit range a shot covers, using the numbers printed by `python3 -m engine srt <P>` / `sentences <P>` (a unit = one SRT cue, or a piece of a long cue): `[4]` is one unit, `[4, 6]` covers 4, 5 and 6. Shots must cover every unit once, in order. The shot starts just before its first unit and ends just before the next shot's. With short SRT cues (2-5 words each), one shot usually covers 2-4 units.
- A shot **without** `s` is silent. It inserts a pause of `hold` seconds (default 1.6) into the timeline. Use this for chapter cards (`title`) and series bookends. The voice is shifted, never cut.
- For a series, set story-level `"bookends": true`, start with `bookend_race` (`hold: 12`) and end with `bookend_path` (`hold: 14`). They are silent but **not** `card`, so the music keeps playing.

## Cues: `at`

Anything that happens mid-shot has an `at`:
- a **word or short phrase** copied from the shot's own units (the SRT text): `"at": "ثروة"` fires when that word is spoken. Matching goes: exact (ignoring tashkeel and أ/إ/آ/ا, ة/ه, ى/ي), then without a leading و/ف/ب/ل/ال (`"فلوس"` finds `والفلوس`), then a prefix match. Pick a distinctive word, not a common one like `في` or `اللي`.
- a **fraction** of the shot: `"at": 0.5`.
- **seconds** after the shot start: `"at": "+1.2"`.

Use words wherever you can: that is what makes the picture land on the voice. `plan` warns when a word is not found. Inside a cue, word times are estimated from the voiced part of the cue, so they land close to the word (word-by-word SRTs are exact).

## Cast

Every character is an original round-head puppet. Real people are generic puppets plus a name tag (`lower_third`), never a likeness.

| key | values |
|---|---|
| `skin` | `light`, `fair`, `tan`, `olive`, `brown`, `dark` or a hex colour |
| `outfit` | `suit`, `hoodie`, `tshirt`, `sweater`, `dress` |
| `color` | main clothing colour (hex) |
| `shirt`, `tie` | suit shirt and tie colours; `"tie": "none"` for an open collar; `bowtie: true` |
| `hair` | `short`, `slick`, `bun`, `long`, `curly`, `bald`, `none` |
| `hair_col` | hex |
| `glasses`, `moustache`, `beard` | true/false |
| `hat` | `fedora`, `cap` (with `hat_col`) |

Give every main character a distinct silhouette and colour (hair shape plus outfit colour), so they read at a glance in wide shots. 2-4 recurring characters is the sweet spot. Kids use `"s": 0.75-0.85` in `chars`.

## Characters inside a shot (`chars`, `who`)

```json
{"id": "victor", "x": 1000, "s": 1.0, "face": -0.7, "emotion": "smug", "pose": "present",
 "talk": true, "enter": "left", "beats": [{"at": "باعه", "pose": "celebrate", "emotion": "excited"}]}
```
- `x` is the feet position (0-1920), `s` the scale (1 = wide shot), `face` runs from -1 (looking left) to 1 (looking right).
- **emotion**: `neutral calm happy smile smug shocked nervous sad angry thinking excited tired confident worried embarrassed greedy relieved proud ashamed determined guilty hopeful disappointed grateful jealous lonely panicked defeated satisfied curious sad_tears crying`. Sweat drops, tears and sparkles come with the emotion.
- **pose**: `idle present present_left explain think pockets celebrate shrug point hips hold tiphat wave arms_crossed facepalm stressed push phone eat drive run carry write shake clap reach point_up offer cry protect lift`.
- **beats** change pose, emotion or face on a cue, with a snap-and-overshoot plus squash. Two or three beats per shot keep characters alive. Beats can also sit at shot level with `"who"`.
- **talk**: `true` makes the mouth follow the voiceover during the shot's units; a list of unit numbers limits it to those. Use it for dialogue lines and for a character "telling" the story to camera. Narration over a character usually looks better without it.
- `enter` / `exit`: `left` or `right` walks the character in or out. `walk: [x0, x1]` walks across the whole shot.
- Characters always idle-bob, blink and squash on cuts. You don't need to animate that.

## Shared fields (any shot)

| field | what it does |
|---|---|
| `labels` | `[{"text": "ثروة!", "at": "ثروة", "color": "lime", "x": 1420, "y": 330, "size": 120, "font": "marker"}]`: hand-lettered pop-in words (Marhey; `"font": "marker"` = Lalezar, bolder). Colours: `lime cream red gold sky pink white green orange` or hex. Positions default to the empty side of frame. Up to 3 per shot, 1-4 words each. |
| `stamp` | `{"text": "اتباع", "at": "باعه", "x": .., "y": .., "color": "red", "size": 130}`: rubber stamp slam with camera shake and a thud. At most one per shot. |
| `tag` | `"باريس · 1925"`: location/time tag, lower left, on the first shot in a new place or era. |
| `lower_third` | `{"name": "فيكتور لوستيج", "sub": "نصّاب محترف", "at": "لوستيج"}`: name card, the first time a person appears. |
| `props` | `[{"icon": "moneybag", "x": 1500, "y": 760, "s": 0.6, "at": "الكاش"}]`: world props that pop in (icons below). |
| `bubble` | `{"who": "sam", "text": "طب لو...؟", "icon": "bulb", "at": "فكرة", "thought": true}`: a thought or speech bubble. |
| `time` | `night` (default, moody), `dusk`, `day`. The new series sets also support `evening` and `morning`; the 9 base sets do not. |
| `cam` | `{"zoom": [1.0, 1.12], "focus": [[960, 545], [1100, 500]]}`: override the default slow push-in. Avoid `rot` on world shots: a rotated full-frame draw is about 3x slower to render (table shots drift-rotate only the papers, which is cheap). |
| `whip` | `true`/`false`: force or stop a whip-pan out of this shot. By default whips happen only on a change of place between world shots. |
| `sfx` | `[{"name": "ding", "at": "فكرة"}]`: extra sounds: `pop thud whoosh tick shutter scribble boom ding paper step sting chime heartbeat crowd` (`whoosh` now plays the soft scene-change sound). |
| `polaroid` | `{"at": "مرتين", "who": "victor", "caption": "باعه... مرتين."}`: the ending. Camera flash, frame freezes into a tilted polaroid, red ring around the character, handwritten payoff. Put it on the last shot, cued 1-2 s before the end. |

## Shot kinds

### `wide`: a set with full-body characters
`set`: `office` (`era`: `modern`/`old`, `wall`, `calendar: "مايو 1925"`: first word on the red strip, the rest big), `home` (living room, `wall`), `street` (`shop: "كافيه"`, `awning`), `board`, `void`, or any series set below.
`wall` colours: `green blue plum teal sand grey cream brick`. 1-3 characters (default positions spread out). `dialogue` is an alias.

### `closeup`: one character, big, over the blurred set
`who`, `side` (`left`/`right`), `set`, `time`, `emotion`, `pose`, `beats`, `talk`, `bubble`, `labels` (they go on the open side). Use it for reactions, a line of dialogue, the "you" moments, and after big claims.

### `walk`: a character walks across a set (default `street`)
`chars` with no `x`; they walk from left to right unless you give `walk: [x0, x1]`. Footsteps come automatically. Use it for transitions in time ("بعد شهر"), journeys and endings.

### `skyline`: establishing city shot
`time`, `tag`. Use it for the first shot in a city or a time jump.

### `crowd`: many small people
`count` (9-30), `emotion`, `highlight` (cast id, ringed at `at`), `set` (`void` default, or `street`). Use it for "ملايين الناس", "أغلب الناس", "الكل".

### `table`: top-down desk with documents sliding in
`items` (1-3): `{"type": "newspaper", "title": "الأهرام اليومي", "text": "خبر عاجل", "ring_at": "كلمة", "at": "كلمة", "stamp": {"text": "مزيف", "at": "كلمة"}}`.
Types: `newspaper`, `letter` (`title`, `text`), `contract`, `receipt` (`rows: [["إيجار", "$1,200"], ...]`, `text` = total; item on the right, price on the left), `photo` (`text` caption), `cash` (`text`), `phone` (`messages: ["...", "..."]`, Arabic messages are right-aligned), `certificate`, `exam`, `job_ad`, `rejection`, `eviction`, `business_card`, `prescription` (all take `title` and `text`). `hand`: cast id whose sleeve pushes the first item. This is the best shot for evidence, documents, bank balances and messages.

### `map`: dotted route between places
`places: [{"name": "باريس", "x": 520, "y": 640}, {"name": "فيينا"}]` (positions auto-spread if omitted), `vehicle`: `train plane ship car`, `at` starts the route.

### `chart`: chalkboard or whiteboard chart
`board`: `chalk`/`white`. `chart`: `{"type": "bar" | "line", "values": [..], "labels": [..], "title": "..", "unit": "$", "suffix": "%", "highlight": 1, "trend": "down", "show_values": true, "at": "كلمة"}`. Labels and title in Arabic; bars run left to right in the order given.. `who` adds a presenter pointing at it. Use real numbers or no numbers (`show_values: false`). Never invent data.

### `counter`: a big number counting up
`value: {"from": 0, "to": 244000, "prefix": "$", "suffix": "", "at": "كلمة", "short": false}`, `caption`, `icon` (left), `compare: {"text": "يعني إيجار 6 سنين", "icon": "house", "at": "كلمة"}`. Every big number in the script gets a counter or a label, ideally with an everyday comparison.

### `icon`: 1-3 big icons popping in on paper
`icons: [{"name": "bulb", "label": "الفكرة", "at": "فكرة"}]`, optional small `chars` (one character at the side). Base icons: `bulb brain clock moneybag coins house trophy heart lock hourglass warning laptop gift book phone chart_up chart_down calendar (top, text) target car money marshmallow shopping (text)`. Series icons: `plane ring star envelope key door door_open mirror dumbbell palette microphone camera oven baby medal mask chat savings heartbreak climb sunset sunrise stairs_up stairs_down handshake check cross bell music calendar_x`. Icons that take text (`calendar`, `laptop`, `book`, `shopping`) take `text` and `top`.

### `list`: numbered point for listicles
`number`, `text` (2-6 words), `who`, `emotion`, `badge` colour. One per list item, then show the item with other kinds.

### `versus`: split screen, A vs B
`left` / `right`: `{"who": "rex", "title": "بيصرف كله", "emotion": "happy", "pose": "..", "at": "بيصرف"}`, `colors: ["#BFD9F2", "#F6C7B6"]`. This shot is the workhorse for psychology and self-improvement comparisons.

### `title`: black card with typed handwriting
Spoken (`s` given): the words type in with the voice (from the right), which suits punchlines like "وهنا بقى الغريب.". Silent (no `s`): a chapter card, with `text` plus `sub` (for example "الفصل التاني"). Typed in Aref Ruqaa handwriting. The music cuts out under it with a low boom.

### `journey`: a road with milestone signs
`who`, `set` (`road_milestones` by default), `time`, `milestones`:
`[{"text": "بداية", "at": "بداية", "x": 420, "y": 790, "color": "#F4E7C5"}, ...]`.
Signs pop in on their cue, with a post and a thick ink plaque. Use short Arabic words, not invented numbers. This is the workhorse for "مشوار طويل" and life-stage transitions.

### `montage`: 1-3 illustrated panels
`items` (1-3): `{"icon": "plane", "label": "سفر", "at": "سفر"}` or
`{"who": "kareem", "label": "بيت", "pose": "present", "emotion": "hopeful", "at": 0.4, "color": "#F6C7B6"}`.
Panels pop in one by one on paper, with an icon or a puppet. Use it for routines, options, memories and before/after summaries; keep labels 1-4 words.

### `bookend_race`: wordless series opener
`who`, `finish_at` (fraction or `+seconds`), optional `run: [x0, x1]`. Defaults: `set: race_track`, `time: dusk`. The runner reaches the finish line, breaks the ribbon, and the crowd/confetti pop. Silent: no `s`; use first with `hold: 12`. It is **not** a `card`, so music keeps playing.

### `bookend_path`: wordless series closer
`who`. Defaults: `set: dawn_path`, `time: dusk`. A small figure walks up the winding path into the distance while birds cross the sky. Silent: no `s`; use last with `hold: 14`. Also not a `card`, so music keeps playing. Set `"bookends": true` at story level so `plan` checks both ends.

## Series sets

Use these for a recurring social-comparison series; all accept `time` (`night`/`dusk`/`day`, and some `evening`/`morning`).

| set | what it gives you |
|---|---|
| `bedroom_2am` | dark bedroom, phone glow, window, bed (`tidy: 0/1`, `seed`). |
| `feed_sky` | invented social feed made of floating cards and a glowing scroll river; no real logos or fake numbers. |
| `life_board` | tabletop life board game with winding path and blank milestones. |
| `empty_committee` | interview/committee table with empty judge chairs and dust. |
| `race_track` | stadium track, grandstands, finish gate and flags. |
| `family_gathering` | two sofas, tea table, relatives in the back, hero board. |
| `graduation_hall` | stage, curtains, rows of chairs, caps in the air. |
| `grey_office` | grey cubicle office, fluorescent bars, clocks. |
| `startup_loft` | exposed beams, string lights, whiteboard and bean bags. |
| `passion_workshop` | pegboard tools, workbench, lamp and work in progress. |
| `regret_corridor` | perspective hallway with old calendars and dust. |
| `road_milestones` | dusty road, blank milestone plaques and signposts. |
| `station_platform` | platform, bench, blurred train, sign and clock. |
| `trail_uphill` | layered mountains and a switchback trail. |
| `study_corner` | desk, notebook, tea, lamp, window and low bookshelf. |
| `garden_patch` | soil patch, seedlings, watering can and fence. |
| `dawn_path` | sun/hills, winding dirt path, flowers and small tree. |

## Pacing rules that make long videos watchable

- **Shot length:** 3-8 s (several short SRT units can share one shot). 3 min is about 30-40 shots, 5 min 50-65, 10 min 100-130, 15 min 150-190. If a unit runs longer than about 9 s, give it two beats or labels (or re-run `srt` with `--max-len 6`).
- **Never more than two of the same kind in a row.** Rotate world shots (wide, closeup, walk) with graphics (icon, counter, chart, table, versus, list).
- **Every number on screen.** Use a counter, chart or label for each figure.
- **A reaction closeup after every big claim or twist.**
- **Re-hook moments** (spoken titles, stamps, versus) every 60-90 s.
- **Chapters:** a silent `title` card every 2-3 minutes in 10-15 min videos (3-6 in total), 1-2 in 5 min videos, 0-1 in 3 min videos.
- **Places:** `tag` the first shot in each new place or era. Give a `lower_third` the first time each person appears.
- **End** on a `polaroid` shot whose caption is the payoff line, or on a wordless `bookend_path` for a series.
- **Series ends:** set `"bookends": true`, start with `bookend_race` (`hold: 12`) and finish with `bookend_path` (`hold: 14`). They are silent but not `card`, so the music carries through. Do not stack a `title` card on top of them.

### Scene-change sound (story-level fields)
| Field | Meaning |
| --- | --- |
| `transition_sfx` | `"soft"` (default): a quiet low-passed air sound on whips and map shots. `"off"`: no sound on scene changes. `"classic"`: the old loud whoosh. |
| `transition_sfx_db` | Level of the soft sound against the voice RMS, default `-28`. Lower = quieter. |

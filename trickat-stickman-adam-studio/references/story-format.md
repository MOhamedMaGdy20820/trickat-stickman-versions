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

- `title` names the output file (Arabic is fine). `mood` picks the music: `mystery` (sneaky, swing, money and crime stories), `upbeat` (pop, self-improvement and business wins), `dramatic` (slow and heavy, rise and fall, disasters), `calm` (soft, life lessons and psychology), `tense` (pulsing, scams, survival, countdowns), plus the softer Adam-series beds `lofi_studio` (late-night editing), `dreamy` (imagination), `anxious` (comparison and empty dashboards) and `relief` (learning and resolution).
- `s` is the unit range a shot covers, using the numbers printed by `python3 -m engine srt <P>` / `sentences <P>` (a unit = one SRT cue, or a piece of a long cue): `[4]` is one unit, `[4, 6]` covers 4, 5 and 6. Shots must cover every unit once, in order. The shot starts just before its first unit and ends just before the next shot's. With short SRT cues (2-5 words each), one shot usually covers 2-4 units.
- A shot **without** `s` is silent. It inserts a pause of `hold` seconds (default 1.6) into the timeline. Use this only for chapter cards (`title`), at most one every 2-3 minutes. The voice is shifted, never cut.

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
| `hat` | `fedora`, `cap` (with `hat_col`), `beret` |
| `headphones` | `on` or `neck` (creator/player look) |
| `apron` | `true` or `"big"` (maker/teacher look) |
| `kit` | `true` (sports kit with shorts and stripes) |
| `scarf`, `bag`, `ringlight` | true/false; add a distinct small silhouette prop |
| `silhouette` | `true`: white eyes, dark ink, simplified features (`critic`, `master`) |
| `white_eye`, `eye_bags`, `glow` | true/false or glow hex; reaction and alternate-self looks |
| `item` | `mug`, `stylus`, `brush`, `palette`, `phone` held in the hand |
| `scale` | 0.3-1.2; permanent size change for a puppet |

Give every main character a distinct silhouette and colour (hair shape plus outfit colour), so they read at a glance in wide shots. 2-4 recurring characters is the sweet spot. Kids use `"s": 0.75-0.85` in `chars`. For the Adam creator series, copy look dictionaries from `series_pack_adam/cast.json`; that file is a continuity pack beside the skill, not part of `story.json`.

## Characters inside a shot (`chars`, `who`)

```json
{"id": "victor", "x": 1000, "s": 1.0, "face": -0.7, "emotion": "smug", "pose": "present",
 "talk": true, "enter": "left", "beats": [{"at": "باعه", "pose": "celebrate", "emotion": "excited"}]}
```
- `x` is the feet position (0-1920), `s` the scale (1 = wide shot), `face` runs from -1 (looking left) to 1 (looking right).
- **emotion**: `neutral calm happy smile smug shocked nervous sad angry thinking excited tired confident worried embarrassed greedy`, plus `frustrated doubtful relieved proud`. Sweat drops and sparkles come with the emotion.
- **pose**: `idle present present_left explain think pockets celebrate shrug point hips hold tiphat wave arms_crossed facepalm stressed push`, plus `sit typing phone head_in_hands slump lean kick paint cheer point_at_screen`. The sitting poses (`sit typing phone head_in_hands slump lean`) lower the head and bend the legs automatically.
- **scale** on a character or beat shrinks or grows the puppet smoothly; **item** puts a small prop in the hand (`mug stylus brush palette phone`). Use one or two such beats per shot, not every beat.
- **beats** change pose, emotion, face or scale on a cue, with a snap-and-overshoot plus squash. Two or three beats per shot keep characters alive. Beats can also sit at shot level with `"who"`.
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
| `time` | `night` (default, moody), `dusk`, `day`. |
| `cam` | `{"zoom": [1.0, 1.12], "focus": [[960, 545], [1100, 500]]}`: override the default slow push-in. Avoid `rot` on world shots: a rotated full-frame draw is about 3x slower to render (table shots drift-rotate only the papers, which is cheap). |
| `whip` | `true`/`false`: force or stop a whip-pan out of this shot. By default whips happen only on a change of place between world shots. |
| `sfx` | `[{"name": "ding", "at": "فكرة"}]`: extra sounds: `pop thud whoosh tick shutter scribble boom ding paper step sting`, plus the quiet series UI sounds `mouse_click keyboard delete notification page_turn publish scroll` (`whoosh` now plays the soft scene-change sound). |
| `part` | `0..4` for multi-part series. The Adam pack groups C0+C1, C2, C3, C4+C5 and C6+C7; only the last part carries an ending. |
| `hook` | `true` marks a deliberate re-hook. `plan` warns if two hooks land less than 60 s apart. |
| `polaroid` | `{"at": "مرتين", "who": "victor", "caption": "باعه... مرتين."}`: the ending. Camera flash, frame freezes into a tilted polaroid, red ring around the character, handwritten payoff. Put it on the last shot, cued 1-2 s before the end. |

## Shot kinds

### `wide`: a set with full-body characters
`set`: `office` (`era`: `modern`/`old`, `wall`, `calendar: "مايو 1925"`: first word on the red strip, the rest big), `home` (living room, `wall`), `street` (`shop: "كافيه"`, `awning`), `board`, `void`, `skyline`, `table`, `map`, `black`.
Adam-series sets: `creator_studio`, `dream_stage`, `balcony`, `couch_corner`, `internet_void`, `gallery`, `training_field`, `classroom`, `critique_room`, `judge_stage`, `cliff_bridge`, `theater`, `kitchen_morning`, `planning_wall`, `cafe`, `park`.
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
Types: `newspaper`, `letter` (`title`, `text`), `contract`, `receipt` (`rows: [["إيجار", "$1,200"], ...]`, `text` = total; item on the right, price on the left), `photo` (`text` caption), `cash` (`text`), `phone` (`messages: ["...", "..."]`, Arabic messages are right-aligned). Series documents: `video_card`, `comment_thread`, `file_list`, `dialog_box`, `dashboard_empty`, `sticky_notes`, `review_sheet`. `hand`: cast id whose sleeve pushes the first item. This is the best shot for evidence, documents, bank balances and messages.

### `map`: dotted route between places
`places: [{"name": "باريس", "x": 520, "y": 640}, {"name": "فيينا"}]` (positions auto-spread if omitted), `vehicle`: `train plane ship car`, `at` starts the route.

### `chart`: chalkboard or whiteboard chart
`board`: `chalk`/`white`. `chart`: `{"type": "bar" | "line", "values": [..], "labels": [..], "title": "..", "unit": "$", "suffix": "%", "highlight": 1, "trend": "down", "show_values": true, "at": "كلمة"}`. Labels and title in Arabic; bars run left to right in the order given.. `who` adds a presenter pointing at it. Use real numbers or no numbers (`show_values: false`). Never invent data.

### `counter`: a big number counting up
`value: {"from": 0, "to": 244000, "prefix": "$", "suffix": "", "at": "كلمة", "short": false}`, `caption`, `icon` (left), `compare: {"text": "يعني إيجار 6 سنين", "icon": "house", "at": "كلمة"}`. Every big number in the script gets a counter or a label, ideally with an everyday comparison.

### `icon`: 1-3 big icons popping in on paper
`icons: [{"name": "bulb", "label": "الفكرة", "at": "فكرة"}]`, optional small `chars` (one character at the side). Icons: `bulb brain clock moneybag coins house trophy heart lock hourglass warning laptop gift book phone chart_up chart_down calendar (top, text) target car money marshmallow shopping (text)`. Series icons: `trash publish_button cursor thumbnail play_button comment eye palette brush stylus camera clapperboard music_note ruler ball ladder mirror mask shield megaphone seedling sticky_note eraser checkmark_big sparkle`. Icons that take text (`calendar`, `laptop`, `book`, `shopping`) take `text` and `top`. Use any one icon at most three times per video.

### `list`: numbered point for listicles
`number`, `text` (2-6 words), `who`, `emotion`, `badge` colour. One per list item, then show the item with other kinds.

### `versus`: split screen, A vs B
`left` / `right`: `{"who": "rex", "title": "بيصرف كله", "emotion": "happy", "pose": "..", "at": "بيصرف"}`, `colors: ["#BFD9F2", "#F6C7B6"]`. This shot is the workhorse for psychology and self-improvement comparisons.

### `title`: black card with typed handwriting
Spoken (`s` given): the words type in with the voice (from the right), which suits punchlines like "وهنا بقى الغريب.". Silent (no `s`): a chapter card, with `text` plus `sub` (for example "الفصل التاني"). Typed in Aref Ruqaa handwriting. The music cuts out under it with a low boom.

## Adam-series shot kinds

These are ordinary shot kinds; mix them with the base ones. Fields not listed use the shared fields above.

### `editor`: the creator at the desk
Default set `creator_studio`; default character `adam` with `pose: typing` and `emotion: frustrated`. `card` fills a `video_card` document. `delete_at` and `publish_at` pop the `trash` and `publish_button` icons under a moving `cursor`, with quiet `mouse_click` sounds. Buttons on screen are `حذف` / `نشر`.

### `dialog`: two people talking on a couch
Default set `couch_corner`; default characters `adam` (`explain`, `doubtful`) and `friend` (`lean`, `neutral`). Takes the same `chars`, `beats` and `talk` fields as `wide`.

### `versions`: two cuts of the same video side by side
Default set `judge_stage`. `left` / `right` are character dictionaries with optional `card`, `at`, `at`-cued cards and labels; `left_label` / `right_label` default to `النسخة الأولى` / `النسخة الأخرى`. Use it before a real comparison, not to show fake numbers.

### `gap`: the empty dashboard
Default set `internet_void`; `who` stands small at the right in `slump`/`sad`. `dashboard` fills a `dashboard_empty` document. This is a reaction shot, not a statistics slide.

### `feed`: drifting comment cards
Always `internet_void`. `cards: [{"comments": ["...", "..."], "at": "كلمة"}]` uses the `comment_thread` document. Cards scroll upward and fire `notification` sounds. Keep comments invented and Arabic.

### `twins`: mirror comparison
Default set `gallery`. `ids: [a, b]` (default `adam` and `critic`), `pose`, `emotion`, `label` (`نفس الوجه.. فرق واحد`) around a `mirror` icon.

### `sorter`: keeping and deleting ideas
Default set `planning_wall`. `icons: ["sparkle", "sticky_note", ...]` pops icons from the centre to `احتفظ` on the left or `احذف` on the right. Keep the icon count low; `plan` flags more than three uses of the same icon.

### `voices`: a crowd of opinions
Default set `theater`. Extends `crowd`: `bubbles: ["مميز!", "بطيء", "جرّب"]` (up to three) and a `megaphone` prop. Bubbles are invented reactions, never real comments.

### `receding`: a person shrinking in a field
Default set `training_field`. `who` starts at scale 1 and shrinks to `to_scale` (default 0.34) on a cue; a `ruler` prop appears. Use for perspective taking, not for a literal height claim.

### `reveal`: curtains open on the final self
Default set `theater`. `who` defaults to `adam_proud`; `text` defaults to `ها هو`; `open_at` times the curtain pull and soft whoosh. Use once, near the payoff.

## Pacing rules that make long videos watchable

- **Shot length:** 3-8 s (several short SRT units can share one shot). 3 min is about 30-40 shots, 5 min 50-65, 10 min 100-130, 15 min 150-190. If a unit runs longer than about 9 s, give it two beats or labels (or re-run `srt` with `--max-len 6`).
- **Never more than two of the same kind in a row.** Rotate world shots (wide, closeup, walk) with graphics (icon, counter, chart, table, versus, list).
- **Every number on screen.** Use a counter, chart or label for each figure.
- **A reaction closeup after every big claim or twist.**
- **Re-hook moments** (spoken titles, stamps, versus) every 60-90 s.
- **Chapters:** a silent `title` card every 2-3 minutes in 10-15 min videos (3-6 in total), 1-2 in 5 min videos, 0-1 in 3 min videos.
- **Places:** `tag` the first shot in each new place or era. Give a `lower_third` the first time each person appears. No set should be more than 12% of all shots; each part needs at least four places and three shot kinds.
- **Icon budget:** no icon more than three uses per video. Do not repeat the same character pose in adjacent shots.
- `python3 -m engine plan <P>` prints a `VARIETY CHECK` for all of these plus re-hooks closer than 60 s. Fix its warnings before rendering.
- **End** on a `polaroid` shot whose caption is the payoff line; only the last part gets an ending.

### Scene-change sound (story-level fields)
| Field | Meaning |
| --- | --- |
| `transition_sfx` | `"soft"` (default): a quiet low-passed air sound on whips and map shots. `"off"`: no sound on scene changes. `"classic"`: the old loud whoosh. |
| `transition_sfx_db` | Level of the soft sound against the voice RMS, default `-28`. Lower = quieter. |

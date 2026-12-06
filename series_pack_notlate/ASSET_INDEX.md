# نص الطريق — Asset Index

## Series
| field | value |
|---|---|
| title | نص الطريق |
| slug | `not-late` |
| cast file | `series_pack_notlate/cast.json` |
| default mood | `hope` |
| bookends | `bookend_race` (first, hold 12) + `bookend_path` (last, hold 14) |

## Cast (21)
| key | name | use |
|---|---|---|
| `kareem` | كريم | البطل |
| `dina` | دينا | الشريكة/الواقع |
| `hany` | هاني | المقارنة |
| `salem` | سالم | الأب |
| `amal` | أمل | الأم |
| `youssef` | يوسف | الابن المراهق |
| `lina` | لينا | البنت الصغيرة |
| `sitt_nadia` | ست نادية | الجدة/الذاكرة |
| `adel` | عادل | زميل الشغل |
| `mariam` | مريم | المرشدة |
| `tarek` | طارق | صاحب المشروع |
| `hanan` | حنان | المدرسة |
| `ramzy` | أستاذ رمزي | المدير |
| `salma` | سلمى | الدكتورة/العقل |
| `fathy` | فتحي | النجار |
| `hoda` | هدى | الجارة/السوشيال |
| `dawoud` | داوود | سواق التاكسي |
| `kamal` | كابتن كمال | المدرب |
| `nour` | نور | بنت الخالة/السفر |
| `adam` | آدم | الطفل الصريح |
| `sara` | سارة | الجارة/الرسم |

## Sets (17 series + 9 base)
- **Series:** `bedroom_2am`, `feed_sky`, `life_board`, `empty_committee`, `race_track`, `family_gathering`, `graduation_hall`, `grey_office`, `startup_loft`, `passion_workshop`, `regret_corridor`, `road_milestones`, `station_platform`, `trail_uphill`, `study_corner`, `garden_patch`, `dawn_path`.
- **Base:** `office`, `home`, `street`, `skyline`, `board`, `table`, `void`, `black`, `map`.
- `bedroom_2am` options: `time`, `tidy: 0/1`, `seed`.
- Most sets accept `time: night|dusk|day` (some also `evening|morning`). Base sets only `night|dusk|day`.

## Shot kinds
`wide` (alias `dialogue`), `walk`, `closeup`, `skyline`, `crowd`, `table`, `map`, `chart`, `counter`, `icon`, `list`, `versus`, `title`,
plus series kinds:
- `journey` — milestones `[{text, at, x, y, color}]`, default `road_milestones`.
- `montage` — `items` 1–3, each icon or who + label/emotion/pose.
- `bookend_race` — `who`, `finish_at`, `run`; default `race_track` dusk; silent.
- `bookend_path` — `who`; default `dawn_path` dusk; silent.

## Poses (32)
`idle present present_left explain think pockets celebrate shrug point hips hold tiphat wave arms_crossed facepalm stressed push phone eat drive run carry write shake clap reach point_up offer cry protect lift`

## Emotions (32)
`neutral calm happy smile smug shocked nervous sad angry thinking excited tired confident worried embarrassed greedy relieved proud ashamed determined guilty hopeful disappointed grateful jealous lonely panicked defeated satisfied curious sad_tears crying`

## Icons (53)
**Base:** `bulb brain clock moneybag coins house trophy heart lock hourglass warning laptop gift book phone chart_up chart_down calendar target car money marshmallow shopping`
**Series:** `plane ring star envelope key door door_open mirror dumbbell palette microphone camera oven baby medal mask chat savings heartbreak climb sunset sunrise stairs_up stairs_down handshake check cross bell music calendar_x`

## Documents (14)
`newspaper letter contract receipt photo cash phone certificate exam job_ad rejection eviction business_card prescription`

## Moods
`mystery upbeat dramatic calm tense warm hope regret triumph`

## SFX
`pop thud whoosh tick shutter scribble boom ding paper step sting chime heartbeat crowd`

## Transition + audio fields
| field | value |
|---|---|
| `transition_sfx` | `soft` (default), `off`, `classic` |
| `transition_sfx_db` | default `-28` |
| `music_db` | default `-17` |
| `sfx_db` | default `-9` |

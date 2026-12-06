# Final report / تقرير التسليم — «نص الطريق» (not-late)

## Deliverables

| Item | Path | Size / notes |
|---|---|---|
| Clean skill zip | `trickat-stickman-not-late.zip` | 741,138 bytes; SHA-256 `A86D6DCFC5E51718CDFF0C8C0CFBF451A8076FA929CF56219B2FDC3CAC3EE103` |
| Working skill | `trickat-stickman-not-late/` | `VERSION = "rm4"`; no caches in the zip |
| Series pack | `series_pack_notlate/` | `cast.json`, `SERIES_BIBLE.md`, `STYLE_CARD.md`, `ASSET_INDEX.md` |
| Stage backup | `work_zips/stage0_base_notlate.zip` | untouched base backup |
| Stage A snapshot | `work_zips/stageA_places.zip` | places / sets |
| Stage B–E snapshot | `work_zips/stageBCD_series.zip` | current skill + series pack |
| Smoke test video | `tests_notlate/smoke/out/نص_الطريق_-_اختبار_720p.mp4` | 1,744,206 bytes; 11.90 s; 1280×720; 30 fps; H.264 + AAC 48 kHz |
| Smoke contact sheet | `tests_notlate/smoke/work/sheet_1.jpg` | 1920×1216 |
| Base contact sheet | `tests_notlate/base_example/work/sheet_1.jpg` | regression stills |
| Base regression video | `tests_notlate/base_example/out/اختبار_المارشميلو_وفلوسك_720p.mp4` | 9,265,714 bytes; 76.70 s; 1280×720; 30 fps |

The original `trickat-stickman-softsfx.zip` was not modified: 720,939 bytes, SHA-256 `435352ACB0FF2EFA452B670A8E94DDDFAE6935CFA77BA29B257F1630F6F36140`.

## What was added

- **Places:** 17 series sets, bringing `SETS` to 26. Includes `bedroom_2am`, `feed_sky`, `life_board`, `empty_committee`, `race_track`, `family_gathering`, `graduation_hall`, `grey_office`, `startup_loft`, `passion_workshop`, `regret_corridor`, `road_milestones`, `station_platform`, `trail_uphill`, `study_corner`, `garden_patch`, `dawn_path`; `FLOORS` shares feet positions with `shots.py`.
- **Cast:** 21 original looks for «نص الطريق», 32 poses and 32 emotions. New poses include `phone`, `eat`, `drive`, `run`, `carry`, `write`, `handshake`, `clap`, `reach`, `point_up`, `offer`, `cry`, `protect`, `lift`; new emotions include `relieved`, `proud`, `ashamed`, `determined`, `guilty`, `hopeful`, `disappointed`, `grateful`, `jealous`, `lonely`, `panicked`, `defeated`, `satisfied`, `curious`, `sad_tears`, `crying`.
- **Props:** 53 icons and 14 documents, including `plane`, `ring`, `key`, `door_open`, `mirror`, `dumbbell`, `palette`, `microphone`, `camera`, `oven`, `baby`, `medal`, `heartbreak`, `climb`, `sunrise`, `stairs_up`, `handshake`, `calendar_x`, plus `certificate`, `exam`, `job_ad`, `rejection`, `eviction`, `business_card`, `prescription`.
- **Shot kinds:** `journey`, `montage`, `bookend_race`, `bookend_path`; `KINDS` now has 18 kinds. All are registered in `WORLD` / `DEFAULT_SET`.
- **Audio:** new moods `warm`, `hope`, `regret`, `triumph`; new SFX `chime`, `heartbeat`, `crowd`. `bookend_race` emits `ding` + `crowd` at the finish.
- **Planning:** `engine plan` reports kind/set counts, repeated-kind and repeated-set warnings, and with `"bookends": true` checks the first shot is `bookend_race` and the last is `bookend_path`.
- **Runtime compatibility:** existing CLI, story fields, base kinds, base sets, icons, docs and options are preserved. `VERSION` is `rm4`; the base `transition_sfx` tuning and `out/` mux fix remain untouched.

## Bookend behavior verified

- `bookend_race` first, silent, `hold: 12`; duration test returned exactly `12.0 s`.
- `bookend_path` last, silent, `hold: 14`; duration test returned exactly `14.0 s`.
- Neither is a `title`/`card` shot, so music continues underneath.
- Music stems under the intro and outro were non-zero in the smoke mix.

## Checks run

- `py_compile` passed for `engine/__main__.py`, `render.py`, `shots.py`, `audio.py`, `sets.py`, `kit.py`, `props.py`.
- Set stress: 26 sets × `day`/`dusk`/`night` × `tidy=0/1` passed.
- Cast stress: 21 looks × 32 poses × 32 emotions passed.
- Prop stress: 53 icons / 14 docs passed.
- Smoke project: 5 shots, 357 frames, full 720p render + audio + final mux succeeded.
- Base regression: 16 shots, 77 s, all old kinds/sets rendered and muxed under `rm4`.
- Contact sheet stats: non-blank; series sheet Y range 6–255, YAVG 61.4; base sheet YAVG 111.5.
- Base example final: H.264 1280×720 at 30 fps, AAC 48 kHz stereo.
- Clean zip unpacked into a fresh folder and `plan` passed on both the old base example and the series smoke project.

## Limits / next steps

- No real voiceover or SRT was supplied; all tests use synthetic voice/timing. The real episode still needs the actual voice + SRT and a fresh `all` render.
- Images could not be visually inspected in this environment. Review `sheet_1.jpg` externally for clipping/overlap before publishing.
- `ffmpeg` is supplied by the local shim at `C:\Users\I7LAPT~1\AppData\Local\Temp\opencode\bin\ffmpeg.exe`; prepend that directory to `PATH` when running render/audio/final commands.
- Story text stays out of the skill. The series pack holds cast and art direction only.

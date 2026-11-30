# Adam Studio asset index

This pack is a visual registry for the Adam/creator series. It contains **no narration text**.

## Cast (15)
`adam`, `adam_dream`, `adam_proud`, `critic`, `friend`, `pro_creator`, `learner`, `master`,
`player_beginner`, `player_pro`, `smiling_viewer`, `bored_viewer`, `commenter_viewer`,
`supportive_viewer`, `passerby`.

Definitions: `cast.json`. Looks are applied through `engine/kit.py: make_look()`.

## Sets (25 total; 16 series-specific)
`creator_studio`, `dream_stage`, `balcony`, `couch_corner`, `internet_void`, `gallery`,
`training_field`, `classroom`, `critique_room`, `judge_stage`, `cliff_bridge`, `theater`,
`kitchen_morning`, `planning_wall`, `cafe`, `park`.
Base sets kept unchanged: `office`, `home`, `street`, `skyline`, `board`, `table`, `void`, `black`, `map`.

Definitions: `engine/sets.py`; floors: `engine/shots.py: Wide`.

## Shot kinds (24 total; 10 series-specific)
`editor`, `dialog`, `versions`, `gap`, `feed`, `twins`, `sorter`, `voices`, `receding`, `reveal`.
Base kinds kept unchanged: `wide`, `dialogue`, `walk`, `closeup`, `title`, `skyline`, `table`, `map`,
`chart`, `counter`, `icon`, `list`, `versus`, `crowd`.

Definitions and fields: `references/story-format.md`; registry: `engine/shots.py: KINDS`.

## Icons (48 total; 26 requested series icons)
`trash`, `publish_button`, `cursor`, `thumbnail`, `play_button`, `comment`, `eye`, `palette`, `brush`,
`stylus`, `camera`, `clapperboard`, `music_note`, `trophy`, `ruler`, `ball`, `ladder`, `mirror`, `mask`,
`shield`, `megaphone`, `seedling`, `sticky_note`, `eraser`, `checkmark_big`, `sparkle`.

Base icons kept unchanged: `bulb`, `brain`, `clock`, `moneybag`, `coins`, `house`, `heart`, `lock`,
`hourglass`, `warning`, `laptop`, `gift`, `book`, `phone`, `chart_up`, `chart_down`, `calendar`,
`target`, `car`, `money`, `marshmallow`, `shopping`.

Definitions: `engine/props.py: ICONS`. Draw through `props` in a shot or the `icon` shot kind.
Use each requested icon at most three times per video.

## Documents (14 total; 7 series-specific)
`video_card`, `comment_thread`, `file_list`, `dialog_box`, `dashboard_empty`, `sticky_notes`, `review_sheet`.
Base documents kept unchanged: `newspaper`, `letter`, `contract`, `receipt`, `photo`, `cash`, `phone`.

Definitions: `engine/props.py: DOCS`. Use through the `table` shot kind.

## Poses (27)
Base: `idle`, `present`, `present_left`, `explain`, `think`, `pockets`, `celebrate`, `shrug`, `point`,
`hips`, `hold`, `tiphat`, `wave`, `arms_crossed`, `facepalm`, `stressed`, `push`.
Series: `sit`, `typing`, `phone`, `head_in_hands`, `slump`, `lean`, `kick`, `paint`, `cheer`,
`point_at_screen`.

## Emotions (20)
Base: `neutral`, `calm`, `happy`, `smile`, `smug`, `shocked`, `nervous`, `sad`, `angry`, `thinking`,
`excited`, `tired`, `confident`, `worried`, `embarrassed`, `greedy`.
Series: `frustrated`, `doubtful`, `relieved`, `proud`.

## Moods and SFX
Moods: `mystery`, `upbeat`, `dramatic`, `calm`, `tense`, plus `lofi_studio`, `dreamy`, `anxious`, `relief`.
Series SFX: `mouse_click`, `keyboard`, `delete`, `notification`, `page_turn`, `publish`, `scroll`.
Scene changes keep the soft `swish` sound (`transition_sfx: soft`, `transition_sfx_db: -28`).

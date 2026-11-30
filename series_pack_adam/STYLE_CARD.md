# Adam studio style card

## Line and shape
- Near-black ink `#18161B`, 6 px stroke at 1080p (`kit.py: LW`), round caps and joins.
- Flat fills, one hard shadow. No gradients on characters; gradients only in cached backgrounds.
- Round head radius 100 at `s=1`; feet at the actor's `y`. Poses snap with `back()` overshoot.
- Silhouettes (`critic`, `master`) use 7.5 px ink, white eyes and a white mouth slit.

## Palette
| Role | Hex |
|---|---|
| Ink | `#18161B` |
| Paper day | `#FFF6DC` |
| Night navy | `#1D2338` |
| Night blue-violet | `#4C5CA0` |
| Warm lamp | `#FFE0A4` |
| Cream label | `#FFF6DC` |
| Lime label | `#B8F04A` |
| Signal red | `#C8242C` |
| Sky | `#7FC8F8` |
| Gold | `#F2C14E` |

Creator studio is navy with two warm pools. Dream stage is deep blue with a cool rim. Day sets are soft cream, never pure white. Internet void stays cool and nearly empty.

## Text
- All on-screen text Arabic, through `label()`, `text_w()` and `wrap()` only.
- Labels 1-4 words, Kalam/Marhey for body, Lalezar for stamps and badges, Aref Ruqaa for typed cards and notes.
- Mixed Arabic + digits are laid out by `artext.py`; never call `canvas.drawString`.
- Invented UI only. Buttons: `حذف` and `نشر`. No real platform names, logos or flags.

## Camera and motion
- Every world shot slowly pushes in; `cam.zoom` defaults are kept in `Shot.default_zoom()`.
- Whips only on a real place change between world shots. Scene-change sound stays soft and low-passed.
- Static backgrounds, light maps and glow maps are cached in `Shot.prepare()`. Per-frame work is vector shapes and axis-aligned blits.
- No per-frame blur filters, colour filters, rotated full-frame images or full-frame gradients.

## Sound
- `lofi_studio` / `dreamy` for creation and imagination, `anxious` for comparison and empty dashboards, `relief` for learning and resolution.
- Music reads about -18 to -21 dB under the voice. New UI SFX are short, low-passed and quieter than dialogue.
- Keep `transition_sfx: soft` and `transition_sfx_db: -28`. Never use the classic loud whoosh in this series.

# Trickat StickMan — Approval-Gated Video Production Pipeline

A structured, human-in-the-loop pipeline where **Cast** and **Shots** are visually previewed and explicitly approved before full 1080p rendering begins.

---

## 1. Pipeline Overview

```
[1. Audio + SRT] ──▶ [2. Cast Design] ──(GATE 1: Approve Cast)──▶ [3. Shot Plan & Stills] ──(GATE 2: Approve Shots/Parts)──▶ [4. Render & Mux]
```

| Stage | Inputs | Outputs | Gate / Check |
|---|---|---|---|
| **1. Ingest & Timing** | `voice.*`, `subs.srt` (or `script.txt`) | `timing.json`, `script.txt` | Verify unit count, duration, and speech coverage |
| **2. Cast Lineup** | `story.json["cast"]` | `work/cast_sheet.png` | **User approves cast** (`cast_approved`) |
| **3. Storyboard & Stills** | `story.json["shots"]` | Shot table + `work/sheet_*.jpg` | **User approves shots/parts** (`approved_parts`) |
| **4. Render & Final** | Approved parts + `timing.json` | `work/segs/*.mp4`, `out/<title>_partNN.mp4`, `out/<title>.mp4` | Only renders approved cast & parts (unless `--force`) |

---

## 2. Approval State Tracking (`work/pipeline.json`)

Each project stores its approval state in `<P>/work/pipeline.json`:

```json
{
  "cast_hash": "a1b2c3d4e5f6",
  "cast_approved": true,
  "cast_approved_at": "2026-11-30T04:25:00",
  "parts": {
    "1": { "hash": "f1e2d3c4b5a6", "approved": true, "approved_at": "..." },
    "2": { "hash": "998877665544", "approved": false }
  }
}
```

- **Automatic invalidation**:
  - If `story.json["cast"]` changes, `cast_hash` mismatches → `cast_approved` resets to `false`.
  - If any shot inside Part `N` changes in `story.json["shots"]`, that part's hash mismatches → only Part `N` needs re-approval (other parts remain approved).

---

## 3. New / Updated CLI Commands

All commands run via `python -m engine <command> <project_dir>`:

### Stage 1 — Ingest
- `srt <P>` — Parse voice + SRT into `timing.json` and `script.txt`.

### Stage 2 — Cast Preview, Determinism & Saving
- `cast <P>` — Render `work/cast_sheet.png`: a high-res lineup card showing every character in `story.json["cast"]` (human or animal) with their `id`, `preset`/`seed`, `body` type, `outfit`, and key accessories.
- **Deterministic Seeded Generation** (`"seed": "<name_or_number>"` in `story.json["cast"]`):
  - `make_look()` uses an MD5-seeded `random.Random` (never Python's process-salted `hash()`) so the same `seed` + overrides always generates the **exact same person** (bit-identical) across any run, machine, or project.
- **Save & Reuse Stickmen** (`trickat-stickman/cast_library.json`):
  - `save-cast <P> [char_id ...] [--as saved_name]` saves approved stickmen (with their resolved canonical look) into `cast_library.json`.
  - `approve <P> cast [--save]` marks the current cast hash as approved in `work/pipeline.json` (and optionally saves all cast members to `cast_library.json` for reuse).
  - `make_look()` / `ASSETS` auto-loads `cast_library.json`, so any saved character can be reused in future projects via `"preset": "<saved_name>"`.

### Stage 3 — Shot Plan, Stills & Part Approval
- `plan <P>` — Validate `story.json` against `timing.json`, print shot table, and surface any cue/cast warnings.
- `stills <P> [--part 1,2] [--fracs .2,.5,.8] [--full]` — Generate contact sheets (`work/sheet_*.jpg`) for visual review of framing, Arabic text, poses, and props.
- `approve <P> --part 1` (or `--part 1,2` or `all`) — Mark specific 10-shot parts (or all parts) as approved.

### Stage 4 — Status & Guarded Rendering
- `status <P>` — Print a dashboard showing:
  - Timing status (`timing.json` present, duration, unit count)
  - Cast approval status (`APPROVED` / `PENDING` / `MODIFIED`)
  - Per-part table: Part #, shots range, time range, approval status, render progress (`X/10`), and output MP4 status.
- `render <P> [--part N] [--parts] [--force]` — Checks that cast is approved and target part(s) are approved before rendering. Use `--force` to bypass gates for quick local experiments.
- `audio <P> [--mood M]` — Mix voice, music, and SFX.
- `final <P> [--part N] [--parts]` — Mux standalone part MP4s or the full final video.

---

## 4. Implementation Plan (Code Changes)

### File 1: `trickat-stickman/engine/assets.py` & `kit.py` (Update)
- Add `seeded_look(seed)` in `kit.py` using `hashlib.md5` + `random.Random` for deterministic character generation from `"seed"`.
- Auto-load `trickat-stickman/cast_library.json` into `ASSETS` (and support `save_cast_member(name, spec)`).

### File 2: `trickat-stickman/engine/pipeline.py` (New)
- `load_state(P)` / `save_state(P, state)` for `work/pipeline.json`.
- `cast_hash(story)` and `part_hash(tl, idxs)` using `hashlib.md5` on canonical JSON.
- `sync_state(P)` to detect modified cast or modified parts and auto-invalidate stale approvals.
- `render_cast_sheet(P)` to draw all cast members onto a clean cream-paper lineup grid (`work/cast_sheet.png`) using `draw_char()` and `ANIMALS`.
- `approve_cast(P, save=False)`, `approve_parts(P, part_nums, part_size=10)`, `check_gates(P, part_nums, part_size=10, force=False)`.
- `print_status(P, part_size=10)` for the CLI dashboard.

### File 3: `trickat-stickman/engine/__main__.py` (Update)
- Add `cast`, `save-cast`, `approve`, and `status` commands.
- Add `--force` flag support to `render`, `final`, and `all`.
- Call `check_gates(...)` before `render` / `all` unless `--force` is passed.

### File 4: `trickat-stickman/SKILL.md` (Update)
- Document the approval-gated workflow so agents always:
  1. Generate `cast_sheet.png` and pause for user cast approval before authoring/rendering all shots.
  2. Run `plan` + `stills` (per 10-shot part or full) and pause for user shot approval before running `render`.

---

## 5. Typical Agent + User Workflow

1. **User provides** audio + SRT (or topic/script).
2. **Agent runs** `srt` → inspects `timing.json`.
3. **Agent proposes cast** in `story.json["cast"]` → runs `cast <P>` → shows `cast_sheet.png` to User.
4. **User reviews** → *"Make the villain `chubby` and give him a `whip`"* → Agent updates `cast` → re-runs `cast` → User approves (`approve <P> cast`).
5. **Agent drafts shots** in `story.json["shots"]` (10-shot parts) → runs `plan <P>` and `stills <P> --part 1` → shows contact sheet to User.
6. **User reviews** → approves Part 1 (`approve <P> --part 1`) or requests shot edits.
7. **Agent renders** approved parts (`render <P> --part 1`, `audio <P>`, `final <P> --part 1`) and delivers MP4s incrementally.

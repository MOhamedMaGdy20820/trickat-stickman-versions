# Trickat StickMan — Architecture & Mental Model

A comprehensive guide to the architecture, core concepts, and execution pipeline of the **Trickat StickMan** animation engine.

---

## 1. The Core Paradigm: A Declarative Animation Compiler

Traditional video animation requires manual keyframing, timeline scrubbing, and manual dubbing. **Trickat StickMan** replaces this with a **declarative, code-driven compilation pipeline**:

* **Source Code:** Voice audio (`voice.mp3/wav`) + Subtitles (`subs.srt`) + Declarative storyboard (`story.json`).
* **Compiler:** The Python engine (`skia-python` + `uharfbuzz` + `numpy` + `ffmpeg`).
* **Binary Output:** A finished 1080p 30fps MP4 explainer video with original vector puppets, camera motion, RTL Arabic typography, sound effects, and a background score.

> [!NOTE]
> You do not write canvas drawing code or manual frame animations. You declare **who** is on screen, **what set** they occupy, and **which spoken words trigger visual actions**. The engine handles timing, vector drawing, motion smoothing, and rendering.

---

## 2. The Core Law: "The Voice is the Master Clock"

In this architecture, **the audio track is sacred and immutable**:
* The voiceover is never trimmed, stretched, or cut.
* The SRT subtitle file serves as the **timing contract**.
* Shots and events stretch, squeeze, or shift to synchronize precisely with the narrator's natural speech cadence.

```
[Voice Audio] + [SRT Subtitles]
               │
               ▼
      [timing.json] (Numbered Units 0, 1, 2, 3...)
               │
               ▼
Every shot and event is mathematically locked to those units
```

---

## 3. High-Level Architecture

The system is organized into four distinct operational layers:

```mermaid
flowchart TD
    subgraph Inputs["1. Timing Layer (timing.py, timeline.py)"]
        A["Voice Audio (voice.*)"] --> C["from_srt() -> timing.json"]
        B["Subtitles (subs.srt)"] --> C
    end

    subgraph Directing["2. Declarative Storyboard (story.json)"]
        C --> D["story.json"]
        D1["Cast (Vector Puppets)"] --> D
        D2["Shots (wide, table, chart, etc.)"] --> D
        D3["Word Cues (at: 'الفلوس')"] --> D
    end

    subgraph Visuals["3. Visual & Text Engine (artext.py, kit.py, shots.py, render.py)"]
        D --> E["HarfBuzz (RTL Arabic Shaping)"]
        D --> F["Skia 2D Vector Drawing (Puppets, Sets, Props)"]
        E --> G["Parallel Shot Renderer (Multi-Core CPU)"]
        F --> G
    end

    subgraph Sound["4. Sound & Mastering Engine (audio.py)"]
        D --> H["Mood Music Generator"]
        D3 --> I["Dynamic SFX Generator (pops, thuds, paper)"]
        A --> J["Audio Ducking & -14 LUFS Mastering"]
        H --> J
        I --> J
    end

    G --> K["Output Video (out/<title>.mp4)"]
    J --> K
```

---

## 4. The Four Architectural Layers

### Layer 1: The Timing Layer (`engine/timing.py`, `engine/timeline.py`)
* **Unit Extraction:** Converts raw SRT subtitles into sequential numbered units (`0, 1, 2, ...`).
* **Offset Calibration:** Compares audio energy against subtitle timestamps to automatically detect and correct audio-subtitle desync (±2 s).
* **Word-Level Cues:** Distributes timestamps across spoken words within each cue, enabling sub-second visual event triggers.
* **Arabic Normalization:** Strips diacritics (tashkeel), normalizes letter variants (`أ/إ/آ` to `ا`, `ة` to `ه`, `ى` to `ي`), and ignores conjunction prefixes (`و/ف/ب/ل/ال`) so word matching is rock-solid.

### Layer 2: The Declarative Storyboard (`story.json`)
The single source of truth for narrative intent:
* **`title` & `mood`**: Sets the output naming and musical character (`mystery`, `tense`, `upbeat`, `calm`, `dramatic`).
* **`cast`**: Declarative character puppets (skin tones, hair styles, outfits, glasses, facial hair).
* **`shots`**: Sequential blocks mapped to timing units (`"s": [4, 6]`).
* **Mid-Shot Cues (`at`)**: Event listeners tied to spoken Arabic words (e.g. `"at": "الفلوس"`), relative seconds (`"at": "+1.2"`), or fractions of shot duration (`"at": 0.5`).

### Layer 3: The Visual & Text Engine (`artext.py`, `kit.py`, `shots.py`, `render.py`)
* **Arabic-First Typography (`artext.py`)**: Leverages `uharfbuzz` to shape Arabic ligatures and manage BiDi layout (correctly mixing RTL Arabic text with LTR numbers and English).
* **Font Hierarchy**:
  * `KALAM` (*Marhey Bold*): Pop-in labels, lower thirds, speech bubbles.
  * `MARKER` (*Lalezar*): Rubber stamps, counters, badges.
  * `FONT_HAND` (*Aref Ruqaa Bold*): Chapter cards, chart headers, documents, polaroids.
* **Procedural Vector Puppets (`kit.py`)**: Characters automatically idle-bob, blink, squash on cuts, and move their mouths in sync with the voiceover (`"talk": true`).
* **The "Ink-on-Paper" Aesthetic**: 6px uniform dark ink outlines (`#18161B`), flat cel shading, warm lamp pools for night scenes, or cream paper day sets.
* **Segmented Caching (`render.py`)**: Each shot renders independently as a segment. Modifying one shot in `story.json` only re-renders that single shot.

### Layer 4: Procedural Sound Design & Mastering (`engine/audio.py`)
* **Dynamic Music Beds**: Synthesizes mood-appropriate music layers without third-party audio libraries.
* **Event-Driven SFX**: Maps visual cues to sound effects (rubber stamp thuds, label pops, whip whooshes, paper sliding, counter ticks, chapter booms).
* **Intelligent Ducking & Mixing**: Automatically ducks music under spoken dialogue (-18 to -21 dB) and masters final audio to YouTube broadcast standard (-14 to -15 LUFS).

---

## 5. Shot Kinds Taxonomy

| Shot Kind | Primary Purpose | Key Features |
|---|---|---|
| `wide` | Standard scene / interaction | Set environments (`office`, `home`, `street`, `board`, `void`), 1-3 characters. |
| `closeup` | Emotional reaction or punchline | Blurs the background set; focuses on single character with dialogue or thought bubbles. |
| `walk` | Journey or time-jump transitions | Procedural walking across screen with synchronized footsteps. |
| `table` | Presenting evidence / paperwork | Top-down desk view with sliding newspapers, contracts, receipts, and phone messages. |
| `chart` | Data & trend visualization | Chalkboard or whiteboard with animated bar or line graphs. |
| `counter` | Big statistics & financial amounts | Rolling numerical tally with visual everyday comparisons. |
| `versus` | Psychological / behavioral contrast | Split-screen (A vs B) comparison. |
| `map` | Travel & historical movement | Dotted routes connecting cities with vehicles (`plane`, `car`, `train`, `ship`). |
| `crowd` | Highlighting masses or exceptions | 9-30 miniature characters with a highlighted individual. |
| `icon` | Conceptual breakdown | 1-3 large thematic vector icons popping in on paper. |
| `title` | Chapter breaks / silent pauses | Full-screen black card with white handwritten Ruqaa text and low boom SFX. |
| `skyline` | City & era establishing shot | Atmospheric silhouettes with date/location tags. |
| `list` | Structured breakdown | Numbered points with character reactions. |

---

## 6. End-to-End Execution Flow

```
[Voiceover + SRT]
       │
       ▼
1. python3 -m engine srt <P>
   (Extracts timing.json, checks audio alignment, generates numbered units)
       │
       ▼
2. Write story.json
   (Map shots to unit ranges, add cast and mid-shot 'at' cues)
       │
       ▼
3. python3 -m engine plan <P>
   (Validates shot coverage, checks missing cue words, audits pacing)
       │
       ▼
4. python3 -m engine stills <P>
   (Generates 24-shot contact sheets for visual inspection before full render)
       │
       ▼
5. python3 -m engine render <P>
   (Parallel multi-core CPU rendering of shot segments)
       │
       ▼
6. python3 -m engine audio <P> && python3 -m engine final <P>
   (Scores music bed, syncs SFX, ducks audio, and muxes final MP4)
```

---

## 7. Mental Model Cheat Sheet

| Software Concept | Trickat StickMan Equivalent |
|---|---|
| Source Files | `voice.*`, `subs.srt`, `story.json` |
| Master Clock | `timing.json` (numbered SRT units) |
| Event Listeners | `"at": "كلمة"` (cued to spoken Arabic words) |
| Layout & DOM | `engine/artext.py` + `engine/sets.py` + `engine/props.py` |
| Shader / Graphic Pipeline | `skia-python` + `uharfbuzz` + `numpy` |
| Compiler / Build System | `engine/render.py` (parallel segment compilation & cache) |
| Linker | `ffmpeg` (video concat + audio muxing) |

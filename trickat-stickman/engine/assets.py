"""Reusable character asset presets for Trickat StickMan.
Use in story.json cast via:  "cast": { "doc": { "preset": "scientist" } }
Any field in the preset can be overridden in the cast entry.
Saved characters from cast_library.json are automatically merged into ASSETS.
"""
import json, os

_LIB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cast_library.json")

_BUILTIN_ASSETS = {
    # ---------------------------------------------------------------- Narrators
    "narrator1": {
        "skin": "olive",
        "outfit": "suit",
        "color": "#2E3E66",
        "shirt": "#F4EFE2",
        "tie": "#C8242C",
        "hair": "short",
        "hair_col": "#1C1B22",
        "glasses": True,
    },
    "narrator2": {
        "skin": "fair",
        "outfit": "hoodie",
        "color": "#8E2A3C",
        "shirt": "#FFF6DC",
        "hair": "curly",
        "hair_col": "#2B221E",
    },

    # ----------------------------------------------------------------Requested Personas / Archetypes
    "scientist": {
        "skin": "light",
        "outfit": "labcoat",
        "color": "#F6F6F2",
        "shirt": "#D9E8F5",
        "tie": "#3B4660",
        "hair": "curly",
        "hair_col": "#D6D8DC",
        "glasses": True,
        "moustache": True,
    },
    "nietzsche": {
        "skin": "fair",
        "outfit": "suit",
        "color": "#2A2832",
        "shirt": "#F4EFE2",
        "tie": "#8A1C24",
        "bowtie": True,
        "hair": "slick",
        "hair_col": "#4A3628",
        "moustache": "walrus",
    },
    "ishowspeed": {
        "skin": "dark",
        "outfit": "tshirt",
        "color": "#C8242C",
        "hair": "curly",
        "hair_col": "#18161B",
        "headset": True,
    },
    "demon": {
        "skin": "#D94440",
        "outfit": "suit",
        "color": "#241E28",
        "shirt": "#3A1820",
        "tie": "#F2C14E",
        "hair": "none",
        "horns": True,
        "tail": "demon",
    },
    "angel": {
        "skin": "light",
        "outfit": "dress",
        "color": "#FBF8EE",
        "hair": "short",
        "hair_col": "#E6B84C",
        "halo": True,
        "wings": True,
    },
    "mrbeast": {
        "skin": "fair",
        "outfit": "hoodie",
        "color": "#2E86DE",
        "shirt": "#FFFFFF",
        "hair": "short",
        "hair_col": "#4E3A2B",
        "beard": True,
    },

    # ---------------------------------------------------------------- Extra Archetypes
    "king": {
        "skin": "tan",
        "outfit": "suit",
        "color": "#6A2C70",
        "shirt": "#FFF6DC",
        "tie": "#F2C14E",
        "hair": "short",
        "hair_col": "#3B2820",
        "beard": True,
        "crown": True,
    },
    "detective": {
        "skin": "tan",
        "outfit": "suit",
        "color": "#5C4D3C",
        "shirt": "#F4EFE2",
        "tie": "#2A2832",
        "hair": "short",
        "hair_col": "#2B221E",
        "hat": "fedora",
        "hat_col": "#4A3D2F",
    },
    "robot": {
        "skin": "#B0BEC5",
        "outfit": "sweater",
        "color": "#455A64",
        "hair": "none",
        "visor": True,
        "antenna": True,
    },
}

ASSETS = dict(_BUILTIN_ASSETS)


def reload_library():
    """Load saved stickmen from cast_library.json into ASSETS."""
    ASSETS.clear()
    ASSETS.update(_BUILTIN_ASSETS)
    if os.path.exists(_LIB_PATH):
        with open(_LIB_PATH, encoding="utf-8") as fh:
            data = json.load(fh)
        if isinstance(data, dict):
            ASSETS.update(data)
    return ASSETS


def save_cast_member(name, spec):
    """Save a canonical character look spec to cast_library.json under `name`."""
    lib = {}
    if os.path.exists(_LIB_PATH):
        with open(_LIB_PATH, encoding="utf-8") as fh:
            lib = json.load(fh)
    # Strip derived/internal shading keys so saved specs stay clean and readable
    clean = {k: v for k, v in spec.items() if k not in ("skin_d", "suit_d", "suit", "preset")}
    lib[name] = clean
    with open(_LIB_PATH, "w", encoding="utf-8") as fh:
        json.dump(lib, fh, indent=2, ensure_ascii=False)
    reload_library()
    return _LIB_PATH


reload_library()

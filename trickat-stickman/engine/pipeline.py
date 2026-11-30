"""Approval-gated production pipeline: cast sheet preview, saved cast library,
per-part approval tracking (work/pipeline.json), and status dashboard."""
import datetime, hashlib, json, math, os
import skia
from .kit import *
from .assets import save_cast_member, reload_library
from .render import SEGS, load_project, parts_info


def _now():
    return datetime.datetime.now().replace(microsecond=0).isoformat()


def _state_path(P):
    return os.path.join(P, "work", "pipeline.json")


def load_state(P):
    p = _state_path(P)
    if os.path.exists(p):
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    return {"cast_hash": None, "cast_approved": False, "parts": {}}


def save_state(P, st):
    os.makedirs(os.path.join(P, "work"), exist_ok=True)
    p = _state_path(P)
    with open(p + ".tmp", "w", encoding="utf-8") as fh:
        json.dump(st, fh, indent=2, ensure_ascii=False)
    os.replace(p + ".tmp", p)


def _md5(obj):
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.md5(raw.encode("utf-8")).hexdigest()[:12]


def cast_hash(story):
    return _md5(story.get("cast", {}))


def part_hash(story, idxs, tl=None):
    items = []
    shots = story.get("shots", [])
    for i in idxs:
        sp = shots[i] if i < len(shots) else {}
        f_rng = (tl.shots[i]["f0"], tl.shots[i]["f1"]) if tl and i < len(tl.shots) else None
        items.append((i, sp, f_rng))
    return _md5(items)


def sync_state(P, part_size=10):
    """Sync pipeline.json with story.json (and timing.json if present).
    Automatically invalidates approvals when cast or a part's shots change."""
    reload_library()
    story = json.load(open(os.path.join(P, "story.json"), encoding="utf-8"))
    st = load_state(P)
    ch = cast_hash(story)
    if st.get("cast_hash") != ch:
        if st.get("cast_approved"):
            print("Note: story.json['cast'] changed -> cast approval reset.")
        st["cast_hash"] = ch
        st["cast_approved"] = False
        st.pop("cast_approved_at", None)

    has_timing = os.path.exists(os.path.join(P, "timing.json"))
    tl = None
    pinfo = []
    if has_timing:
        _, tl, _ = load_project(P)
        pinfo = parts_info(P, part_size)
    else:
        n = len(story.get("shots", []))
        for k, s0 in enumerate(range(0, n, part_size), 1):
            idxs = list(range(s0, min(s0 + part_size, n)))
            pinfo.append(dict(part=k, shots=idxs, t0=0.0, t1=0.0, rendered=0))

    parts_st = st.setdefault("parts", {})
    valid_keys = set()
    for p in pinfo:
        pk = str(p["part"])
        valid_keys.add(pk)
        ph = part_hash(story, p["shots"], tl)
        cur = parts_st.get(pk, {})
        if cur.get("hash") != ph:
            if cur.get("approved"):
                print(f"Note: Part {pk} shots changed -> Part {pk} approval reset.")
            parts_st[pk] = {"hash": ph, "approved": False}
    for k in list(parts_st.keys()):
        if k not in valid_keys:
            del parts_st[k]

    save_state(P, st)
    return st, story, pinfo


def render_cast_sheet(P):
    """Render work/cast_sheet.png showing every character in story.json['cast']."""
    st, story, _ = sync_state(P)
    cast_raw = story.get("cast", {})
    if not cast_raw:
        raise SystemExit("story.json has no 'cast' entries.")

    names = list(cast_raw.keys())
    n = len(names)
    cols = min(4, max(1, n))
    rows = math.ceil(n / cols)
    cell_w, cell_h = 460, 440
    cw = max(960, cols * cell_w + 80)
    ch = rows * cell_h + 150

    buf, surf = np_surface(cw, ch)
    c = surf.getCanvas()
    c.drawPaint(fp('#F4EFE2'))
    for yy in range(0, ch, 28):
        c.drawLine(0, yy, cw, yy, ink(.3, '#D6C8A6', 50))

    title = story.get("title", os.path.basename(P))
    label(c, f"CAST LINEUP - {title}", 48, 72, 42, '#2A2832', font=MARKER, align='left', skew=0)
    approved = st.get("cast_approved", False)
    badge_txt = "APPROVED" if approved else "PENDING APPROVAL"
    badge_col = '#2E7D32' if approved else '#C8242C'
    rect(c, cw - 330, 26, cw - 40, 82, badge_col, 3, r=12)
    label(c, badge_txt, cw - 185, 66, 26, '#FFFFFF', font=MARKER, align='center', skew=0)

    for i, cid in enumerate(names):
        raw = cast_raw[cid]
        look = make_look(raw)
        col_i = i % cols
        row_i = i // cols
        cx = 40 + col_i * cell_w + cell_w // 2
        cy = 130 + row_i * cell_h + cell_h - 105

        # Card backdrop
        x0 = 40 + col_i * cell_w + 14
        y0 = 120 + row_i * cell_h + 10
        x1 = 40 + (col_i + 1) * cell_w - 14
        y1 = 120 + (row_i + 1) * cell_h - 14
        rect(c, x0, y0, x1, y1, '#FBF7EC', 2.5, r=16, v='#C9B996')

        if look.get("type") in ANIMALS:
            ANIMALS[look["type"]](c, cx, cy, s=0.68, face=0.25, color=look.get("color"), t=0.0, pose="idle", emotion="neutral")
            meta = f"animal: {look['type']}"
        else:
            eyes, mouth, brow, btilt, ex = EMOTIONS['confident']
            draw_char(c, cx, cy, 0.56, look, face=0.15, eyes=eyes, mouth=mouth,
                      brow=brow, brow_tilt=btilt, arms=('down', 'present'))
            parts_meta = [look.get('body', 'normal'), look.get('outfit', 'suit')]
            if raw.get('preset'):
                parts_meta.append(f"preset:{raw['preset']}")
            elif raw.get('seed') is not None:
                parts_meta.append(f"seed:{raw['seed']}")
            meta = " | ".join(parts_meta)

        label(c, cid, cx, y1 - 46, 30, INK, font=MARKER, align='center', skew=0)
        label(c, meta, cx, y1 - 18, 20, '#5A5248', align='center', skew=0)

    os.makedirs(os.path.join(P, "work"), exist_ok=True)
    out = os.path.join(P, "work", "cast_sheet.png")
    surf.makeImageSnapshot().save(out, skia.kPNG)
    print(f"cast sheet ({n} characters, {'APPROVED' if approved else 'PENDING'}) ->", out)
    return out


def save_cast_to_library(P, ids=None, alias=None):
    """Save cast member(s) from story.json['cast'] into cast_library.json."""
    story = json.load(open(os.path.join(P, "story.json"), encoding="utf-8"))
    cast_raw = story.get("cast", {})
    targets = ids if ids else list(cast_raw.keys())
    if alias and len(targets) != 1:
        raise SystemExit("--as ALIAS can only be used when saving a single character id.")
    saved = []
    lib_path = None
    for cid in targets:
        if cid not in cast_raw:
            raise SystemExit(f"unknown cast id '{cid}'. Available: {', '.join(cast_raw)}")
        look = make_look(cast_raw[cid])
        name = alias or cid
        lib_path = save_cast_member(name, look)
        saved.append(name)
    print(f"saved {len(saved)} character(s) ({', '.join(saved)}) ->", lib_path)
    return saved


def approve_cast(P, save=False):
    st, _, _ = sync_state(P)
    st["cast_approved"] = True
    st["cast_approved_at"] = _now()
    save_state(P, st)
    print(f"cast APPROVED (hash={st['cast_hash']})")
    if save:
        save_cast_to_library(P)


def approve_parts(P, part_nums=None, all_parts=False, part_size=10):
    st, _, pinfo = sync_state(P, part_size)
    if not pinfo:
        raise SystemExit("story.json has no shots yet.")
    valid = {p["part"] for p in pinfo}
    targets = sorted(valid) if all_parts else (part_nums or [])
    if not targets:
        raise SystemExit("specify --part N (or 'all') to approve shots.")
    for pn in targets:
        if pn not in valid:
            raise SystemExit(f"unknown part {pn} (valid: 1..{max(valid)})")
        pk = str(pn)
        st["parts"][pk]["approved"] = True
        st["parts"][pk]["approved_at"] = _now()
    save_state(P, st)
    print(f"approved part(s): {', '.join(map(str, targets))}")


def check_gates(P, part_nums=None, part_size=10, force=False):
    """Verify cast + target parts are approved before rendering (unless force=True)."""
    st, _, pinfo = sync_state(P, part_size)
    if force:
        return True
    missing = []
    if not st.get("cast_approved"):
        missing.append(f"Cast not approved. Run:\n  python -m engine cast \"{P}\"\n  python -m engine approve \"{P}\" cast")
    targets = part_nums if part_nums is not None else [p["part"] for p in pinfo]
    unapproved = [pn for pn in targets if not st["parts"].get(str(pn), {}).get("approved")]
    if unapproved:
        pstr = ",".join(map(str, unapproved))
        missing.append(f"Part(s) not approved: {unapproved}. Run:\n  python -m engine stills \"{P}\" --part {pstr}\n  python -m engine approve \"{P}\" --part {pstr}")
    if missing:
        raise SystemExit("PIPELINE GATE BLOCKED:\n" + "\n".join(missing) + "\n(Or pass --force to bypass approval gates.)")
    return True


def print_status(P, part_size=10):
    st, story, pinfo = sync_state(P, part_size)
    has_timing = os.path.exists(os.path.join(P, "timing.json"))
    print(f"Project: {story.get('title', os.path.basename(P))} ({P})")
    print(f"Timing : {'READY (timing.json)' if has_timing else 'MISSING (run srt or align)'}")
    c_stat = "APPROVED" if st.get("cast_approved") else "PENDING"
    print(f"Cast   : {len(story.get('cast', {}))} character(s) [{c_stat}] (hash={st.get('cast_hash')})")
    if not pinfo:
        print("Shots  : 0")
        return
    print(f"Parts  : {len(pinfo)} (part_size={part_size})")
    for p in pinfo:
        pn = p["part"]
        idxs = p["shots"]
        ap = "APPROVED" if st["parts"].get(str(pn), {}).get("approved") else "PENDING "
        t_info = f"{p['t0']:6.1f}-{p['t1']:6.1f}s" if has_timing else "  no timing  "
        print(f"  Part {pn:2d}: shots {idxs[0]:3d}-{idxs[-1]:3d} ({len(idxs):2d}) | {t_info} | {ap} | rendered {p['rendered']:2d}/{len(idxs)}")

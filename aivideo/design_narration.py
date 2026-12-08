"""design_narration.py — narration/design coordinator.

The narration track (TTS) reads scene.narration verbatim.  For rich v2 designs
each beat must carry exactly its own sentence — no overlap, no repetition.

This module:
  1. DETECTS which studio design will render the scene.
  2. SHAPES the narration: returns a list of beat strings (one per animated
     step) stored on scene.visual["_beat_narration"].  The scene.narration is
     set to those beats joined with spaces for the TTS track.
  3. LOCKS the design on scene.visual["design_lock"] so the render-time
     dispatcher stays on the same design.

The dispatcher reads scene.visual["_beat_narration"] if present and assigns
each chunk to the matching step, so narration and animation are always in sync.
"""
import re

_DESIGN_LOCK_KEY = "design_lock"


# ── 1. detection ─────────────────────────────────────────────────────────────

def detect_design(scene) -> str:
    """Run the real dispatcher and classify the design it chose."""
    from .desktop_lesson import desktop_steps, _intro_type
    try:
        if getattr(scene, "kind", "") == "title" or \
           (scene.visual or {}).get("intro_slide"):
            return "intro-" + _intro_type(scene).replace("intro-", "")
        steps = desktop_steps(scene)
    except Exception:
        return "unknown"
    if not steps:
        return "unknown"
    first = steps[0]
    hero_c = (first.get("hero") or {}).get("c", "")
    if hero_c == "dz des-vscode":  return "design-vscode"
    if hero_c == "dz des-split":   return "design-split"
    if hero_c == "dz des-tree":    return "design-paths"
    if hero_c == "dz des-count":   return "design-countdown"
    if any(s.get("cd") for s in steps): return "design-countdown"
    # 4-beat browser-server: wb board with bd net + say-only beats after
    if first.get("win") == "wb" and any(d and d[0] in {"net", "bs_model"} for d in first.get("bd", [])) and \
       len(steps) >= 3 and all(not s.get("win") for s in steps[1:]):
        return "browser-server"
    if first.get("win") == "wb":
        return "whiteboard"
    if first.get("win") == "tm":   return "terminal"
    if first.get("win") == "vs":   return "code-editor"
    if first.get("win") == "xw":   return "tool-window"
    if first.get("doc"):           return "document"
    if first.get("win") == "br":   return "browser"
    if first.get("win") == "dt":   return "devtools"
    card = first.get("card") or {}
    k = card.get("k", "")
    if k == "form":
        rows = card.get("r", [])
        return "icon-list" if any(":icb" in r or ":file:" in r or
                                  ":terminal:" in r for r in rows) else "form-card"
    return f"card-{k}" if k else "unknown"


# ── 2. shapers ───────────────────────────────────────────────────────────────

def _context_tail(narration, keep=1):
    """A condensed tail of the narration to preserve teaching content not covered by beats."""
    sents = [s for s in re.split(r"(?<=[.!?])\s+", (narration or "").strip())
             if len(s.split()) > 4]
    sents = [s for s in sents if not re.match(r"^[a-z /.-]+:\s*$", s, re.I)]
    return " ".join(sents[-keep:]) if sents else ""


def _uniq(sents):
    """Remove duplicate sentences (content, not identity) from a list."""
    seen, out = set(), []
    for s in sents:
        key = re.sub(r"\s+", " ", s.lower().strip())
        if key not in seen:
            seen.add(key)
            out.append(s)
    return out


def _split_sents(text):
    """Split into sentences, strip short fragments."""
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", (text or "").strip())
            if len(s.split()) > 3]


# ── 2. shapers  (each returns a LIST of beat strings) ────────────────────────

def _shape_vscode(scene) -> list:
    """One beat per VS Code region, extracted from the scene narration."""
    from .desktop_lesson import _REGION_ALIASES
    from .design_stage import _VSCODE_REGION_DEFAULT_NOTES as _REGION_DEFAULT_NOTES
    n     = scene.narration or ""
    sents = _split_sents(n)
    cn    = (scene.visual or {}).get("concept_name") or scene.title or ""

    # Map each region key → the sentence from narration that mentions it
    region_sents = {}
    for key, pat in _REGION_ALIASES:
        m = [s for s in sents if pat.search(s)]
        if m and key not in region_sents:
            region_sents[key] = m[0]

    tool_m = re.search(r"\b(VS Code|Visual Studio Code|the editor|the IDE)\b",
                       n + " " + cn, re.I)
    opener = (f"This is {tool_m.group(1)}. " if tool_m else "This is your coding environment. ") \
             + "Let's tour the parts you will use."
    beats  = [opener]
    seen   = set()
    used   = set()
    for key, _ in _REGION_ALIASES:
        if key in seen:
            continue
        seen.add(key)
        if key in region_sents and region_sents[key] not in used:
            beats.append(region_sents[key])
            used.add(region_sents[key])
        elif key in region_sents and key in _REGION_DEFAULT_NOTES:
            # Narration didn't give this region its own sentence — use the
            # generic teaching line for it (about the region, not the lesson)
            beats.append(_REGION_DEFAULT_NOTES[key])
    tail = _context_tail(n)
    if tail:
        beats.append(tail)
    return _uniq(beats)


def _shape_paths(scene) -> list:
    """Five beats matching the 5-step path-tree reveal."""
    n     = scene.narration or ""
    sents = _split_sents(n)

    def pick(patterns, fallback):
        for pat in patterns:
            s = next((x for x in sents if re.search(pat, x, re.I)), None)
            if s:
                return s
        return fallback

    b0 = pick([r"folder|tree|project|structure"],  sents[0] if sents else "Here is the project folder structure.")
    b1 = pick([r"editing|working|source|from"],     "You are working in one file.")
    b2 = pick([r"route|up|down|across|navigate"],  "The route goes up out of this folder, then down into the next one.")
    b3 = pick([r"piece|part|segment|step"],        "Each move becomes one piece of the path.")
    b4 = pick([r"write|type|put|place|code"],      "Put the pieces together and write the path in your code.")
    tail = _context_tail(n)
    beats = [b0, b1, b2, b3, b4]
    if tail:
        beats.append(tail)
    return _uniq(beats)


def _shape_split(scene) -> list:
    """Three-four beats: hook → left panel → right panel → optional footer."""
    n     = scene.narration or ""
    sents = _split_sents(n)
    if not sents:
        return [n]

    left_sents  = [s for s in sents if re.search(
        r"\bon the left\b|\bwhat you see\b|\bbefore\b|\bwithout\b|\bappears?\b", s, re.I)]
    right_sents = [s for s in sents if re.search(
        r"\bon the right\b|\bwhat (really )?(happens?|is happening)\b"
        r"|\bafter\b|\bactually\b|\breally\b|\bbehind\b", s, re.I)]
    if not left_sents:  left_sents  = sents[:max(1, len(sents)//2)]
    if not right_sents: right_sents = sents[max(1, len(sents)//2):]
    footer = sents[-1] if len(sents) >= 4 else ""

    beats = [sents[0], " ".join(left_sents[:3]), " ".join(right_sents[:3])]
    if footer and footer not in " ".join(beats[:3]):
        beats.append(footer)
    return _uniq(beats)


def _shape_countdown(scene) -> list:
    """Three beats: pause-intro → hints/clock → answer reveal."""
    n     = scene.narration or ""
    sents = _split_sents(n)
    if not sents:
        return [n]

    intro  = next((s for s in sents if re.search(
        r"pause|try|attempt|your turn|challenge", s, re.I)), sents[0])
    hints  = [s for s in sents if re.search(
        r"^\s*(open|create|make|type|run|add|write|set|use|move|mkdir|touch|cd)\b", s, re.I)][:4]
    clock  = next((s for s in sents if re.search(r"clock|timer|second|time", s, re.I)),
                  "The clock starts now.")
    answer = next((s for s in sents if re.search(
        r"one way|answer|solution|here is how", s, re.I)), "")

    beats = [intro, " ".join(hints) if hints else clock]
    if hints:
        beats.append(clock)
    if answer:
        beats.append(answer)
    return _uniq(beats)


def _shape_browser_server(scene) -> list:
    """Four beats matching the 4-step network board animation."""
    from .design_stage import _extract_url, _extract_http_method, _extract_path_target
    n     = scene.narration or ""
    sents = _split_sents(n)
    if not sents:
        return [n]

    url    = _extract_url(n, fallback="the address")
    method = _extract_http_method(n)

    def pick(patterns, fallback):
        for pat in patterns:
            s = next((x for x in sents if re.search(pat, x, re.I)), None)
            if s:
                return s
        return fallback

    b0 = pick([r"\bbrowser\b.*\bask\b|\bclient\b|\btype.*address|\bask\b"],
              sents[0])
    b1 = pick([r"\bsends?\b.*request|\bGET\b|\bPOST\b|\brequest\b.*sent"],
              f"The browser sends a {method} request to {url}.")
    b2 = pick([r"\bserver\b.*(finds?|looks?|processes?|handles?|returns?)"],
              "The server finds the file and prepares a response.")
    b3 = pick([r"\bresponse\b|\bsends?\s+back\b|\breturns?\b|\bdraws?\b|\brender\b"],
              "The server sends a response and the browser draws the page.")
    tail = _context_tail(n)
    beats = [b0, b1, b2, b3]
    if tail and tail not in " ".join(beats):
        beats.append(tail)
    return _uniq(beats)


_SHAPERS = {
    "design-vscode":    _shape_vscode,
    "design-paths":     _shape_paths,
    "design-split":     _shape_split,
    "design-countdown": _shape_countdown,
    "browser-server":   _shape_browser_server,
}


# ── 3. coordination ──────────────────────────────────────────────────────────

def coordinate_scene(scene):
    """Shape one scene's narration to its design and lock the design.

    The shaper returns a LIST of beat strings — one per animated step.
    We store that list on visual["_beat_narration"] (consumed by the
    dispatcher) and set scene.narration to the beats joined, for TTS.
    """
    from .desktop_lesson import desktop_steps, _assign_beat_says
    design = detect_design(scene)
    if (scene.visual or {}).get("desktop_steps"):
        return design
    if design in _SHAPERS:
        # Resolve visual evidence before changing the words used to select it.
        selected_steps = desktop_steps(scene)
        original = _split_sents(scene.narration or "")
        beats = _SHAPERS[design](scene)
        # Keep examples and qualifications that a short reveal script omitted.
        spoken = " ".join(beats).casefold()
        beats.extend(sentence for sentence in original if sentence.casefold() not in spoken)
        # Beats must be non-empty strings; drop blanks
        beats = [b.strip() for b in beats if b and b.strip()]
        total_words = sum(len(b.split()) for b in beats)
        if beats and total_words >= 8:
            scene.visual = scene.visual or {}
            scene.visual["_beat_narration"] = beats
            scene.visual.setdefault(_DESIGN_LOCK_KEY, design)
            scene.narration = " ".join(beats)
            _assign_beat_says(scene, selected_steps)
            scene.visual["desktop_steps"] = selected_steps
            return design
    return design


_INTRO_ROTATION = ["intro-today", "intro-words", "intro-picture", "intro-course"]


def _shape_intro(scene, itype, concepts=None) -> str:
    """Rewrite the hook narration so the words match the intro design.
    ``concepts`` are the lesson's concept names (explain-scene titles)."""
    n     = scene.narration or ""
    title = scene.title or ""
    visual = scene.visual or {}
    concepts = concepts or []
    outcomes = visual.get("learning_outcomes") or [
        s for s in re.split(r"(?<=[.!?])\s+", n)
        if re.search(r"\b(you will|create|use|build|explain|run|confirm)\b", s, re.I)
    ][:4]

    if itype == "intro-words":
        # one big word per lesson concept, split compound names, capped at 5
        raw = []
        for c in concepts[:5]:
            for part in re.split(r"[/,]", c):
                part = part.strip()
                if 1 < len(part.split()) <= 4 or part:
                    raw.append(part)
        words = [w.rstrip(" .") + "." for w in raw if w][:5] or \
                [p.strip().rstrip(" .") + "." for p in re.split(r"[,&/]", title) if p.strip()][:5]
        foot = (outcomes[0].split(";")[0].strip().rstrip(".") if outcomes
                else "These ideas, one lesson.")
        return " ".join(words) + f" {foot}. Today you learn all of them."

    if itype == "intro-picture":
        from .desktop_lesson import _ICON_WORDS
        # pick an icon per concept so the picture row matches the teaching
        symbols = []
        for c in concepts[:4]:
            k = next((key for key, pat in _ICON_WORDS if pat.search(c)), None)
            if k and k not in symbols:
                symbols.append(k)
        symbols = symbols[:4] or ["browser", "server", "folder"]
        chain = ", then ".join(symbols)
        first = outcomes[0] if outcomes else "you will build something real"
        first = first[0].lower() + first[1:] if first else ""
        return (f"Today's lesson is a journey: {chain} — each idea builds on the last. "
                f"By the end, {first}")

    if itype == "intro-course":
        course = visual.get("course_name", "Web Development Foundations")
        code   = visual.get("lesson_code", "")
        first  = outcomes[0] if outcomes else "you will build something real"
        first  = first[0].lower() + first[1:] if first else ""
        return (f"Welcome to {course}. "
                + (f"This is lesson {code}. " if code else "")
                + f"{title}. By the end of today, {first}")

    # intro-today: keep the objectives-shaped narration as-is
    return n


def coordinate_plan(plan):
    """Coordinate every scene in a built plan.

    Title/hook scenes get a rotating intro type (today / words / picture /
    course) so the course uses every intro design, and the hook narration is
    reshaped to match.  Concept scenes get design-shaped narration + a lock.
    """
    m = re.match(r"L(\d+)", plan.topic or "")
    lesson_idx = int(m.group(1)) if m else 1
    intro_type = _INTRO_ROTATION[(lesson_idx - 1) % len(_INTRO_ROTATION)]
    # the lesson's concept names feed the words/picture intro designs
    concepts = [s.title for s in plan.scenes
                if getattr(s, "teaching_role", "") == "explain"
                and not s.title.lower().startswith(("quick", "glossary"))]
    for scene in plan.scenes:
        if getattr(scene, "kind", "") == "title":
            if scene.visual is None:
                scene.visual = {}
            if m:
                scene.visual.setdefault("lesson_code", m.group(0))
                scene.visual.setdefault("brand", "CodeLaunch")
            scene.visual.setdefault("intro_override", intro_type)
            # feed the slide builders the concept-derived words/symbols
            intro_words = []
            for c in concepts[:5]:
                for part in re.split(r"[/,]", c):
                    part = part.strip()
                    if part:
                        intro_words.append(part)
            (scene.visual or {}).setdefault("intro_words",
                                            intro_words[:5] or [])
            from .desktop_lesson import _ICON_WORDS as _IW
            symbols = []
            for c in concepts[:4]:
                k = next((key for key, pat in _IW if pat.search(c)), None)
                if k and k not in symbols:
                    symbols.append(k)
            (scene.visual or {}).setdefault(
                "intro_symbols", symbols[:4] or ["browser", "server", "folder"])
            scene.narration = _shape_intro(scene, scene.visual["intro_override"], concepts=concepts)
            continue          # intro narration shaped above
        coordinate_scene(scene)
    # Verify: after shaping, the dispatcher still lands on the locked design
    ok, drifted = 0, []
    for scene in plan.scenes:
        if not (scene.visual or {}).get(_DESIGN_LOCK_KEY):
            continue
        again = detect_design(scene)
        if again == scene.visual[_DESIGN_LOCK_KEY]:
            ok += 1
        else:
            drifted.append((scene.title, scene.visual[_DESIGN_LOCK_KEY], again))
    return intro_type, ok, drifted

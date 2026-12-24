"""Extract reusable, blankable design templates from the local design library.

The index stores structure and slot names, not authored narration.  A template
can be filled through :func:`instantiate_template`; source styling remains
associated with its owning player because authored windows rely on that CSS.
"""

from __future__ import annotations

from html import escape
import hashlib
import json
import os
from pathlib import Path
import re
from typing import Any

from .source_design_bridge import _custom_design_sources, _source_paths


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INDEX = ROOT / "visual_library" / "design_templates" / "index.json"
V28_INDEX = ROOT / "aivideo" / "designs_v28" / "studio_library.json"
_SLOT = re.compile(r"\{\{slot:(s\d{4})\}\}")
_COMMON_UI_LABELS = {
    "file", "edit", "selection", "view", "go", "run", "terminal", "help",
    "explorer", "problems", "output", "debug console", "extensions",
    "file explorer", "open folder", "this pc", "name", "type", "today",
    "browser", "back", "forward", "refresh", "search", "settings",
}
INDEX_SCHEMA_VERSION = 2
_LIBRARY_CACHE: dict[str, tuple[int, dict[str, Any]]] = {}
_TEMPLATE_CACHE: dict[tuple[str, int], dict[str, dict[str, Any]]] = {}


def _source_files() -> list[tuple[str, Path]]:
    sources = [(player, path) for player, path in _source_paths().items()
               if path is not None and path.is_file()]
    sources.extend((player, path) for player, path in _custom_design_sources()
                   if path.is_file())
    unique: dict[tuple[str, str], tuple[str, Path]] = {}
    for player, path in sources:
        unique[(player, str(path.resolve()))] = (player, path.resolve())
    return list(unique.values())


def _fingerprints() -> dict[str, dict[str, Any]]:
    paths = _source_files()
    paths.append(("v28", V28_INDEX))
    result = {}
    root = ROOT.resolve()
    for player, path in paths:
        try:
            stat = path.stat()
            digest = hashlib.sha256()
            with path.open("rb") as source:
                for chunk in iter(lambda: source.read(1024 * 1024), b""):
                    digest.update(chunk)
        except OSError:
            continue
        resolved = path.resolve()
        try:
            portable_path = resolved.relative_to(root).as_posix()
        except ValueError:
            portable_path = str(resolved)
        result[f"{player}:{portable_path}"] = {
            "sha256": digest.hexdigest(), "size": stat.st_size,
        }
    return result


def _renderer_contract(row: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, str]]]:
    """Retain editable general-player records and their renderer family."""
    slots: list[dict[str, str]] = []

    def blank(value: Any, path: str) -> Any:
        if isinstance(value, str):
            identifier = f"s{len(slots):04d}"
            slots.append({"id": identifier, "field": path, "kind": "text",
                          "source_length": len(value), "default": ""})
            return f"{{{{slot:{identifier}}}}}"
        if isinstance(value, list):
            return [blank(item, f"{path}.{index}") for index, item in enumerate(value)]
        if isinstance(value, dict):
            return {str(key): blank(item, f"{path}.{key}")
                    for key, item in value.items()}
        return value

    fields = {}
    for key, value in row.items():
        if key in {"id", "title", "say", "subj", "ill", "type"}:
            continue
        if isinstance(value, (str, int, float, bool, list, dict)):
            fields[key] = blank(value, key)
    return ({"renderer": str(row.get("type") or "general"), "fields": fields,
             "subject_editing_rule_available": bool(str(row.get("subj") or "").strip()),
             "illustration_brief_available": bool(str(row.get("ill") or "").strip())}, slots)


def _semantic_surfaces(value: str) -> list[str]:
    text = str(value or "").casefold()
    patterns = {
        "diagram": r"diagram|flow|relationship map|concept map|system model|architecture|flowchart|node and edge|data shape",
        "browser": r"browser|web page|url|http request|http response",
        "editor": r"editor|source code|code file|html|css|javascript|terminal command",
        "terminal": r"terminal|shell command|command line|console output",
        "file_explorer": r"file explorer|folder tree|directory structure|project files",
        "timeline": r"timeline|chronolog|sequence of events",
        "comparison": r"compare|comparison|versus|difference between",
        "question": r"predict|question|quiz|check your understanding|practice task",
    }
    return [name for name, pattern in patterns.items() if re.search(pattern, text)]


def _blank_fragment(fragment: str) -> tuple[str, list[dict[str, str]]]:
    """Replace rendered text and accessible labels with editable safe slots."""
    try:
        from bs4 import BeautifulSoup, Comment, NavigableString
    except ImportError as exc:  # pragma: no cover - deployment diagnostic
        raise RuntimeError("BeautifulSoup is required to extract editable design templates") from exc
    soup = BeautifulSoup(fragment, "html.parser")
    slots: list[dict[str, str]] = []

    def slot(value: str, kind: str, context: list[str]) -> str:
        token = f"{{{{slot:s{len(slots):04d}}}}}"
        slots.append({"id": f"s{len(slots):04d}", "kind": kind,
                      "source_length": len(value), "context": context, "default": ""})
        return token

    def context_for(element: Any) -> list[str]:
        result = []
        current = element
        while current and getattr(current, "name", None) and len(result) < 4:
            label = current.name
            if current.get("id"):
                label += f"#{current.get('id')}"
            classes = current.get("class") or []
            if classes:
                label += "." + ".".join(str(item) for item in classes[:4])
            result.append(label)
            current = current.parent
        return result

    for node in list(soup.find_all(string=True)):
        if isinstance(node, Comment) or not str(node).strip():
            continue
        if node.parent and node.parent.name in {"script", "style"}:
            continue
        chrome_context = []
        current = node.parent
        while current and getattr(current, "name", None):
            chrome_context.extend(current.get("class") or [])
            if current.get("id"):
                chrome_context.append(str(current.get("id")))
            current = current.parent
        if any(re.search(r"(?:^|[-_])(nav|toolbar|tab|chrome|controls?|dots?|fi)(?:$|[-_])", str(token), re.I)
               for token in chrome_context):
            continue
        if str(node).strip().casefold() in _COMMON_UI_LABELS:
            continue
        node.replace_with(NavigableString(slot(str(node), "text", context_for(node.parent))))
    for element in soup.find_all(True):
        for attr in ("title", "aria-label", "placeholder", "alt", "value"):
            value = element.attrs.get(attr)
            if isinstance(value, str) and value.strip():
                element.attrs[attr] = slot(value, f"attribute:{attr}", context_for(element))
    return str(soup), slots


def extract_library(*, index_path: str | Path = DEFAULT_INDEX) -> dict[str, Any]:
    """Capture all runtime authored scenes plus general and v28 templates."""
    templates: list[dict[str, Any]] = []
    renderer_templates: dict[str, dict[str, Any]] = {}
    player_runtimes: dict[str, dict[str, Any]] = {}
    paths = _source_files()
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sync_playwright = None

    for player, path in paths:
        if path is None or not path.is_file():
            continue
        if player in {"v68", "v41"} and sync_playwright:
            try:
                with sync_playwright() as playwright:
                    browser = playwright.chromium.launch(headless=True)
                    page = browser.new_page()
                    page.goto(path.resolve().as_uri(), wait_until="load")
                    page.wait_for_function("window.engine && window.engine.scenes")
                    rows = page.evaluate("""() => SC.map(scene => ({
                      id:scene.id,name:scene.name,apps:scene.apps||[],html:scene.html||'',
                      semanticText:[scene.name,scene.say].join(' '),
                      motionSteps:(scene.steps||[]).map(step=>({
                        at:Number(step.a||0), hasAction:!!step.fn, hasTextReveal:!!step.sel,
                        targetHints:String(step.fn||'').match(/#[A-Za-z][\\w-]*/g)||[]
                      }))
                    }))""")
                    styles = page.locator("style").all_text_contents()
                    browser.close()
                player_runtimes[player] = {"stylesheet": "\n".join(styles),
                                           "viewport": {"width": 1280, "height": 720},
                                           "scene_container": "#sc", "taskbar_included": False}
                for row in rows:
                    blank, slots = _blank_fragment(str(row.get("html") or ""))
                    templates.append({
                        "id": f"{player}:{row.get('id')}", "player": player,
                        "source_file": str(path), "scene_id": row.get("id"),
                        "name": row.get("name") or "", "surfaces": row.get("apps") or [],
                        "semantic_surfaces": _semantic_surfaces(row.get("semanticText") or ""),
                        "template_kind": "authored_scene_fragment",
                        "html_template": blank, "slots": slots,
                        "motion_steps": row.get("motionSteps") or [],
                        "editable": True,
                    })
                continue
            except Exception as exc:
                runtime_error = f"runtime extraction failed: {type(exc).__name__}: {exc}"
            else:
                runtime_error = ""
        else:
            runtime_error = ""

        # Extract each general scene through the actual renderer, so every
        # record has a blankable DOM fragment. The per-type profile records
        # the shared renderer grammar without copying lesson text.
        try:
            source = path.read_text(encoding="utf-8", errors="replace")
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(headless=True)
                page = browser.new_page(viewport={"width": 1280, "height": 720})
                page.goto(path.resolve().as_uri(), wait_until="load")
                rows = page.evaluate("""() => DATA.map(scene => {
                  const render=(R[scene.type]||R.recap)(scene);
                  return {id:scene.id,title:scene.title,type:scene.type,html:render.html||'',
                    apps:(TY[scene.type]?.a||'').split(',').filter(Boolean),
                    semanticText:[scene.title,scene.say,scene.subj,scene.ill,scene.type].join(' '),
                    steps:(render.st||[]).map(step=>({at:Number(step.a||0),hasAction:!!step.fn,
                      targetHints:String(step.fn||'').match(/#[A-Za-z][\\w-]*/g)||[]}))};
                })""")
                styles = page.locator("style").all_text_contents()
                browser.close()
            player_runtimes[player] = {"stylesheet": "\n".join(styles),
                                       "viewport": {"width": 1280, "height": 720},
                                       "scene_container": "#sc", "taskbar_included": False}
        except (OSError, json.JSONDecodeError):
            rows = []
        for row in rows:
            blank, slots = _blank_fragment(str(row.get("html") or ""))
            renderer = str(row.get("type") or "general")
            renderer_id = f"{player}:renderer:{renderer}"
            if renderer_id not in renderer_templates:
                try:
                    from .design_grammar import learn_scene_profile
                    profile = learn_scene_profile(path, player, str(row.get("id") or ""))
                except Exception as exc:
                    profile = {"available": False,
                               "reason": f"profile_extraction_failed:{type(exc).__name__}"}
                renderer_templates[renderer_id] = {
                    "id": renderer_id, "player": player,
                    "renderer": renderer,
                    "source_file": str(path), "component_profile": profile,
                    "editable": bool(profile.get("available")),
                }
            templates.append({
                "id": f"{player}:{row.get('id')}", "player": player,
                "source_file": str(path), "scene_id": row.get("id"),
                "name": row.get("title") or "",
                "surfaces": sorted(set(row.get("apps") or []) | set(re.findall(
                    r"data-app=['\"]([^'\"]+)", str(row.get("html") or "")))),
                "semantic_surfaces": _semantic_surfaces(row.get("semanticText") or ""),
                "template_kind": "general_scene_fragment",
                "renderer_contract": {"renderer": renderer,
                                      "renderer_template_id": renderer_id},
                "html_template": blank, "slots": slots,
                "motion_steps": row.get("steps") or [],
                "editable": True,
            })
        if runtime_error:
            templates.append({"id": f"{player}:extraction-status", "player": player,
                              "template_kind": "extraction_status", "editable": False,
                              "reason": runtime_error})

    try:
        v28 = json.loads(V28_INDEX.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        v28 = {}
    for row in v28.get("templates", []):
        fields = []
        for field in row.get("fields", []):
            if not isinstance(field, dict):
                continue
            fields.append({key: value for key, value in field.items() if key != "default"})
        templates.append({
            "id": f"v28:{row.get('id')}", "player": "v28",
            "source_file": str(V28_INDEX), "scene_id": row.get("id"),
            "name": row.get("name") or "", "surfaces": row.get("surfaces", []),
            "template_kind": "v28_registered_template",
            "renderer_contract": {"group": row.get("group"),
                                   "fields": fields,
                                   "html_module": row.get("module") or row.get("file")},
            "editable": True,
        })

    payload = {"schema_version": INDEX_SCHEMA_VERSION, "template_count": len(templates),
               "players": sorted({item["player"] for item in templates}),
               "renderer_templates": list(renderer_templates.values()),
               "player_runtimes": player_runtimes,
               "source_fingerprints": _fingerprints(),
               "templates": templates}
    target = Path(index_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return payload


def load_library(index_path: str | Path = DEFAULT_INDEX) -> dict[str, Any]:
    target = Path(index_path)
    key = str(target.resolve())
    try:
        stamp = target.stat().st_mtime_ns
        cached = _LIBRARY_CACHE.get(key)
        if cached and cached[0] == stamp:
            return cached[1]
        payload = json.loads(target.read_text(encoding="utf-8"))
        if (payload.get("schema_version") != INDEX_SCHEMA_VERSION
                or payload.get("source_fingerprints") != _fingerprints()):
            payload = extract_library(index_path=target)
            stamp = target.stat().st_mtime_ns
        _LIBRARY_CACHE[key] = (stamp, payload)
        return payload
    except (OSError, json.JSONDecodeError):
        return extract_library(index_path=index_path)


def get_template(player: str, scene_id: str,
                 index_path: str | Path = DEFAULT_INDEX) -> dict[str, Any] | None:
    target = Path(index_path)
    payload = load_library(target)
    try:
        stamp = target.stat().st_mtime_ns
    except OSError:
        stamp = 0
    key = (str(target.resolve()), stamp)
    by_id = _TEMPLATE_CACHE.get(key)
    if by_id is None:
        by_id = {item.get("id"): item for item in payload.get("templates", [])}
        _TEMPLATE_CACHE.clear()
        _TEMPLATE_CACHE[key] = by_id
    template = by_id.get(f"{player}:{scene_id}")
    if template and os.environ.get("AIVIDEO_CANVAS_EDITS_FILE"):
        from .canvas_design_bridge import apply_canvas_export, load_canvas_export
        export = load_canvas_export()
        if export:
            return apply_canvas_export(template, export, scene_id=scene_id)
    return template


def instantiate_template(template: dict[str, Any], values: dict[str, Any]) -> str:
    """Fill a blank authored fragment while HTML-escaping supplied content."""
    html_template = str(template.get("html_template") or "")
    for item in template.get("slots", []):
        key = str(item.get("id") or "")
        raw = str(values.get(key, item.get("default", "")))
        if item.get("kind") == "text" and raw:
            # Adjacent source text nodes often relied on whitespace in the
            # original lesson strings. Keep separate filled slots readable.
            raw = f" {raw.strip()} "
        replacement = escape(raw, quote=True)
        html_template = html_template.replace(f"{{{{slot:{key}}}}}", replacement)
    return html_template


def ground_template_slots(template: dict[str, Any], *, title: str,
                          narration: str, evidence: list[str] | tuple[str, ...] = ()) -> dict[str, str]:
    """Assign source-backed title/fact phrases to compatible editable slots.

    Each evidence phrase is used at most once. Unknown decorative slots stay
    empty instead of being filled with invented labels or repeated prose.
    """
    from .adaptive_presentation import _sentences

    def normalized(value: str) -> str:
        return re.sub(r"[^\w]+", " ", str(value).casefold()).strip()

    facts = []
    seen_facts: set[str] = set()
    for item in evidence:
        phrase = str(item).strip()
        key = normalized(phrase)
        if phrase and key not in seen_facts:
            facts.append(phrase)
            seen_facts.add(key)
    for sentence in _sentences(narration):
        sentence = sentence.strip()
        sentence_key = normalized(sentence)
        if sentence and sentence_key not in seen_facts:
            facts.append(sentence)
            seen_facts.add(sentence_key)
        for clause in re.split(
            r"\s*(?:;|,|\band\b|\bwhile\b|\bso\b|\bthat\b|\bwhich\b|\bbecause\b|\bbut\b)\s*",
            sentence, flags=re.I,
        ):
            clause = clause.strip(" .:;,-")
            clause_key = normalized(clause)
            if 1 <= len(clause.split()) <= 8 and clause_key not in seen_facts:
                facts.append(clause)
                seen_facts.add(clause_key)
    values: dict[str, str] = {}
    used: set[int] = set()
    heading_used = False
    for slot in template.get("slots", []):
        slot_id = str(slot.get("id") or "")
        context = " ".join(str(item) for item in slot.get("context", [])).casefold()
        kind = str(slot.get("kind") or "")
        if kind.startswith("attribute:") and "aria-label" not in kind and "alt" not in kind:
            continue
        if any(term in context for term in (".menu", ".toolbar", ".tab")):
            continue
        if not heading_used and any(term in context for term in ("h1", "h2", ".title", ".heading")):
            values[slot_id] = title
            heading_used = True
            continue
        if not any(term in context for term in (".rv", ".body", ".page", ".ed", ".term", ".content", "[data-app")):
            continue
        candidate = next((index for index, phrase in enumerate(facts)
                          if index not in used and phrase), None)
        if candidate is not None:
            values[slot_id] = facts[candidate]
            used.add(candidate)
    if not heading_used:
        first = next((slot for slot in template.get("slots", [])
                      if slot.get("kind") == "text"), None)
        if first:
            values[str(first.get("id"))] = title
    return values


def slot_fill_report(template: dict[str, Any], values: dict[str, str]) -> dict[str, Any]:
    """Measure grounded coverage and reject text that cannot fit donor slots."""
    eligible = []
    for slot in template.get("slots", []):
        context = " ".join(str(item) for item in slot.get("context", [])).casefold()
        kind = str(slot.get("kind") or "")
        if (kind == "text" and not any(token in context for token in (".menu", ".toolbar", ".tab"))
                and any(token in context for token in
                        (".rv", ".body", ".page", ".ed", ".term", ".content"))):
            eligible.append(slot)
    filled = [slot for slot in eligible if str(values.get(str(slot.get("id")), "")).strip()]
    overflow = []
    for slot in filled:
        value = str(values.get(str(slot.get("id")), "")).strip()
        source_length = max(0, int(slot.get("source_length") or 0))
        # The donor text length is a rough proxy for the designed slot's
        # capacity. Never force a substantially longer phrase into it.
        capacity = max(18, round(source_length * 1.4))
        if len(value) > capacity:
            overflow.append({"slot": str(slot.get("id")),
                             "source_length": source_length,
                             "assigned_length": len(value),
                             "capacity": capacity})
    return {"eligible_content_slots": len(eligible), "grounded_content_slots": len(filled),
            "coverage": round(len(filled) / len(eligible), 3) if eligible else 0.0,
            "overflow_slots": overflow,
            "complete": bool(eligible) and len(filled) / len(eligible) >= 0.85 and not overflow}


def instantiate_record(template: dict[str, Any], values: dict[str, Any]) -> dict[str, Any]:
    """Fill a blank general-player or v28 record without touching its renderer."""
    def fill(value: Any) -> Any:
        if isinstance(value, str):
            match = re.fullmatch(r"\{\{slot:(s\d{4})\}\}", value)
            return str(values.get(match.group(1), "")) if match else value
        if isinstance(value, list):
            return [fill(item) for item in value]
        if isinstance(value, dict):
            return {key: fill(item) for key, item in value.items()}
        return value

    result = dict(template)
    if "renderer_contract" in result:
        result["renderer_contract"] = fill(result["renderer_contract"])
    result["html_template"] = instantiate_template(template, values)
    return result


def render_template_document(template: dict[str, Any], values: dict[str, Any],
                             *, index_path: str | Path = DEFAULT_INDEX,
                             captions: list[dict[str, Any]] | None = None,
                             focus_schedule: list[dict[str, Any]] | None = None,
                             duration: float = 30.0,
                             document_title: str = "Scene preview",
                             scene_id: str | None = None) -> str:
    """Build a standalone visual preview of an instantiated library fragment.

    The authored shell's taskbar and transport UI are deliberately omitted.
    Captions and validated focus targets are serialized into the preview, so it
    can be used by the same authoring path as a generated scene.
    """
    runtime = load_library(index_path).get("player_runtimes", {}).get(
        str(template.get("player") or ""), {})
    css = str(template.get("frame_stylesheet") or runtime.get("stylesheet") or "")
    fragment = instantiate_template(template, values)
    import json as _json
    caption_payload = _json.dumps(captions or [], ensure_ascii=False).replace("</", "<\\/")
    focus_payload = _json.dumps(focus_schedule or [], ensure_ascii=False).replace("</", "<\\/")
    duration_value = max(1.0, min(600.0, float(duration)))
    identity_payload = _json.dumps(scene_id or template.get("id") or "scene").replace("</", "<\\/")
    runtime_script = Path(__file__).with_name("template_runtime.js").read_text(encoding="utf-8")
    return f"""<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(document_title)}</title>
<style>{css}
html,body{{margin:0;width:100%;height:100%;overflow:hidden}}
body{{padding:0!important}}
#fit{{position:relative!important;width:100vw!important;height:100vh!important;
max-width:none!important;border-radius:0!important;box-shadow:none!important;overflow:hidden!important}}
#screen{{position:absolute!important;left:50%!important;top:calc(50% - 55px)!important;
width:1280px!important;height:720px!important;transform-origin:center center!important}}
#sc{{position:absolute!important;inset:0!important;display:block!important;overflow:hidden!important;padding:0!important;margin:0!important;width:100%!important;height:100%!important}}
#screen *{{animation-duration:0s!important;animation-delay:0s!important;transition-duration:0s!important}}
#screen #hero .hw{{opacity:1!important;transform:none!important}}
#sc .win,#sc .rv{{opacity:1!important;transform:none!important}}
#sc .engine-focus{{outline:4px solid #ffad19!important;outline-offset:4px!important;
box-shadow:0 0 0 8px #ffad1940,0 0 28px #ffad19b0!important;z-index:999!important}}
#engine-caption{{position:absolute;left:4%;right:4%;bottom:2.5%;z-index:1000;min-height:66px;
display:flex;align-items:center;justify-content:center;padding:12px 22px;text-align:center;
color:#f8fbff;background:#0b1420ed;border:1px solid #3977a5;border-top:4px solid #ffad19;
border-radius:10px;font:600 clamp(18px,2vw,30px)/1.35 "Segoe UI",Arial,sans-serif}}
</style></head><body><div id="fit"><div id="screen"><div id="sc">{fragment}</div>
</div><div id="engine-caption" aria-live="polite"></div></div><script>
const captionPlan={caption_payload};const focusPlan={focus_payload};const duration={duration_value};
const sceneIdentity={identity_payload};
{runtime_script}
</script></body></html>"""


def list_templates(*, player: str | None = None,
                   index_path: str | Path = DEFAULT_INDEX) -> list[dict[str, Any]]:
    rows = load_library(index_path).get("templates", [])
    return [item for item in rows if player is None or item.get("player") == player]


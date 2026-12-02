"""visual_engine.py — maps narration text to subject-matched visual resources.

For every sentence or phrase in a scene's narration this module returns:
  - The best icon from the 16,000-icon library
  - A visual type that illustrates the content (not just the role)
  - Specific labels extracted from the text
  - Beat cues (phrases that trigger visual changes) aligned to sentence starts

The engine reads the actual words being said and matches them to:
  1. Technology concepts (browser, server, folder, file, terminal, VS Code, HTML, CSS…)
  2. Actions (create, run, type, open, check, debug, fix, explain…)
  3. Structural relationships (before/after, inside/outside, request/response…)
  4. Assessment moments (predict, check, compare, explain…)
"""
from __future__ import annotations
import re
from functools import lru_cache
from typing import NamedTuple

from .composition import select_icon


# ── vocabulary tables ─────────────────────────────────────────────────────────

# Maps keyword patterns → (icon, visual_type_hint, intent)
KEYWORD_VISUAL_MAP: list[tuple[str, str, str, str]] = [
    # Terminal / shell
    (r"\b(?:terminal|shell|bash|powershell|command prompt|command line)\b",
     "tabler/terminal", "demo", "code_or_commands"),
    (r"\b(?:mkdir|make directory|create folder|create directory)\b",
     "tabler/folder-plus", "demo", "code_or_commands"),
    (r"\b(?:cd |change directory|enter the folder|navigate to)\b",
     "tabler/folder-open", "demo", "code_or_commands"),
    (r"\btouch\b",
     "bootstrap/file-earmark-plus", "demo", "code_or_commands"),
    (r"\b(?:pwd|print working directory|working directory|current directory)\b",
     "tabler/map-pin", "demo", "code_or_commands"),
    (r"\bls\b|\bdir\b|\blist files\b|\blist contents\b",
     "bootstrap/list-ul", "demo", "code_or_commands"),

    # Files and folders
    (r"\b(?:folder|directory|directories)\b",
     "tabler/folder", "sequence", "name_the_parts"),
    (r"\b(?:file|files)\b",
     "bootstrap/file-earmark", "sequence", "name_the_parts"),
    (r"\bindex\.html\b|\bindex dot html\b",
     "devicon/html5", "demo", "code_or_commands"),
    (r"\bstyle\.css\b|\bstyle dot css\b",
     "devicon/css3", "demo", "code_or_commands"),
    (r"\bscript\.js\b|\bscript dot js\b",
     "devicon/javascript", "demo", "code_or_commands"),
    (r"\b(?:path|file path|relative path|absolute path)\b",
     "tabler/route", "explain_how", "explain_how"),

    # VS Code / editor
    (r"\b(?:vs code|visual studio code|code editor|editor|sidebar|explorer)\b",
     "devicon/vscode", "demo", "real_example"),
    (r"\b(?:integrated terminal|terminal panel)\b",
     "tabler/terminal-2", "demo", "code_or_commands"),

    # Browser / web
    (r"\b(?:browser|web browser|chrome|firefox|safari|edge)\b",
     "tabler/browser", "explain_how", "explain_how"),
    (r"\b(?:server|web server|http server|localhost)\b",
     "tabler/server", "explain_how", "explain_how"),
    (r"\b(?:request|http request|get request)\b",
     "tabler/arrow-right", "cause_and_effect", "cause_and_effect"),
    (r"\b(?:response|http response|html response)\b",
     "tabler/arrow-left", "cause_and_effect", "cause_and_effect"),
    (r"\b(?:url|address bar|web address|domain)\b",
     "tabler/link", "explain_how", "explain_how"),
    (r"\bfile:///\b|\bfile prefix\b|\blocal file\b",
     "bootstrap/file-earmark-code", "compare", "compare"),
    (r"\bhttp://\b|\bhttps://\b|\bhosted\b|\bdeployed\b",
     "tabler/cloud", "compare", "compare"),

    # HTML / CSS / JavaScript concepts
    (r"\b(?:html|hypertext markup language)\b",
     "devicon/html5", "explain_how", "define"),
    (r"\b(?:css|stylesheet|cascading style sheets)\b",
     "devicon/css3", "explain_how", "define"),
    (r"\b(?:javascript|js)\b",
     "devicon/javascript", "explain_how", "define"),
    (r"\b(?:tag|element|attribute|nesting|heading|paragraph)\b",
     "tabler/code", "name_the_parts", "name_the_parts"),
    (r"\b(?:selector|property|value|rule|cascade)\b",
     "tabler/paint", "explain_how", "explain_how"),
    (r"\b(?:dom|document object model)\b",
     "tabler/hierarchy", "explain_how", "explain_how"),

    # Git / version control
    (r"\b(?:git|github|commit|push|pull|branch|merge|repository)\b",
     "devicon/git", "sequence", "sequence"),

    # Debugging
    (r"\b(?:debug|debugging|devtools|inspect|inspect element|console)\b",
     "tabler/bug", "cause_and_effect", "cause_and_effect"),
    (r"\b(?:error|bug|symptom|failure|broken|crash|not working)\b",
     "tabler/alert-triangle", "cause_and_effect", "cause_and_effect"),
    (r"\b(?:fix|repair|solve|diagnose|hypothesis)\b",
     "tabler/tool", "sequence", "sequence"),
    (r"\b(?:evidence|inspect|look at|observe)\b",
     "tabler/eye", "explain_how", "explain_how"),

    # Assessment / pedagogy
    (r"\b(?:predict|prediction|before you run|what will happen)\b",
     "tabler/question-mark", "check_understanding", "check_understanding"),
    (r"\b(?:explain|in your own words|tell me|describe)\b",
     "tabler/message", "check_understanding", "check_understanding"),
    (r"\b(?:compare|difference|versus|vs\.)\b",
     "tabler/arrows-left-right", "compare", "compare"),
    (r"\b(?:deliverable|task|independent|attempt)\b",
     "tabler/clipboard-check", "recap", "check_understanding"),
    (r"\b(?:checklist|record|fill in|document)\b",
     "tabler/list-check", "check_understanding", "check_understanding"),

    # Generic tech
    (r"\b(?:project|project folder|project structure)\b",
     "tabler/folder-code", "name_the_parts", "name_the_parts"),
    (r"\b(?:network|internet|tcp|ip|dns|https?)\b",
     "tabler/network", "explain_how", "explain_how"),
    (r"\b(?:database|sql|postgres|sqlite)\b",
     "tabler/database", "explain_how", "explain_how"),
    (r"\b(?:api|endpoint|fetch|request|json)\b",
     "tabler/api", "explain_how", "explain_how"),
]


class VisualHint(NamedTuple):
    icon: str           # e.g. "tabler/terminal"
    visual_type: str    # e.g. "demo"
    intent: str         # e.g. "code_or_commands"
    matched_term: str   # the keyword that matched


def hint_for_text(text: str) -> VisualHint:
    """Return the best visual hint for a text string.

    Checks KEYWORD_VISUAL_MAP in order; returns the first match.
    Falls back to select_icon for the icon and infers type/intent
    from the visual_layers INTENTS.
    """
    text_lower = text.lower()
    for pattern, icon, vtype, intent in KEYWORD_VISUAL_MAP:
        m = re.search(pattern, text_lower, re.I)
        if m:
            return VisualHint(icon=icon, visual_type=vtype,
                              intent=intent, matched_term=m.group(0))

    # Fallback: use visual_layers intent classifier and select_icon
    from .visual_layers import intent_for_text
    intent = intent_for_text(text)
    icon = select_icon(text[:40])
    return VisualHint(icon=icon, visual_type="layered_explainer",
                      intent=intent, matched_term="")


def hints_for_narration(narration: str, max_hints: int = 5) -> list[VisualHint]:
    """Split narration into sentences and return one hint per sentence (up to max_hints)."""
    sentences = re.split(r"(?<=[.!?])\s+", narration.strip())
    seen_types: set[str] = set()
    hints: list[VisualHint] = []
    for sent in sentences:
        if not sent.strip():
            continue
        h = hint_for_text(sent)
        if h.visual_type not in seen_types or len(hints) == 0:
            hints.append(h)
            seen_types.add(h.visual_type)
        if len(hints) >= max_hints:
            break
    return hints or [hint_for_text(narration[:80])]


def beat_cues_from_narration(narration: str, n: int = 3) -> list[str]:
    """Extract n cue phrases from sentence starts — these trigger visual changes.

    Returns the opening phrase (first 5 words) of evenly-spaced sentences.
    """
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", narration) if s.strip()]
    if not sentences:
        return [narration[:30]]
    if len(sentences) <= n:
        return [" ".join(s.split()[:5]).rstrip(".,!?;:") for s in sentences]
    # Pick evenly spaced
    indices = [int(i * (len(sentences) - 1) / (n - 1)) for i in range(n)]
    return [" ".join(sentences[i].split()[:5]).rstrip(".,!?;:") for i in indices]


def build_visual_spec(role: str, title: str, narration: str,
                      extra: dict | None = None) -> dict:
    """Build a complete visual spec for a scene from its role, title, and narration.

    Uses actual words to pick icons, visual types, and labels.
    Avoids overusing layered_explainer — picks the most specific type available.
    """
    extra = extra or {}
    hints = hints_for_narration(narration)
    primary = hints[0]
    beat_phrases = beat_cues_from_narration(narration)

    # Role-specific overrides — these always win over the extra dict
    if role == "hook":
        return {
            "type": "local_cover",
            "intent": "real_example",
            "beat_phrases": beat_phrases,
            "layers": ["lesson title", "deliverable", "outcome preview"],
            **extra,
        }

    if role == "explain":
        icon = select_icon(title, fallback=primary.icon)
        second_icon = hints[1].icon if len(hints) > 1 else select_icon("diagram")
        return {
            "type": "sketch_collage",
            "intent": "define",
            "labels": [title, narration[:60]],
            "assets": [icon, second_icon],
            "beat_phrases": beat_phrases,
            "layers": ["concept name", "definition", "example"],
            "explains_concepts": [title],
            **extra,
        }

    if role == "worked_example":
        icon = primary.icon or select_icon("terminal")
        # Pick demo type for command scenes, sequence for overview
        vtype = "demo" if any(cmd in narration[:40].lower()
                              for cmd in ("mkdir", "cd ", "touch", "pwd", "ls", "git",
                                          "npm", "pip", "python", "type:", "command:")) else "sequence"
        return {
            "type": vtype,
            "intent": "code_or_commands",
            "beat_phrases": beat_phrases,
            "layers": ["intent narration", "command", "output"],
            "assets": [icon],
            **extra,
        }

    if role == "guided_practice":
        icon = select_icon(title, fallback="tabler/list-check")
        return {
            "type": "sequence",
            "intent": "sequence",
            "labels": [title[:60]],
            "assets": [icon],
            "beat_phrases": beat_phrases,
            "layers": ["step instruction", "active step", "completion check"],
            **extra,
        }

    if role == "misconception":
        return {
            "type": "demo",
            "intent": "cause_and_effect",
            "beat_phrases": beat_phrases,
            "layers": ["failure symptom", "evidence", "fix"],
            "assets": ["tabler/bug", "tabler/eye", "tabler/tool"],
            **extra,
        }

    if role == "knowledge_check":
        return {
            "type": "recall",
            "intent": "check_understanding",
            "beat_phrases": beat_phrases,
            "layers": ["question", "think time", "answer"],
            **extra,
        }

    if role == "recap":
        icon = select_icon("deliverable task checklist", fallback="tabler/clipboard-check")
        return {
            "type": "demo",
            "intent": "check_understanding",
            "beat_phrases": beat_phrases,
            "layers": ["task description", "conditions", "starter location"],
            "assets": [icon],
            **extra,
        }

    # For specific non-role visual types in extra (frames use this)
    if extra.get("type") and extra["type"] != "layered_explainer":
        base = {
            "intent": primary.intent,
            "beat_phrases": beat_phrases,
        }
        base.update(extra)
        return base

    # Default: use the most specific type the hint suggests
    if primary.visual_type not in ("layered_explainer",):
        icon = primary.icon or select_icon(title)
        return {
            "type": primary.visual_type,
            "intent": primary.intent,
            "beat_phrases": beat_phrases,
            "labels": [title[:60], narration[:60]],
            "assets": [icon],
            **extra,
        }

    # True fallback: layered_explainer with all required fields
    icon = primary.icon or select_icon(title)
    return {
        "type": "layered_explainer",
        "intent": primary.intent,
        "labels": [title[:60], narration[:60]],
        "assets": [icon],
        "beat_phrases": beat_phrases,
        "evidence_origin": "Narration excerpt",
        "layers": ["concept illustration", "quoted evidence", "animated guide"],
        **extra,
    }

"""Subject-neutral visual intent and layer planning."""
import re


# 14 intents (D005 / spec section 5.2).  One is assigned per *beat*, not per scene.
INTENTS = (
    ("define",              r"\b(?:means?|definition|defined as|refers? to|is called|known as)\b"),
    ("name_the_parts",      r"\b(?:parts?|components?|made up of|consists? of|labeled|labels?)\b"),
    ("explain_how",         r"\b(?:works?|how|mechanism|process|operates?|functions?)\b"),
    ("sequence",            r"\b(?:first|second|third|next|then|finally|step|stage|phase|order)\b"),
    ("cause_and_effect",    r"\b(?:causes?|because|results? in|leads? to|so that|therefore)\b"),
    ("compare",             r"\b(?:compare|contrast|versus|difference|unlike|whereas|both)\b"),
    ("classify",            r"\b(?:type|kind|category|group|class|belong[s]? to|sort of)\b"),
    ("quantity",            r"\b(?:\d+%|\d+ (?:times|items|rows|columns|bytes)|how many|count)\b"),
    ("change_over_time",    r"\b(?:over time|grew|increased?|decreased?|trend|history|evolv)\b"),
    ("locate",              r"\b(?:location|located|where|route|map|region|country|inside)\b"),
    ("math_relationship",   r"\b(?:equals?|formula|equation|calculate|ratio|proportion|=)\b"),
    ("code_or_commands",    r"\b(?:command|function|variable|loop|method|class|run|execute|type)\b"),
    ("real_example",        r"\b(?:for example|for instance|such as|like|e\.g\.|imagine|consider)\b"),
    ("check_understanding", r"\b(?:predict|check your|recap|quiz|question|what (?:is|are|would))\b"),
)

INTENT_SYMBOLS = {
    "define":               "book",
    "name_the_parts":       "diagram",
    "explain_how":          "diagram",
    "sequence":             "steps",
    "cause_and_effect":     "flowchart",
    "compare":              "comparison",
    "classify":             "shapes",
    "quantity":             "bar chart",
    "change_over_time":     "line chart",
    "locate":               "map pin",
    "math_relationship":    "formula",
    "code_or_commands":     "code",
    "real_example":         "idea",
    "check_understanding":  "question mark",
}

LAYERED_DIAGRAMS = frozenset({
    "bar_chart", "line_chart", "data_table", "pictograph", "country_map",
    "cycle", "timeline", "grouped_pipeline", "mechanism", "exploded_stack",
    "rule_diagram", "metric_groups", "isometric_route",
})


def intent_for_text(text: str) -> str:
    """Classify a single phrase or sentence against the 14 intents."""
    for intent, pattern in INTENTS:
        if re.search(pattern, text, re.I):
            return intent
    return "explain_how"


def intent_for(scene) -> str:
    """Classify a scene by its teaching role and narration.

    Uses sentence boundaries so the first specific signal wins rather than
    the whole narration blob being matched against a single pattern.
    """
    if scene.teaching_role in ("guided_practice", "knowledge_check", "recap"):
        return "check_understanding"
    sentences = re.split(r"(?<=[.!?])\s+", scene.narration or scene.title)
    for sentence in sentences:
        intent = intent_for_text(sentence)
        if intent != "explain_how":
            return intent
    return intent_for_text(scene.title) if scene.title else "explain_how"


def fallback_spec(scene, source):
    """Build a concept view from actual text and identify where its excerpt came from.

    Cue phrases come from sentence starts rather than fixed word-index fractions,
    so they align with what the narrator actually says at each moment.
    """
    from .composition import select_icon

    intent = intent_for(scene)
    narration = scene.narration.strip() or scene.title
    excerpt = " ".join(scene.source_excerpt.split())
    grounded = bool(excerpt and excerpt.casefold() in " ".join(source.split()).casefold())
    if not grounded:
        excerpt = re.split(r"(?<=[.!?])\s+", narration, maxsplit=1)[0]
    excerpt = " ".join(excerpt.split()[:35])

    # Sentence-boundary cues: take the opening phrase of up to 3 sentences.
    sentences = re.split(r"(?<=[.!?])\s+", narration)
    cues = []
    for sentence in sentences:
        phrase = " ".join(sentence.split()[:5]).strip(".,!?")
        if len(phrase.split()) >= 2 and phrase not in cues:
            cues.append(phrase)
        if len(cues) == 3:
            break
    if not cues:
        cues = [" ".join(narration.split()[:4])]

    symbol = INTENT_SYMBOLS.get(intent, "diagram")
    return {
        "type": "layered_explainer",
        "intent": intent,
        "labels": [intent.replace("_", " "), excerpt],
        "evidence_origin": "Source excerpt" if grounded else "Narration excerpt",
        "assets": [select_icon(scene.title, fallback=select_icon(symbol))],
        "beat_phrases": cues,
        "layers": ["concept illustration", "quoted evidence", "animated guide"],
    }


def validate_layered_scene(spec):
    if "evidence_panel" in spec:
        if (spec.get("type") not in LAYERED_DIAGRAMS or not spec["evidence_panel"].get("text", "").strip()
                or len(set(spec.get("layers", []))) != 3 or not spec.get("guide_phrases")):
            raise ValueError("A layered diagram needs a registered renderer, evidence and narration cues.")
    if spec.get("type") != "layered_explainer":
        return
    labels = spec.get("labels", [])
    if (len(labels) != 2 or any(not label.strip() for label in labels)
            or not spec.get("assets") or len(set(spec.get("layers", []))) < 3):
        raise ValueError("A layered explainer needs a concept symbol, evidence and an animated guide.")


def add_diagram_layers(scene, source):
    spec = scene.visual
    if spec.get("type") not in LAYERED_DIAGRAMS or "evidence_panel" in spec:
        return
    fallback = fallback_spec(scene, source)
    cues = spec.get("beat_phrases") or fallback["beat_phrases"]
    if not cues:
        return
    spec.update(
        evidence_panel={"text": fallback["labels"][1], "origin": fallback["evidence_origin"]},
        guide_phrases=cues,
        layers=["subject diagram", "evidence excerpt", "animated narration guide"],
    )

"""Subject-neutral visual intent and layer planning."""
import re


INTENTS = (
    ("compare", r"\b(?:compare|contrast|versus|difference)\b"),
    ("define", r"\b(?:means|definition|defined as|refers to)\b"),
    ("cause_and_effect", r"\b(?:causes?|because|results? in)\b"),
    ("locate", r"\b(?:location|located|where|route)\b"),
    ("sequence", r"\b(?:first|next|finally|step)\b"),
    ("check_understanding", r"\b(?:predict|check your|recap)\b"),
)
INTENT_SYMBOLS = {
    "compare":"comparison", "define":"book", "cause_and_effect":"flowchart",
    "locate":"map pin", "sequence":"steps", "check_understanding":"question mark",
    "explain":"diagram",
}
LAYERED_DIAGRAMS = frozenset({
    "bar_chart", "line_chart", "data_table", "pictograph", "country_map",
    "cycle", "timeline", "grouped_pipeline", "mechanism", "exploded_stack",
    "rule_diagram", "metric_groups", "isometric_route",
})


def intent_for(scene):
    if scene.teaching_role in ("guided_practice","knowledge_check","recap"):
        return "check_understanding"
    passage = f"{scene.title} {scene.narration}"
    return next((intent for intent, pattern in INTENTS if re.search(pattern,passage,re.I)), "explain")


def fallback_spec(scene, source):
    """Build a concept view from actual text and identify where its excerpt came from."""
    from .composition import select_icon

    intent = intent_for(scene)
    narration = scene.narration.strip() or scene.title
    excerpt = " ".join(scene.source_excerpt.split())
    grounded = bool(excerpt and excerpt.casefold() in " ".join(source.split()).casefold())
    if not grounded:
        excerpt = re.split(r"(?<=[.!?])\s+",narration,maxsplit=1)[0]
    excerpt = " ".join(excerpt.split()[:35])
    word_matches = list(re.finditer(r"[\w’'-]+", narration))
    cues = []
    for fraction in (.17,.48,.77):
        start = int(len(word_matches)*fraction)
        words = [match.group() for match in word_matches[start:start+3]]
        phrase = " ".join(words)
        if len(words)>=2 and phrase not in cues:
            cues.append(phrase)
    return {
        "type":"layered_explainer", "intent":intent, "labels":[intent.replace("_"," "),excerpt],
        "evidence_origin":"Source excerpt" if grounded else "Narration excerpt",
        "assets":[select_icon(scene.title,fallback=select_icon(INTENT_SYMBOLS[intent]))],
        "beat_phrases":cues, "layers":["concept illustration","quoted evidence","animated guide"],
    }


def validate_layered_scene(spec):
    if "evidence_panel" in spec:
        if (spec.get("type") not in LAYERED_DIAGRAMS or not spec["evidence_panel"].get("text","").strip()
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
    fallback = fallback_spec(scene,source)
    cues = spec.get("beat_phrases") or fallback["beat_phrases"]
    if not cues:
        return
    spec.update(evidence_panel={"text":fallback["labels"][1],"origin":fallback["evidence_origin"]},
                guide_phrases=cues, layers=["subject diagram","evidence excerpt","animated narration guide"])

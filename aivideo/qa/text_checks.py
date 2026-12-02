"""Structural checks for scene text returned by the lesson planner."""
import re

BANNED = re.compile(
    r"a key idea from the source|in this lesson we explore [A-Z][a-z]+[.!]?$|"
    r"^(?:none|all) of the above[.!]?$|^it is unrelated to ",
    re.IGNORECASE,
)
DANGLING = {"of", "by", "the", "a", "an", "and", "to", "is"}


def words(text):
    return re.findall(r"[\w'-]+", text.casefold())


def source_drift(plan, source):
    """Flag declarative passages with a cluster of unfamiliar content words for revision."""
    ignore = set(("about after again also another around because before being both each even every first "
                  "from have having here into just last like many more most much need next other over second "
                  "some something than that their them then there these they this those through together "
                  "under until used using very what when where which while will with without would your "
                  "means example lesson stage step shown show look follow think imagine result helps").split())

    def terms(passage):
        result = set()
        for token in words(passage):
            if len(token) < 4 or token in ignore:
                continue
            result.add(token.rstrip("s") if len(token) > 4 else token)
        return result

    vocabulary = terms(source)
    issues = []
    for index, scene in enumerate(plan.scenes, 1):
        suspect = []
        for sentence in re.split(r"(?<=[.!?])\s+", scene.narration):
            if sentence.endswith("?") or re.match(r"(?:By the end|For example|Imagine\b|Suppose\b)", sentence, re.I):
                continue
            concepts = terms(sentence)
            novel = concepts - vocabulary
            if len(novel) >= 4 and len(concepts & vocabulary) <= len(concepts) * .40:
                suspect.append(sentence)
        if len(suspect) >= 2:
            issues.append(f"Scene {index}: these statements drift from the supplied vocabulary. "
                          f"Explain a relationship in the source: {' '.join(suspect)}")
    return issues


def copied_narration(plan, source):
    """Flag scenes mostly made of long verbatim passages."""
    source_tokens = words(source)
    window = 10
    runs = {tuple(source_tokens[i:i + window])
            for i in range(len(source_tokens) - window + 1)}
    issues = []
    output = re.search(r"(?m)^Primary learner output[ \t]*\r?\n([^\r\n]+)", source)
    for index, scene in enumerate(plan.scenes, start=1):
        if scene.kind in ("quiz", "flashcard"):
            continue
        narration = scene.narration
        if output and scene.teaching_role in ("hook","recap"):
            narration = narration.removeprefix(output[1].strip())
        tokens = words(narration)
        covered = set()
        for i in range(len(tokens) - window + 1):
            if tuple(tokens[i:i + window]) in runs:
                covered.update(range(i, i + window))
        if covered and len(covered) * 2 >= len(tokens):
            issues.append(f"Scene {index}: write an original spoken explanation instead of copying the source.")
    return issues


def repeated_teaching(plan):
    """Catch long passages and identical label-only visuals reused across scenes."""
    seen = set()
    seen_visuals = set()
    issues = []
    for index, scene in enumerate(plan.scenes, 1):
        if scene.kind in ("quiz", "flashcard"):
            continue
        phrases = [tuple(words(part)) for part in re.split(r"[.!?]+", scene.narration)]
        meaningful = [phrase for phrase in phrases if len(phrase) >= 6]
        repeated = sum(len(phrase) for phrase in meaningful if phrase in seen)
        total = len(words(scene.narration))
        if repeated >= 12 and repeated * 2 >= total:
            issues.append(f"Scene {index}: most of the narration repeats earlier scenes. Teach a distinct point.")
        seen.update(meaningful)
        kind = scene.visual.get("type")
        if kind in ("sequence", "comparison", "worked_example", "recall"):
            labels = tuple(tuple(words(label)) for label in scene.visual.get("labels", []))
            if labels and (kind, labels) in seen_visuals:
                issues.append(f"Scene {index}: the same visual labels reappear. Show a different example or relationship.")
            seen_visuals.add((kind, labels))
    return issues


def validate_text(plan, source):
    issues = []
    source_words = " " + " ".join(words(source)) + " "
    if not plan.scenes:
        return ["No scenes."]
    for index, scene in enumerate(plan.scenes, start=1):
        label = f"Scene {index}"
        if not 1 <= len(words(scene.title)) <= 8:
            issues.append(f"{label}: title must contain one to eight words.")
        fields = [scene.title, scene.narration, scene.question, *scene.bullets, *scene.options]
        if any(BANNED.search(value) for value in fields):
            issues.append(f"{label}: placeholder text.")
        if any(len(words(bullet)) < 2 or words(bullet)[-1] in DANGLING for bullet in scene.bullets):
            issues.append(f"{label}: incomplete bullet.")
        if scene.kind == "summary" and len(scene.bullets) < 3:
            issues.append(f"{label}: fewer than three recap points.")
        if scene.bullets and words(scene.narration) == words(" ".join(scene.bullets)):
            issues.append(f"{label}: narration repeats the display text.")
        for card in scene.flashcards:
            answer = words(card["back"])
            if (not card["front"].strip().endswith("?") or len(answer) < 3
                    or answer[-1] in DANGLING or f" {' '.join(answer)} " not in source_words):
                issues.append(f"{label}: flashcard needs a question and a complete source extract.")
        if scene.kind == "quiz":
            options = [tuple(words(option)) for option in scene.options]
            lengths = [len(option) for option in options]
            valid_options = (len(options) == len(set(options)) == 4 and min(lengths) > 0
                             and max(lengths) <= 2 * min(lengths))
            if not valid_options or not 0 <= scene.answer_index < 4 or not scene.takeaway.strip():
                issues.append(f"{label}: quiz needs four distinct comparable options and an explanation.")
    return issues

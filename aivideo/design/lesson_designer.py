"""Validated teaching handoff consumed by the video renderer."""
from pathlib import Path
from datetime import date
from copy import deepcopy
import re
from typing import Annotated, Literal

from pydantic import BaseModel, Field, model_validator

from ..models import Scene, ScenePlan
from ..teacher.handoff import Handoff
from ..tts import RECALL_PAUSE_MIN, RECALL_PAUSE_MAX


class Audience(BaseModel):
    who: str = Field(default="General learners", max_length=120)
    level: Literal["beginner", "intermediate", "advanced"] = "beginner"
    context: list[Annotated[str, Field(max_length=180)]] = Field(default_factory=list, max_length=10)
    language_level: str = Field(default="Plain language", max_length=100)
    goal: Literal["deadline", "explore"] | None = None
    deadline: date | None = None
    handoff: Handoff | None = None


class Fact(BaseModel):
    id: str
    text: str
    source_ref: str


class Beat(BaseModel):
    at_phrase: str
    action: Literal["reveal"] = "reveal"
    target: str


class TeachingChunk(BaseModel):
    id: str
    role: str
    narration: str
    visual: dict
    beats: list[Beat] = Field(default_factory=list)
    facts_used: list[str] = Field(default_factory=list)
    source_refs: list[str] = Field(default_factory=list)
    illustrative_examples: list[str] = Field(default_factory=list)
    target_seconds: float = Field(gt=0)
    scene_fields: dict


class LessonSpec(BaseModel):
    title: str = Field(min_length=1)
    audience: Audience = Field(default_factory=Audience)
    teacher: str | None = None
    objective: str = ""
    curriculum: dict = Field(default_factory=dict)
    hook_question: str = ""
    analogy: dict | None = None
    prerequisites: list[str] = Field(default_factory=list)
    misconceptions: list[dict] = Field(default_factory=list)
    practice: dict = Field(default_factory=dict)
    source_refs: list[str] = Field(default_factory=list)
    facts: list[Fact] = Field(default_factory=list)
    chunks: list[TeachingChunk] = Field(min_length=1)
    format: str = "deep_dive"
    length: str = "default"
    language: str = "en"
    focus: str = ""

    @model_validator(mode="after")
    def valid_references(self):
        ids = {chunk.id for chunk in self.chunks}
        if len(ids) != len(self.chunks):
            raise ValueError("Teaching chunk IDs must be unique.")
        sources = set(self.source_refs)
        facts = {fact.id for fact in self.facts}
        if len(facts) != len(self.facts) or any(fact.source_ref not in sources for fact in self.facts):
            raise ValueError("Facts must have unique IDs and known source references.")
        for chunk in self.chunks:
            if set(chunk.source_refs) - sources or set(chunk.facts_used) - facts:
                raise ValueError(f"Unknown evidence reference in {chunk.id}.")
            if any(normalize(beat.at_phrase) not in normalize(chunk.narration) for beat in chunk.beats):
                raise ValueError(f"Beat phrase missing from narration in {chunk.id}.")
        return self

    def to_scene_plan(self):
        return ScenePlan(self.title, [
            Scene(**deepcopy(chunk.scene_fields), narration=chunk.narration, visual=deepcopy(chunk.visual),
                  chunk_id=chunk.id, source_refs=list(chunk.source_refs))
            for chunk in self.chunks
        ], self.format, self.length, self.language, self.focus)


def normalize(text):
    """Normalize punctuation and whitespace while preserving word boundaries."""
    return " " + " ".join(re.findall(r"\w+", text.casefold())) + " "


def handoff(plan, analysis, source_chunks, audience, path, teacher=None, curriculum=None):
    """Validate and persist the existing designer's output once, then read it for rendering."""
    sources = {chunk["id"]: normalize(chunk["text"]) for chunk in source_chunks}
    facts = []
    for fact in analysis.get("facts", ()):
        text = fact.get("text", "")
        source = fact.get("source_ref")
        if text and fact.get("id") and source in sources and normalize(text) in sources[source]:
            facts.append(Fact(id=fact["id"], text=text, source_ref=source))
    chunks = []
    for index, scene in enumerate(plan.scenes, 1):
        fields = scene.to_dict()
        for key in ("narration", "visual", "chunk_id", "source_refs"):
            fields.pop(key)
        narration = scene.narration or scene.title
        spoken = normalize(narration)
        fact_matches = [fact for fact in facts if normalize(fact.text) in spoken]
        excerpt = normalize(scene.source_excerpt) if scene.source_excerpt.strip() else None
        refs = {fact.source_ref for fact in fact_matches}
        if excerpt:
            refs.update(key for key, text in sources.items() if excerpt in text)
        sentences = re.split(r"(?<=[.!?])\s+", narration)
        for sentence in sentences:
            if len(sentence.split()) >= 5:
                refs.update(key for key, text in sources.items() if normalize(sentence) in text)
        phrases = scene.visual.get("beat_phrases") or []
        beats = [Beat(at_phrase=phrase, target=phrase) for phrase in phrases
                 if normalize(phrase) in spoken]
        examples = [example for example in audience.context if any(
            re.search(r"\b(?:imagine|for example|for instance)\b", sentence, re.I)
            and normalize(example) in normalize(sentence) for sentence in sentences
        )]
        chunks.append(TeachingChunk(
            id=f"c{index}", role=scene.teaching_role or {"title": "hook", "summary": "recap"}.get(scene.kind, "concept"),
            narration=narration, visual=scene.visual, beats=beats, scene_fields=fields,
            facts_used=[fact.id for fact in fact_matches], source_refs=sorted(refs),
            illustrative_examples=examples,
            target_seconds=max(1, len(narration.split()) / 2.5),
        ))
    hook = next((chunk for chunk in chunks if chunk.role == "hook"), None)
    question = re.match(r"^[^.!?]+\?", hook.narration) if hook else None
    objective = re.search(r"\b(?:by the end|after this (?:lesson|video))[^.!?]+[.!]?",
                          hook.narration, re.I) if hook else None
    last = next((chunk for chunk in reversed(chunks)
                 if chunk.scene_fields["kind"] not in ("quiz", "flashcard")), None)
    transfer = (re.search(r"(?:^|(?<=[.!?])\s+)([^.!?]+\?)\s*$", last.narration)
                if last and last.role in ("recap", "transfer") else None)
    spec = LessonSpec(
        title=plan.topic, audience=audience, teacher=teacher,
        objective=objective[0] if objective else analysis.get("goal", ""),
        hook_question=question[0] if question else "", source_refs=list(sources),
        practice={"transfer_question": transfer[1].strip()} if transfer else {},
        facts=facts, chunks=chunks, format=plan.format, length=plan.length,
        language=plan.language, focus=plan.focus,
    )
    if curriculum:
        spec.objective = curriculum["objective"]
        spec.prerequisites = [curriculum["prereq"]]
        spec.curriculum = {key: curriculum[key] for key in
                           ("lesson_id", "course_id", "version", "example_revision", "concepts", "deliverable",
                            "checkpoints", "final_assessment")}
        spec.curriculum["practice_scenario"] = curriculum["walkthrough"]["scenario"]
        # Manuscript-sourced rows carry a pre-built production_contract to avoid
        # calling the installed CodeLaunch curriculum library.
        if "_production_contract" in curriculum:
            contract = curriculum["_production_contract"]
        else:
            from ..curriculum import production_contract
            contract = production_contract(curriculum)
        spec.curriculum["production_contract"] = contract
        spec.practice.update(independent=curriculum["deliverable"], guided=curriculum.get("guided") or
                             "Vary one input in the worked example and explain the observed change.",
                             assessment=curriculum["checkpoints"])
    path = Path(path)
    path.write_text(spec.model_dump_json(indent=2), encoding="utf-8")
    return LessonSpec.model_validate_json(path.read_text(encoding="utf-8"))


def teaching_report(spec, timeline):
    """Measure the teaching moves that can be checked from the specification and edit."""
    def check(name, passed, value):
        return {"check": name, "pass": bool(passed), "value": value}

    by_id = {chunk.id: chunk for chunk in spec.chunks}
    unmatched = [
        {"scene": entry.get("scene"), "chunk_id": entry.get("chunk_id", "")}
        for entry in timeline if entry.get("chunk_id") not in by_id
    ]
    rendered = [(entry, by_id[entry["chunk_id"]]) for entry in timeline
                if entry.get("chunk_id") in by_id]

    def trigrams(value):
        tokens = normalize(value).split()
        return set(zip(tokens, tokens[1:], tokens[2:]))

    repeated = []
    for _, chunk in rendered:
        captions = (chunk.visual.get("labels", ()) if chunk.scene_fields["kind"] == "teaching"
                    else chunk.scene_fields.get("bullets", ()))
        display = trigrams(" ".join(captions))
        if display and len(display & trigrams(chunk.narration)) / len(display) >= .30:
            repeated.append(chunk.id)
    early_objective = False
    if spec.objective:
        target = spec.objective
        if spec.curriculum:
            target = spec.curriculum["practice_scenario"]
        objective = normalize(target).split()
        for entry, chunk in rendered:
            words = normalize(chunk.narration).split()
            for index in range(len(words) - len(objective) + 1):
                if words[index:index + len(objective)] == objective:
                    estimate = entry["start"] + entry["duration"] * index / len(words)
                    early_objective |= estimate <= 20
    unsupported = [chunk.id for _, chunk in rendered
                   if chunk.role in ("concept", "explain", "worked_example", "misconception")
                   and not chunk.source_refs]
    transfer = spec.practice.get("transfer_question", "")
    terminal = rendered[-1][1].narration if rendered else ""
    groups_missing_recall = []
    for start in range(0, len(rendered), 3):
        group = rendered[start:start + 3]
        if len(group) == 3 and not any(
            RECALL_PAUSE_MIN <= (entry.get("recall_pause_seconds") or 0) <= RECALL_PAUSE_MAX
            for entry, _ in group
        ):
            groups_missing_recall.append([chunk.id for _, chunk in group])
    context = sorted({example for _, chunk in rendered for example in chunk.illustrative_examples})
    checks = [
        check("objective_stated_early", early_objective, spec.objective),
        check("narration_differs_from_display", not repeated, repeated),
        check("source_evidence_linked", not unsupported and not unmatched,
              {"unsupported_chunks": unsupported,
               "unmatched_timeline_scenes": unmatched} if unmatched else unsupported),
        check("transfer_question", transfer and normalize(terminal).endswith(normalize(transfer).lstrip()), transfer),
        check("recall_frequency", not groups_missing_recall, groups_missing_recall),
        check("relatable_context", len(context) >= 2, context),
    ]
    if spec.curriculum:
        # An asynchronous practical course collects learner evidence in the companion lesson.
        # Its assessment is the official practical checkpoint, separate from video playback.
        checks = checks[:4] + [
            check("worked_example_with_observable_output", any(chunk.role=="worked_example" and
                  len(chunk.visual.get("panels", []))==2 for _,chunk in rendered), spec.curriculum["lesson_id"]),
            check("companion_practical_checkpoint", bool(spec.practice.get("guided") and
                  spec.practice.get("independent") and spec.practice.get("assessment")), spec.practice)]
    return {"checks": checks, "passed": sum(item["pass"] for item in checks),
            "total": len(checks), "judge": "not_run", "grounding_method": "exact_text_matches"}

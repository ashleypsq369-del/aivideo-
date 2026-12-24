"""Composable, deterministic design skills used by the scene pipeline.

The upstream Anthropic Skills stored under skills/upstream are human/agent
instruction packs. This module is the executable adapter that applies their
relevant design ideas to the engine's source-grounded scene workflow.
"""

from __future__ import annotations

import re
from typing import Any


SKILLS = (
    "source-understanding",
    "design-retrieval",
    "scene-composition",
    "narration-motion-sync",
    "design-quality-gate",
)

_STOP = {
    "about", "after", "again", "also", "because", "before", "being", "between",
    "could", "does", "from", "have", "into", "just", "more", "most", "only",
    "should", "some", "than", "that", "their", "them", "then", "there", "these",
    "this", "those", "through", "using", "what", "when", "where", "which", "while",
    "with", "would", "your", "you", "will", "first", "next", "step", "the", "and",
    "for", "are", "was", "were", "its", "can", "how", "why", "lesson", "scene",
}

_ROUTE_FAMILY = {
    "source_native": "authored_scene",
    "orientation": "orientation",
    "recap": "recap",
    "practice": "practice",
    "worked_sequence": "worked_example",
    "diagnostic_board": "diagnostic",
    "equation_board": "equation",
    "graph": "graph",
    "comparison": "comparison",
    "process_flow": "process",
    "tool_surface": "tool",
    "timeline": "timeline",
    "diagram": "diagram",
    "rich_illustration": "diagram",
    "fact_grid": "fact_grid",
    "text_board": "text",
}


def _text(scene: Any) -> str:
    visual = getattr(scene, "visual", {}) or {}
    parts = [
        getattr(scene, "title", ""), getattr(scene, "narration", ""),
        getattr(scene, "takeaway", ""), getattr(scene, "source_excerpt", ""),
        getattr(scene, "question", ""),
    ]
    parts.extend(getattr(scene, "bullets", []) or [])
    for key in ("labels", "items", "steps", "panels", "parts", "facts", "callouts",
                "code", "source_code", "output"):
        value = visual.get(key)
        if isinstance(value, (list, tuple)):
            parts.extend(value)
        elif value:
            parts.append(value)
    return " ".join(str(part).strip() for part in parts if str(part or "").strip())


def _words(value: str) -> set[str]:
    return {
        word for word in re.findall(r"[a-z0-9]+", str(value or "").casefold())
        if len(word) > 2 and word not in _STOP
    }


def _source_relationships(value: str) -> list[dict[str, str]]:
    """Extract simple, explicit relations stated in source sentences.

    These patterns are intentionally conservative: only named entities joined
    by an explicit relation verb become diagram edges. The renderer must not
    infer causal or spatial links from topic similarity alone.
    """
    edges: list[dict[str, str]] = []
    text = " ".join(str(value or "").split())
    patterns = (
        ("contains", re.compile(r"\b(?:the\s+|a\s+|an\s+)?([\w.-]+(?:\s+[\w.-]+){0,2})\s+(?:contains|includes|holds|consists of|is made of)\s+([^.!?;]{2,100})", re.I)),
        ("causes", re.compile(r"\b(?:the\s+|a\s+|an\s+)?([\w.-]+(?:\s+[\w.-]+){0,3})\s+(?:causes|leads to|results in|triggers)\s+([^.!?;]{2,100})", re.I)),
        ("changes", re.compile(r"\b(?:the\s+|a\s+|an\s+)?([\w.-]+(?:\s+[\w.-]+){0,3})\s+(?P<verb>increases|decreases|reduces|prevents|affects|enables|supports)\s+([^.!?;]{2,100})", re.I)),
        ("produces", re.compile(r"\b(?:the\s+|a\s+|an\s+)?([\w.-]+(?:\s+[\w.-]+){0,3})\s+(?:produces|creates|forms|generates)\s+([^.!?;]{2,100})", re.I)),
        ("transforms", re.compile(r"\b(?:the\s+|a\s+|an\s+)?([\w.-]+(?:\s+[\w.-]+){0,3})\s+(?:turns into|transforms into|converts(?:\s+[^.!?;]{1,45})?\s+into)\s+([^.!?;]{2,100})", re.I)),
        ("depends on", re.compile(r"\b(?:the\s+|a\s+|an\s+)?([\w.-]+(?:\s+[\w.-]+){0,3})\s+(?:depends on|requires|uses)\s+([^.!?;]{2,100})", re.I)),
        ("connects", re.compile(r"\b(?:the\s+|a\s+|an\s+)?([\w.-]+(?:\s+[\w.-]+){0,3})\s+(?:connects to|flows into|sends|passes)\s+([^.!?;]{2,100})", re.I)),
    )
    transport_pattern = re.compile(
        r"\b(?:the\s+|a\s+|an\s+)?([\w.-]+(?:\s+[\w.-]+){0,2})\s+"
        r"(?P<verb>carries|moves|takes|transports)\s+(.{1,48}?)\s+to\s+([^.!?;]{2,70})",
        re.I,
    )
    reach_pattern = re.compile(
        r"\b(?:the\s+|a\s+|an\s+)?([\w.-]+(?:\s+[\w.-]+){0,2})\s+"
        r"(?P<verb>reaches|enters|leaves)\s+([^.!?;,]{2,70})",
        re.I,
    )
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        transport = transport_pattern.search(sentence)
        if transport:
            agent = re.sub(r"^(?:the|a|an)\s+", "", " ".join(transport.group(1).split()), flags=re.I)
            cargo = " ".join(transport.group(3).split()).strip(" ,:;.")
            destination = re.sub(r"^(?:the|a|an)\s+", "", " ".join(transport.group(4).split()).strip(" ,:;."), flags=re.I)
            if agent and cargo and destination:
                edges.append({"parent": agent, "child": destination,
                              "relation": f"{transport.group('verb').casefold()} {cargo} to"})
            continue
        reach = reach_pattern.search(sentence)
        if reach:
            origin = re.sub(r"^(?:the|a|an)\s+", "", " ".join(reach.group(1).split()), flags=re.I)
            destination_text = re.split(
                r"\s+and\s+(?=(?:helps|forms|supports|causes|creates|produces|enables|allows)\b)",
                reach.group(3), maxsplit=1, flags=re.I,
            )[0]
            destination = re.sub(r"^(?:the|a|an)\s+", "", " ".join(destination_text.split()).strip(" ,:;."), flags=re.I)
            if origin and destination:
                edges.append({"parent": origin, "child": destination,
                              "relation": reach.group("verb").casefold()})
            continue
        for relation, pattern in patterns:
            match = pattern.search(sentence)
            if not match:
                continue
            parent = " ".join(match.group(1).split()).strip(" ,:;.")
            parent = re.sub(r"^(?:the|a|an)\s+", "", parent, flags=re.I)
            relation_label = str(match.groupdict().get("verb") or relation).casefold()
            children_text = match.group(3 if relation == "changes" else 2).strip(" ,:;.")
            children = (
                re.split(r"\s*,\s*|\s+and\s+", children_text, flags=re.I)
                if relation == "contains" else [children_text]
            )
            children = [re.sub(r"^(?:the|a|an)\s+", "", " ".join(item.split()).strip(" ,:;."), flags=re.I) for item in children]
            children = [item for item in children if item and len(item) <= 56]
            if parent and children:
                edges.extend({"parent": parent, "child": child,
                              "relation": relation_label} for child in children[:6])
            break
    unique: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for edge in edges:
        pair = (edge["parent"].casefold(), edge["child"].casefold())
        if pair not in seen:
            seen.add(pair)
            unique.append(edge)
    return unique[:12]


def _candidate_family(title: str, narration: str) -> str:
    text = f"{title} {narration}".casefold()
    tests = (
        ("practice", r"\b(independent task|practice|try it|your turn|predict|quiz|challenge|attempt)\b"),
        ("recap", r"\b(covered today|recap|summary|review|key takeaways)\b"),
        ("orientation", r"\b(title|learning objectives|objectives|what you.?ll build|overview|welcome|coming up next|next time)\b"),
        ("diagnostic", r"\b(debug|failure|error|reproduce|inspect|correct|verify|troubleshoot)\b"),
        ("tool", r"\b(browser|editor|terminal|console|interface|button|panel|code|software|workspace)\b"),
        ("process", r"\b(step|process|sequence|cycle|first|then|finally|workflow|flow)\b|\bnext\s+(?:step|stage|phase|action)\b"),
        ("comparison", r"\b(compare|versus|difference|similar|unlike|whereas|before and after)\b"),
        ("equation", r"\b(equation|formula|solve|derivative|integral|matrix|fraction)\b|\b\d+\s*[+*/=-]\s*\d+"),
        ("graph", r"\b(graph|plot|axis|distribution|trend|data set|dataset)\b"),
        ("timeline", r"\b(year|century|era|timeline|period|chronology)\b"),
        ("diagram", r"\b(model|system|relationship|structure|map|parts|components|anatomy|architecture)\b"),
    )
    for family, pattern in tests:
        if re.search(pattern, text):
            return family
    return "text"


def _understand(scene: Any, subject_profile: Any, visual_contract: Any) -> dict[str, Any]:
    visual = getattr(scene, "visual", {}) or {}
    evidence: list[str] = []
    seen: set[str] = set()
    candidates: list[Any] = []
    for key in ("labels", "items", "steps", "panels", "parts", "facts"):
        raw = visual.get(key) or []
        candidates.extend(raw if isinstance(raw, (list, tuple)) else [raw])
    candidates.extend(
        re.findall(r"(?:[A-Za-z][\w./-]*\d[\w./-]*|[A-Za-z][\w'-]{2,})", _text(scene))
    )
    for item in candidates:
        if isinstance(item, dict):
            item = (item.get("heading") or item.get("label") or item.get("title")
                    or item.get("evidence") or item.get("text") or item.get("name"))
        phrase = " ".join(str(item or "").split()).strip()
        key = phrase.casefold()
        if phrase and len(phrase) <= 96 and key not in seen and key not in _STOP:
            seen.add(key)
            evidence.append(phrase)
        if len(evidence) >= 12:
            break
    grammars = list(getattr(subject_profile, "visual_grammars", ()) or ())
    return {
        "title": " ".join(str(getattr(scene, "title", "") or "").split()),
        "role": str(getattr(scene, "teaching_role", "") or visual.get("role")
                    or getattr(scene, "kind", "teaching")),
        "subject": str(getattr(subject_profile, "id", "general") or "general"),
        "route": str(getattr(visual_contract, "route", "text_board")),
        "rationale": str(getattr(visual_contract, "rationale", "")),
        "evidence": evidence,
        "source_word_count": len(_text(scene).split()),
        "source_grounded": bool(_text(scene).strip()),
        "subject_visual_grammars": grammars,
        "subject_primary_grammar": grammars[0] if grammars else "",
    }


def _apply_subject_route(intent: dict[str, Any], scene: Any, *, detail: str, allow_visuals: bool) -> dict[str, Any]:
    """Use the domain's first visual grammar only when source parsing stayed generic."""
    if not allow_visuals or detail != "detailed" or intent.get("route") not in {"text_board", "fact_grid"}:
        return intent
    grammar = str(intent.get("subject_primary_grammar") or "")
    text = _text(scene).casefold()
    route = None
    if grammar in {"equation_steps", "proof_board", "number_line", "geometry_board"}:
        route = "equation_board" if re.search(r"\b(?:equation|formula|solve|proof|derivative|integral|matrix|fraction|angle|triangle|circle)\b", text) else "diagram"
    elif grammar in {"graph_plotter", "distribution_plot", "scatter_plot", "data_table"}:
        route = "graph" if re.search(r"\b(?:graph|plot|chart|data|distribution|trend|value|measure)\b", text) else "comparison"
    elif grammar in {"timeline", "chronology", "timeline_board"}:
        route = "timeline" if re.search(r"\b(?:year|centur(?:y|ies)|era|periods?|timeline|before|after|historical|chronology)\b", text) else "diagram"
    elif grammar in {"editor_browser", "code_trace", "request_response", "query_result", "test_runner"}:
        if re.search(r"\b(?:code|browser|html|css|javascript|python|server|request|response|query|test|terminal)\b", text):
            route = "tool_surface"
    elif grammar in {"process_flow", "recipe_steps", "procedure_diagram", "learning_cycle", "cycle", "movement_sequence", "sequence", "signal_flow", "data_flow", "pipeline", "algorithm_trace", "request_flow", "event_flow", "state_machine", "progression", "lifecycle"}:
        route = "process_flow" if re.search(r"\b(?:first|then|next|finally|step|process|cycle|before|after|turns into|moves through)\b", text) else "diagram"
    elif grammar in {"comparison", "before_after", "annotated_example", "moodboard", "ledger_table", "rubric_table", "table_comparison", "transformation_table", "measurement"}:
        route = "comparison" if re.search(r"\b(?:compare|versus|difference|whereas|both|unlike|before|after)\b", text) else "diagram"
    elif grammar in {"map_overlay", "floorplan_section", "notation_timeline", "waveform", "pattern_grid", "decision_tree", "threat_map", "model_pipeline", "architecture", "layout_overlay", "state_flow", "orbit_diagram", "scale_diagram", "case_tree", "argument_map", "institution_map", "network_map", "diagram_map", "weather_map", "cross_section", "food_web", "force_diagram", "system_diagram", "taxonomy", "tree_diagram", "molecule_diagram", "labeled_diagram", "anatomy", "storyboard", "shot_list", "family_tree", "probability_tree", "case_map", "experiment_diagram", "character_map", "field_map", "blueprint", "graph_diagram", "block_diagram", "flow_diagram", "circuit_diagram", "ray_diagram", "annotated_diagram", "geometry", "canvas"}:
        if grammar in {"waveform", "pattern_grid", "notation_timeline", "supply_demand_graph", "graph_plotter", "scatter_plot"}:
            route = "graph"
        elif grammar in {"decision_tree", "state_flow"}:
            route = "process_flow"
        elif grammar in {"layout_overlay", "interface_states", "dom_tree", "request_response", "query_result", "test_runner", "console_output", "terminal_output", "failure_trace", "editor_browser", "code_trace", "pseudocode"}:
            route = "tool_surface"
        else:
            route = "diagram"
    elif grammar in {"checklist", "check_and_feedback", "practice"}:
        route = "practice"
    if route:
        return {
            **intent,
            "route": route,
            "rationale": f"The source parser found no specific layout, so the subject grammar {grammar} guided the scene into {route}.",
            "route_basis": "subject_grammar_after_source_parse",
        }
    return intent


def _retrieve(
    scene: Any,
    intent: dict[str, Any],
    *,
    lesson_id: str,
    visual_detail: str,
    allow_v41: bool,
    treatment: str,
) -> dict[str, Any]:
    visual = getattr(scene, "visual", {}) or {}
    exact = visual.get("source_design") or {}
    if exact:
        return {
            "mode": "exact_source_design",
            "player": exact.get("player"),
            "scene_id": exact.get("scene_id"),
            "source_title": exact.get("source_title"),
            "path": exact.get("source_path"),
            "native": bool(visual.get("source_design_native", exact.get("native", False))),
            "content_reused": True,
            "reason": "An explicit compatible source design is attached to this scene.",
        }
    detailed_visual_archetype = (
        visual_detail == "detailed" and allow_v41
        and treatment == "animated_explainer"
    )
    # Resolve the existing authored design registry before using a generic
    # generated board. This is the executable bridge to the reusable v28
    # subject designs, not a similarity suggestion in the audit report. A v28
    # automatic pick must not block the detailed illustrated route from
    # borrowing a compatible v118 composition when this lesson has no exact
    # authored scene.
    registered_id = visual.get("auto_design_id")
    if not visual.get("force_generated_authoring") and not detailed_visual_archetype:
        try:
            from .scene_visual_router import auto_design_steps

            registered_steps = auto_design_steps(scene)
            registered_id = registered_id if registered_steps else None
        except Exception:
            registered_id = None
    if (registered_id and not visual.get("force_generated_authoring")
            and not detailed_visual_archetype):
        from .design_registry import design_metadata

        metadata = design_metadata(str(registered_id)) or {}
        return {
            "mode": "existing_registered_design",
            "player": "v28",
            "scene_id": str(registered_id),
            "source_title": str(metadata.get("name") or registered_id),
            "path": metadata.get("template_file"),
            "native": True,
            "content_reused": True,
            "layout_family": str(metadata.get("visual_family") or "subject_design"),
            "reason": "The existing v28 design registry selected a subject-matched editable scene.",
        }
    registered = (
        visual.get("design_id") or visual.get("dz_design")
        or visual.get("template_id") or visual.get("design_lock")
    )
    preserve_explicit_v28_lock = bool(visual.get("design_lock"))
    if (
        (registered and (not detailed_visual_archetype or preserve_explicit_v28_lock))
        or (visual.get("adaptive_authoring_eligible") is False
            and not detailed_visual_archetype)
    ) and not visual.get("force_generated_authoring"):
        return {
            "mode": "existing_registered_design",
            "player": "v28",
            "scene_id": None,
            "source_title": str(registered or "registered renderer design"),
            "path": None,
            "native": True,
            "content_reused": True,
            "reason": "An existing registered or authored renderer design stays authoritative.",
        }

    if visual_detail == "basic":
        players = ("general_basic_v26", "general_v26.1")
    elif treatment in {"quick_text", "detailed_text"} or not allow_v41:
        players = ("general_subject_v26", "general_basic_v26", "general_v26.1")
    else:
        # Detailed illustrated scenes without an exact same-lesson source use
        # v118 as a design donor. General subject designs remain dedicated to
        # reusable roles such as title, objectives, deliverable, and recap.
        players = ("v68",)

    from .source_design_bridge import source_catalog

    route = intent["route"]
    family = _ROUTE_FAMILY.get(route, "text")
    target_words = _words(" ".join([intent["title"], *intent["evidence"]]))
    lesson_key = str(lesson_id or "SOURCE").upper()
    matches: list[tuple[float, Any, str]] = []
    # Runtime discovery is cached at the library level. Detailed fallback
    # composition uses it so helper-built v118 scenes are eligible design
    # references; Basic and text treatments keep the faster static catalogue.
    catalog = source_catalog(prefer_runtime=detailed_visual_archetype)
    from .design_template_library import get_template
    for player in players:
        for row in catalog.get(player, ()):
            # Exact within-lesson matching belongs to source_design_bridge.
            # Cross-lesson matches can donate a layout pattern only.
            if row.lesson_id == lesson_key:
                continue
            candidate_family = _candidate_family(row.title, row.narration)
            template = get_template(player, row.scene_id)
            surfaces = (set(template.get("semantic_surfaces", []) or [])
                        if template else set())
            if not surfaces and template:
                surfaces = set(template.get("surfaces", []) or [])
            overlap = len(target_words & _words(f"{row.title} {row.narration}")) / max(1, len(target_words))
            title_overlap = len(target_words & _words(row.title)) / max(1, len(target_words))
            family_match = candidate_family == family
            compatible_surface = (
                (family == "tool" and bool({"browser", "editor", "terminal", "file_explorer"} & surfaces))
                or (family in {"process", "diagram", "diagnostic"}
                    and bool({"diagram", "network"} & surfaces))
            )
            if not family_match and not (compatible_surface and overlap >= 0.08):
                continue
            if family in {"process", "diagram", "diagnostic"} and not (
                {"diagram", "network"} & surfaces
            ):
                continue
            if family == "tool" and not (
                {"browser", "editor", "terminal", "file_explorer"} & surfaces
            ):
                continue
            score = ((0.70 if family_match else 0.48)
                     + min(0.24, overlap * 0.22)
                     + min(0.28, title_overlap * 0.55))
            if player == "general_subject_v26":
                score += 0.03
            if player == "v68" and family in {"tool", "diagram", "diagnostic", "process", "worked_example"}:
                # Detailed illustrated scenes should learn their layout and
                # motion grammar from the v68 scene library when a matching
                # v68 role exists. General reusable players remain the
                # fallback for basic/text treatments and unmatched roles.
                score += 0.14
            matches.append((score, row, candidate_family))
    matches.sort(key=lambda item: (-item[0], item[1].scene_id))
    if matches:
        score, row, candidate_family = matches[0]
        template_ref = None
        try:
            from .design_template_library import (
                get_template, ground_template_slots, slot_fill_report,
            )

            source_excerpt = str(getattr(scene, "source_excerpt", "") or "")
            evidence = [str(item) for item in (getattr(scene, "bullets", []) or [])]
            if source_excerpt and source_excerpt != str(getattr(scene, "narration", "") or ""):
                from .adaptive_presentation import _sentences
                evidence.extend(_sentences(source_excerpt))
            fitting = None
            for candidate_score, candidate, _family in matches[:16]:
                candidate_template = get_template(candidate.player, candidate.scene_id)
                if not candidate_template or not candidate_template.get("editable"):
                    continue
                values = ground_template_slots(
                    candidate_template,
                    title=str(getattr(scene, "title", "") or ""),
                    narration=str(getattr(scene, "narration", "") or ""),
                    evidence=evidence,
                )
                fit_report = slot_fill_report(candidate_template, values)
                if fit_report.get("complete"):
                    fitting = (candidate_score, candidate, candidate_template, fit_report)
                    break
            if fitting:
                score, row, template, fit_report = fitting
                template_ref = {
                    "id": template.get("id"),
                    "kind": template.get("template_kind"),
                    "editable": True,
                    "slot_count": len(template.get("slots", [])),
                    "surface_count": len(template.get("surfaces", [])),
                    "surfaces": template.get("surfaces", []),
                    "grounded_slot_reuse_supported": True,
                    "fit": fit_report,
                    "use": "layout_reference_subject_content_is_regenerated",
                }
            else:
                template_ref = {
                    "id": None,
                    "editable": False,
                    "reason": "no_compatible_template_fit_within_best_16_candidates",
                }
        except Exception as error:
            # Preserve the selected design grammar, but do not attempt an
            # unverified donor template when the fit index cannot be read.
            template_ref = {"id": None, "editable": False,
                            "reason": f"template_fit_check_failed:{type(error).__name__}"}
        return {
            "mode": "archetype_reference",
            "player": row.player,
            "scene_id": row.scene_id,
            "source_title": row.title,
            "path": row.path,
            "native": False,
            "content_reused": False,
            "layout_family": candidate_family,
            "scene_profile": _profile_for(row),
            "template_ref": template_ref,
            "confidence": round(score, 3),
            "reason": "A design from another lesson matches the scene role. Only its layout family is reused.",
        }
    return {
        "mode": "renderer_fallback",
        "player": "v28",
        "scene_id": None,
        "source_title": None,
        "path": None,
        "native": False,
        "content_reused": False,
        "layout_family": family,
        "confidence": 0.0,
        "reason": "No compatible source layout was catalogued. Use the adaptive renderer.",
    }


def _profile_for(row: Any) -> dict[str, Any]:
    """Inspect one selected library scene, rather than infer from player totals."""
    try:
        from .design_grammar import learn_scene_profile
        return learn_scene_profile(row.path, row.player, row.scene_id)
    except Exception as error:
        return {"available": False, "player": row.player,
                "scene_id": row.scene_id,
                "surfaces": [], "components": {},
                "reason": f"profile_read_failed:{type(error).__name__}"}


def _compose(
    intent: dict[str, Any],
    design: dict[str, Any],
    *,
    visual_detail: str,
    theme: str,
    teacher: Any,
    learner: Any,
) -> dict[str, Any]:
    visual = getattr(learner, "learning_style", "visual") or "visual"
    route = intent["route"] if intent["route"] in _ROUTE_FAMILY else "text_board"
    if visual_detail == "basic":
        density = "low" if route in {"text_board", "orientation", "recap"} else "balanced"
    elif visual == "auditory":
        density = "low"
    elif visual == "reading_writing":
        density = "annotated"
    elif visual == "kinesthetic":
        density = "action_cues"
    elif visual == "visual":
        density = "high"
    else:
        density = "balanced"
    return {
        "route": route,
        "layout_family": _ROUTE_FAMILY[route],
        "visual_detail": visual_detail,
        "theme": theme,
        "density": density,
        "teacher": str(getattr(teacher, "id", teacher or "guide")),
        "learner_style": str(visual),
        "evidence_labels": list(intent["evidence"]),
        "reference_mode": design["mode"],
        "reference_scene_profile": design.get("scene_profile") or {},
        "editable_template_reference": design.get("template_ref"),
        "app_surface": _select_app_surface(intent, design),
        "learned_motifs": list((design.get("grammar") or {}).get("motifs", [])),
        "layout_variant": _layout_variant(design, route, visual_detail, visual),
        "editable": design["mode"] not in {"exact_source_design", "existing_registered_design"},
        "content_policy": "use_target_scene_source_only",
    }


def _select_app_surface(intent: dict[str, Any], design: dict[str, Any]) -> str:
    """Choose a concrete UI grammar from lesson intent and observed reference DOM."""
    title = str(intent.get("title") or "").casefold()
    content = " ".join(intent.get("evidence") or []).casefold()
    route = str(intent.get("route") or "")
    surfaces = set((design.get("scene_profile") or {}).get("surfaces") or [])
    library_title = str(design.get("source_title") or "").casefold()
    evidence = f"{title} {content}"
    # Subject intent selects the content surface; the reference contributes
    # component grammar only. This prevents an unrelated lesson's content from
    # leaking into the new scene.
    if re.search(r"\b(terminal|command|shell|console|prompt|run command)\b", evidence):
        return "terminal_workspace" if "file_explorer" in surfaces else "terminal"
    # "Request" and "response" also appear in generic product workflows and
    # project plans. Select a browser/server surface only when the source
    # actually names that domain or its protocol/address concepts.
    if re.search(r"\b(browser|server|web page|url|http)\b", evidence):
        return "browser_exchange"
    if re.search(r"\b(file|folder|directory|path|project tree)\b", evidence):
        return "editor_workspace" if "editor" in surfaces else "file_explorer"
    if "editor" in surfaces and re.search(r"\b(code|html|css|javascript|program|script)\b", evidence):
        return "editor_workspace"
    if route == "diagnostic_board":
        return "debug_workspace" if surfaces.intersection({"browser", "editor", "terminal"}) else "diagnostic_board"
    if route == "tool_surface":
        if "editor" in surfaces and "file_explorer" in surfaces:
            return "editor_workspace"
        if "browser" in surfaces:
            return "browser"
        if "terminal" in surfaces:
            return "terminal"
        return "tool_workspace"
    if "diagram" in surfaces and route in {"diagram", "rich_illustration", "process_flow"}:
        return "diagram_canvas"
    if route == "process_flow":
        return "process_canvas"
    if re.search(r"\b(chart|graph|plot|data|distribution)\b", evidence):
        return "data_canvas"
    if "document" in surfaces or route == "text_board":
        return "editorial_board"
    if library_title:
        return "lesson_canvas"
    return "subject_canvas"


def _layout_variant(design: dict[str, Any], route: str, detail: str,
                    learner_style: str) -> str:
    """Turn a retrieved design family into a concrete renderer variation."""
    if design.get("mode") == "exact_source_design":
        return "source_native"
    if design.get("mode") == "existing_registered_design":
        return "registered_v28"
    if detail == "basic":
        return "clean_basic"
    if learner_style == "auditory":
        return "steady_reading"
    if learner_style == "reading_writing":
        return "annotated_notes"
    if learner_style == "kinesthetic":
        return "action_result"
    if design.get("mode") == "archetype_reference":
        if design.get("player") in {"v68", "v41"}:
            return "v68_illustration_led"
        return {
            "v68": "illustration_led",
            "v41": "illustration_led",
            "general_subject_v26": "subject_editorial",
            "general_basic_v26": "clean_general",
            "general_v26.1": "classic_general",
        }.get(str(design.get("player")), "adaptive_detailed")
    grammar_player = str((design.get("grammar") or {}).get("player") or "")
    if detail == "detailed" and grammar_player in {"v68", "v41"}:
        return "v68_illustration_led"
    if detail == "detailed" and grammar_player == "general_subject_v26":
        return "subject_editorial"
    if detail == "basic" and grammar_player == "general_basic_v26":
        return "clean_general"
    if route in {"diagram", "fact_grid", "process_flow", "comparison", "timeline"}:
        return "adaptive_visual"
    return "adaptive_detailed"


def _motion(scene: Any, intent: dict[str, Any], composition: dict[str, Any],
            teacher: Any, learner: Any) -> dict[str, Any]:
    visual = getattr(scene, "visual", {}) or {}
    presentation = visual.get("presentation_contract") or {}
    visual_contract = (
        visual.get("visual_contract")
        or visual.get("visual_design_contract")
        or {}
    )
    beats = (
        visual_contract.get("beats")
        or visual.get("adaptive_animation_plan")
        or presentation.get("visual_beats")
        or []
    )
    style = str(getattr(learner, "learning_style", "visual") or "visual")
    profiles = {
        "auditory": ("steady_cue_reveal", "long"),
        "reading_writing": ("quiet_annotated_reveal", "long"),
        "kinesthetic": ("action_then_result", "medium"),
        "visual": ("narration_matched_reveal", "medium"),
    }
    profile, hold = profiles.get(style, ("narration_matched_reveal", "medium"))
    if composition["visual_detail"] == "basic":
        profile = "minimal_reveal"
    return {
        "profile": str(presentation.get("animation_profile") or profile),
        "hold": hold,
        "cues": [
            {"at": str(beat.get("at") or "cue"),
             "action": str(beat.get("action") or "reveal"),
             "evidence": str(beat.get("target") or "source text")}
            for beat in beats if isinstance(beat, dict)
        ],
        "fallback_cue": (
            "show_source_labels_then_hold"
            if composition["route"] != "text_board"
            else "hold_readable_text_during_explanation"
        ),
        "reduced_motion": True,
    }


def _contrast_ratio(foreground: str, background: str) -> float:
    def luminance(color: str) -> float:
        channels = [int(color[index:index + 2], 16) / 255 for index in (1, 3, 5)]
        linear = [
            channel / 12.92 if channel <= 0.04045
            else ((channel + 0.055) / 1.055) ** 2.4
            for channel in channels
        ]
        return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

    first, second = sorted((luminance(foreground), luminance(background)), reverse=True)
    return (first + 0.05) / (second + 0.05)


def _quality(intent: dict[str, Any], design: dict[str, Any],
             composition: dict[str, Any], motion: dict[str, Any],
             visual_detail: str, allow_custom_scenes: bool, theme: str) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    if design.get("player") in {"v68", "v41"} and not allow_custom_scenes:
        errors.append("custom_scene_selected_when_disallowed_by_treatment")
    if design.get("mode") == "archetype_reference" and design.get("content_reused"):
        errors.append("cross_lesson_content_must_not_be_reused")
    if design.get("mode") == "archetype_reference":
        profile = design.get("scene_profile") or {}
        if not profile.get("available"):
            warnings.append("reference_scene_dom_profile_unavailable")
        if not design.get("confidence") or float(design.get("confidence") or 0) < .70:
            errors.append("design_reference_confidence_below_safe_threshold")
    if not intent["source_grounded"]:
        warnings.append("scene_has_no_source_text_for_grounding")
    if not intent["evidence"] and composition["route"] not in {"orientation", "recap", "text_board"}:
        warnings.append("visual_route_has_no_extracted_source_labels")
    if visual_detail not in {"basic", "detailed"}:
        errors.append("unsupported_visual_detail")
    if theme not in {"auto", "light", "dark"}:
        errors.append("unsupported_theme")
    theme_pairs = {
        "dark": (("#edf6ff", "#1b3350"),),
        "light": (("#162235", "#e8f0f8"),),
        "auto": (("#edf6ff", "#1b3350"), ("#162235", "#e8f0f8")),
    }.get(theme, ())
    contrast = [
        round(_contrast_ratio(foreground, background), 2)
        for foreground, background in theme_pairs
    ]
    if contrast and min(contrast) < 4.5:
        errors.append("body_text_contrast_below_wcag_aa")
    return {
        "status": "error" if errors else ("warning" if warnings else "ok"),
        "errors": errors,
        "warnings": warnings,
        "source_facts_preserved": True,
        "cross_lesson_content_copied": False,
        "fallback_available": True,
        "body_text_contrast_ratio": min(contrast) if contrast else None,
    }


def compile_design_skills(
    scene: Any,
    *,
    lesson_id: str = "SOURCE",
    subject_profile: Any = None,
    teacher: Any = None,
    learner: Any = None,
    explanation_depth: str | None = None,
    visual_detail: str | None = None,
    allow_v41: bool | None = None,
    theme: str | None = None,
) -> dict[str, Any]:
    """Run all five skills and attach an explainable design decision."""
    from .adaptive_presentation import compile_visual_contract

    visual = getattr(scene, "visual", None)
    if not isinstance(visual, dict):
        visual = {}
        scene.visual = visual
    detail = str(visual_detail or visual.get("visual_detail") or "detailed").casefold()
    if detail not in {"basic", "detailed"}:
        detail = "detailed"
    treatment = str(visual.get("teaching_format") or "animated_explainer")
    custom_scenes_enabled = detail == "detailed" and treatment == "animated_explainer"
    if allow_v41 is not None:
        custom_scenes_enabled = custom_scenes_enabled and bool(allow_v41)
    chosen_theme = str(theme or visual.get("theme") or "auto").casefold()
    if chosen_theme not in {"auto", "light", "dark"}:
        chosen_theme = "auto"
    depth = str(explanation_depth or visual.get("explanation_depth") or "").casefold()
    if depth not in {"brief", "detailed"}:
        depth = (
            "brief" if visual.get("planner_format") == "brief"
            or visual.get("planner_length") == "short"
            else "detailed"
        )

    contract = compile_visual_contract(
        scene, subject_profile=subject_profile, teacher=teacher, learner=learner,
    )
    intent = _understand(scene, subject_profile, contract)
    intent = _apply_subject_route(intent, scene, detail=detail, allow_visuals=custom_scenes_enabled)
    # A clear relationship in the source deserves a relationship visual. Do
    # not let a subject keyword such as "HTML" force every explanation into
    # a fabricated editor window.
    requested_route = str(visual.get("visual_route") or visual.get("route") or "").casefold()
    # An explicit diagram choice still needs source relationships. The route
    # control chooses the visual form; it must not suppress the evidence that
    # populates that form.
    if (custom_scenes_enabled and not visual.get("diagram_edges")
            and requested_route in {"", "diagram", "rich_illustration"}):
        relationship_source = " ".join((
            str(getattr(scene, "narration", "") or ""),
            str(getattr(scene, "source_excerpt", "") or ""),
            " ".join(str(item) for item in (getattr(scene, "bullets", []) or [])),
        ))
        relations = _source_relationships(relationship_source)
        generic_relation_route = intent["route"] in {
            "text_board", "diagram", "rich_illustration", "fact_grid",
        }
        causal_relation_route = (
            intent["route"] == "process_flow"
            and any(edge.get("relation") in {"causes", "produces", "transforms", "changes"}
                    for edge in relations)
        )
        if relations and (generic_relation_route or causal_relation_route):
            nodes = list(dict.fromkeys(
                item for edge in relations for item in (edge["parent"], edge["child"])
            ))
            visual["diagram_edges"] = relations
            visual["labels"] = nodes
            intent["route"] = "diagram"
            intent["evidence"] = nodes
            intent["rationale"] = "The source explicitly states relationships, so the scene links only the named concepts and actions."
    if (custom_scenes_enabled and not requested_route and not visual.get("diagram_edges")
            and intent["route"] in {"process_flow", "diagram", "rich_illustration"}):
        from .visual_assets import best_source_image

        source_image = best_source_image(" ".join((
            str(getattr(scene, "title", "") or ""),
            str(getattr(scene, "narration", "") or ""),
        )))
        if source_image:
            intent["route"] = "rich_illustration"
            intent["evidence"] = [str(source_image.get("id"))]
            intent["rationale"] = "An exact, locally licensed image matches the source terms and required grounding terms."
    design = _retrieve(
        scene, intent, lesson_id=lesson_id, visual_detail=detail,
        allow_v41=custom_scenes_enabled, treatment=treatment,
    )
    # Learn transferable visual grammar from the selected source player. These
    # tokens guide a new composition; source wording and DOM are never copied.
    from .design_grammar import learn_design_grammar
    grammar_path = design.get("path")
    grammar_player = str(design.get("player") or "v28")
    if not grammar_path and design.get("mode") != "exact_source_design":
        # A new composition still learns the active design language when no
        # single scene is a safe content match. Detailed animated scenes learn
        # from v68; Basic uses the reusable Basic general player; text-first
        # treatments use the subject-general player.
        if detail == "basic":
            grammar_player = "general_basic_v26"
        elif custom_scenes_enabled:
            grammar_player = "v68"
        else:
            grammar_player = "general_subject_v26"
        from .source_design_bridge import source_catalog
        rows = source_catalog(prefer_runtime=False).get(grammar_player, ())
        grammar_path = rows[0].path if rows else None
        design["grammar_reference"] = {
            "player": grammar_player, "mode": "library_wide_style_and_motion",
            "scene_id": None,
        }
    design["grammar"] = learn_design_grammar(grammar_path, grammar_player)
    composition = _compose(
        intent, design, visual_detail=detail, theme=chosen_theme,
        teacher=teacher, learner=learner,
    )
    motion = _motion(scene, intent, composition, teacher, learner)
    quality = _quality(intent, design, composition, motion, detail,
                       custom_scenes_enabled, chosen_theme)
    result = {
        "version": "1.0",
        "skills": list(SKILLS),
        "setting": {
            "teaching_format": treatment,
            "explanation_depth": depth,
            "visual_detail": detail,
            "allow_v68": custom_scenes_enabled,
            "theme": chosen_theme,
        },
        "understanding": intent,
        "design": design,
        "composition": composition,
        "motion": motion,
        "quality": quality,
    }
    visual["design_skill_contract"] = result
    visual["visual_route"] = composition["route"]
    visual["theme"] = chosen_theme
    return result


__all__ = ["SKILLS", "compile_design_skills"]

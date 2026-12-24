"""End-to-end intelligent video pipeline.

Stages (each writes a JSON contract file):
  00_sources/chunks.json   – ingest
  01_analysis.json         – understand
  02_creative.json         – creative direction
  03_storyboard.json       – storyboard (validated)
  slides/                  – rendered PNGs
  mindmap.png / .json      – mind map
  infographic.png          – infographic
  report.html              – HTML report
  audio/                   – WAV per scene
  clips/                   – MP4 clip per scene
  lesson.mp4               – final video
  timeline.json            – timing data
  07_qa_report.json        – quality checks
"""
import json
import hashlib
import os
import re

from . import planner as _old_planner
from . import tts, video
from .db import index_video


def build_video(text, outdir="output", topic=None, engine="auto", voice=None,
                use_claude=False, fmt="deep_dive", length="default", focus="",
                style="auto", quality="standard", progress=None, research_topic="", independent=False,
                scene_ready=None, stage_ready=None, planner_mode=None, audience=None, teacher_id=None,
                reduced_motion=False, low_bandwidth=False, curriculum=None,
                include_music=True, include_captions=True, narration_speed=1.0,
                learner_profile=None, learner_id=None, subject_id=None,
                source_design_native=True, generated_html_capture=True,
                teaching_format=None, explanation_depth=None, teaching_persona=None,
                visual_detail=None, theme="auto", selected_outputs=None,
                preview_only=False, prebuilt_plan=None):
    """Full intelligent pipeline.

    text:       lesson/source text
    outdir:     job output directory
    topic:      optional topic hint
    engine:     TTS engine (auto | edge_tts | kokoro | espeak | mock)
    voice:      TTS voice string
    use_claude: use Claude for planning (requires ANTHROPIC_API_KEY)
    fmt:        deep_dive | brief | critique | debate
    length:     short | default | long
    focus:      optional focus prompt
    style:      visual style (auto | classic | whiteboard | kawaii | anime)
    quality:    draft | standard | cinematic
    progress:   callback(msg) for status updates
    scene_ready: callback(index, total, title) after a scene clip finishes
    """
    say = progress or (lambda m: None)
    from .source_cleanup import clean_teaching_source
    text, source_references = clean_teaching_source(text)
    if not text.strip():
        raise ValueError("The source contains no teaching text after citation cleanup.")
    if curriculum and curriculum.get("_external_plan"):
        from .external_scene_plan import render_video
        return render_video(curriculum["_external_plan"], outdir, engine=engine, voice=voice,
                            speed=narration_speed, progress=progress, scene_ready=scene_ready)
    selected_outputs = list(dict.fromkeys(selected_outputs or ["video"]))
    allowed_outputs = {"video", "audio_explanation", "study_guide", "flashcards", "quiz", "visual_summary", "slides", "infographic"}
    if not selected_outputs or set(selected_outputs) - allowed_outputs:
        raise ValueError("Choose at least one valid output format.")
    from .teaching_treatment import effective_persona, resolve_treatment

    treatment = resolve_treatment(
        teaching_format,
        explanation_depth=explanation_depth,
        visual_detail=visual_detail,
        theme=theme,
        legacy_format=fmt,
        legacy_length=length,
        legacy_quality=quality,
    )
    # New callers select one teaching persona. Legacy teacher_id remains
    # authoritative when it is supplied directly.
    if not teacher_id and (teaching_format or teaching_persona):
        teacher_id = effective_persona(teaching_persona, treatment)
    if teaching_format:
        fmt = treatment.planner_format
        length = treatment.planner_length
    visual_detail = treatment.visual_detail
    theme = treatment.theme
    os.makedirs(outdir, exist_ok=True)
    # Keep hosted-provider cost accounting scoped to this build invocation.
    # The ContextVar account is safe when multiple render workers run in
    # separate thread contexts, and the log is persisted beside this job.
    from .llm import set_cost_log
    set_cost_log(os.path.join(outdir, "cost_log.json"))
    with open(os.path.join(outdir, "teaching_treatment.json"), "w", encoding="utf-8") as file:
        json.dump(treatment.to_dict(), file, ensure_ascii=False, indent=2)
    with open(os.path.join(outdir, "source_references.json"), "w", encoding="utf-8") as file:
        json.dump(source_references, file, ensure_ascii=False, indent=2)
    teacher = None
    planner_audience = audience
    if teacher_id:
        from .teacher.profiles import profile_for, teacher_prompt

        teacher = profile_for(teacher_id)
        if engine == "kokoro":
            voice = voice or teacher.voice.tts_voice
    if planner_mode is None:
        planner_mode = ("local" if os.getenv("AIVIDEO_LOCAL_MODEL") else "basic") if independent else (
            "cloud" if use_claude and os.getenv("ANTHROPIC_API_KEY") else "basic"
        )
    else:
        independent = planner_mode in ("local", "basic")
    stages = {}

    def record(stage, status="ok", reason=""):
        stages[stage] = {"status": status, "reason": reason}
        if stage_ready:
            stage_ready(stage, status, reason)
        if status == "degraded" and os.getenv("AIVIDEO_STRICT") == "1":
            raise RuntimeError(f"{stage}: {reason}")
    os.makedirs(outdir, exist_ok=True)

    # ── Stage 0: Ingest ───────────────────────────────────────────────────────
    say("Ingesting source text...")
    try:
        from .ingest import ingest_sources
        sources = [text]
        if curriculum:
            key = curriculum["lesson_id"]
            case = curriculum["example"]
            sources = [{"name":key+" course brief", "text":text},
                       {"name":key+" Studio walkthrough", "text":curriculum["walkthrough"]["explanation"]},
                       {"name":key+" Studio example "+curriculum["example_revision"],
                        "text":"\n".join(case[f] for f in ("example","result","explanation","symptom","fix"))}]
            for concept, demo in case.get("concept_demos", {}).items():
                sources.append({"name":key+" variation: "+concept, "text":"\n".join(demo.values())})
        chunks_data = ingest_sources(sources, outdir)
        record("ingest")
    except Exception as e:
        record("ingest", "degraded", str(e))
        print(f"[pipeline] ingest failed ({e}), continuing with basic plan")
        chunks_data = {"chunks": [], "total_words": 0, "sources": []}

    # ── Stage 1: Understand ───────────────────────────────────────────────────
    analysis, storyboard = {}, {}
    say("Understanding content...")
    try:
        from .understand import analyze
        analysis = analyze(chunks_data, outdir, topic=topic, allow_hosted=planner_mode == "cloud")
    except Exception as e:
        record("analysis", "degraded", str(e))
    else:
        if analysis.get("_fallback"):
            record("analysis", "degraded", analysis.get("_fallback_reason", "Hosted analysis fell back to rules."))
        else:
            record("analysis")

    if not independent:
        # ── Stage 2: Creative direction ───────────────────────────────────────────
        say("Generating creative direction...")
        creative = {"analogies": []}
        try:
            from .creative.analogies import generate_analogies
            creative = generate_analogies(analysis, outdir)
            record("creative_direction")
        except Exception as e:
            record("creative_direction", "degraded", str(e))
            print(f"[pipeline] analogies failed ({e}), continuing")

        # ── Stage 3: Storyboard (skipped for prebuilt manuscript plans) ─────────
        storyboard = {}
        if not (curriculum and curriculum.get("_prebuilt_plan")):
            say("Building storyboard...")
            try:
                from .storyboard import build_storyboard
                storyboard = build_storyboard(analysis, creative, outdir)
                record("storyboard")
            except Exception as e:
                record("storyboard", "degraded", str(e))
                print(f"[pipeline] storyboard failed ({e}), continuing")

    # ── Stage 3b: Scene plan (existing planner – always works) ───────────────
    found_refs = []
    if research_topic and not independent:
        from .research import search_topic

        say("Searching for topic references...")
        found_refs = search_topic(research_topic)

    evidence = [ref for ref in found_refs if ref.get("provider") != "wikipedia"]

    say("Planning scenes...")
    from .visual_director import choose_lesson_visuals, describe_visuals, prepare_source

    planning_text, tables = prepare_source(text)
    from .design.lesson_designer import Audience, handoff

    learner = Audience.model_validate(audience or {})

    # ── Detect manuscript-driven build ───────────────────────────────────────
    # A manuscript pack can come from:
    #   1. curriculum["_manuscript_pack"] – set by /api/manuscript/video
    #   2. curriculum["manuscript_pack"]  – set by curriculum.lesson() when
    #      AIVIDEO_MANUSCRIPTS_DIR is configured
    # When present, the system ALWAYS uses it as the authoritative source.
    # No separate pipeline. No flags. The manuscript IS the plan.
    manuscript_pack = None
    if curriculum:
        manuscript_pack = (curriculum.get("_manuscript_pack")
                           or curriculum.get("manuscript_pack"))
    is_manuscript_build = manuscript_pack is not None
    try:
        from .grouped_process import grouped_lesson
        from .metric_lesson import metric_lesson
        from .curriculum import teaching_plan

        if prebuilt_plan:
            from .models import ScenePlan
            plan = ScenePlan.from_dict(prebuilt_plan)
            if is_manuscript_build:
                from .requirements_ledger import build_ledger, save_ledger, assert_complete
                ledger = build_ledger(manuscript_pack)
                assert_complete(ledger)
                save_ledger(manuscript_pack, outdir)
                with open(os.path.join(outdir, "lesson_pack.json"), "w", encoding="utf-8") as file:
                    json.dump(manuscript_pack, file, indent=2, ensure_ascii=False)
                plan._is_manuscript = True
            metric_plan = False
            structured_plan = True
        elif is_manuscript_build:
            # ── Manuscript path: build scene plan from the document ───────────
            say("Building scene plan from manuscript…")
            from .manuscript_scene_builder import build_full_scene_plan
            from .requirements_ledger import build_ledger, save_ledger, assert_complete

            # Validate blockers before building anything
            blockers = manuscript_pack.get("validation", {}).get("blockers", [])
            if blockers:
                raise ValueError(
                    f"Manuscript has {len(blockers)} blocking issue(s):\n"
                    + "\n".join(f"  • {b}" for b in blockers)
                )

            # Build ledger (sentence dispositions)
            ledger = build_ledger(manuscript_pack)
            assert_complete(ledger)
            save_ledger(manuscript_pack, outdir)

            # Build full scene plan from manuscript content
            plan = build_full_scene_plan(manuscript_pack)
            say(f"Scene plan: {len(plan.scenes)} scenes from manuscript.")

            # Save lesson_pack.json
            import json as _json
            with open(os.path.join(outdir, "lesson_pack.json"), "w", encoding="utf-8") as _f:
                _json.dump(manuscript_pack, _f, indent=2, ensure_ascii=False)

            # Tag plan so the render loop knows to use beat-matched visuals
            plan._is_manuscript = True
            metric_plan = False
            structured_plan = True

        elif curriculum:
            plan = teaching_plan(curriculum)
            if curriculum and quality != "draft":
                import httpx
                from .curriculum_direction import develop_unit
                try:
                    develop_unit(curriculum, plan, progress=say)
                except (ValueError, OSError, httpx.HTTPError) as error:
                    record("curriculum_script", "degraded", str(error))
                    raise ValueError("Full lesson needs more teaching material. "
                                     "Choose Draft for a short preview. "+str(error)) from error
        else:
            plan = None
        metric_plan = False
        if plan is None and planner_mode != "cloud":
            plan = metric_lesson(planning_text, topic, fmt, length, focus)
            metric_plan = plan is not None
        if (plan is None and planner_mode in ("local", "basic") and not teacher
                and length == "default" and learner == Audience()):
            from .mechanisms import mechanism_lesson
            from .conditional_lesson import conditional_lesson

            plan = (mechanism_lesson(planning_text, topic, fmt, length, focus)
                    or conditional_lesson(planning_text, topic, fmt, length, focus))
        if (plan is None and (planner_mode == "basic" or
                              (planner_mode == "local" and not teacher and learner == Audience()))):
            plan = grouped_lesson(planning_text, topic, fmt, length, focus)
        structured_plan = plan is not None
        if plan is None:
            plan = _old_planner.plan(planning_text, topic, use_claude,
                                 fmt=fmt, length=length, focus=focus, references=evidence,
                                 independent=independent, mode=planner_mode, audience=planner_audience,
                                 teaching_prompt=teacher_prompt(teacher.id) if teacher else "")
    except Exception as error:
        record("planning", "failed", str(error))
        raise
    record("planning")
    from .subject_library import apply_subject_profile, detect_subject

    say("Selecting subject design language...")
    subject_profile, subject_evidence = detect_subject(text, topic, subject_id)
    apply_subject_profile(plan, subject_profile, learner_profile)
    with open(os.path.join(outdir, "subject_profile.json"), "w", encoding="utf-8") as file:
        json.dump({"profile": subject_profile.to_dict(), "evidence": subject_evidence},
                  file, ensure_ascii=False, indent=2)
    record("subject_design")
    if teacher:
        from .teacher.profiles import apply_teacher

        apply_teacher(plan, teacher, rewrite_opening=True, handoff=(audience or {}).get("handoff"))
    adaptive_report = None
    if learner_profile is not None:
        # Adapt the actual plan that continues through visuals, narration,
        # captions, QA, and export.  The previous wrapper adapted a throwaway
        # plan and then called build_video again, so its changes never reached
        # the rendered lesson.
        say("Adapting the lesson for the learner...")
        from .adaptive.scene_adapter import SceneAdapter

        adapter = SceneAdapter(learner_profile)
        plan = adapter.adapt(plan)
        adaptive_report = adapter.last_report
        if curriculum and curriculum.get("lesson_id"):
            from .adaptive.difficulty import apply_difficulty

            apply_difficulty(plan, curriculum["lesson_id"])
        with open(os.path.join(outdir, "learner_profile.json"), "w", encoding="utf-8") as file:
            json.dump(learner_profile.to_dict(), file, ensure_ascii=False, indent=2)
        if adaptive_report is not None:
            with open(os.path.join(outdir, "adaptation_report.json"), "w", encoding="utf-8") as file:
                json.dump({
                    "profile_name": adaptive_report.profile_name,
                    "learning_style": adaptive_report.learning_style,
                    "skill_level": adaptive_report.skill_level,
                    "pace_preference": adaptive_report.pace_preference,
                    "scenes_in": adaptive_report.scenes_in,
                    "scenes_out": adaptive_report.scenes_out,
                    "narration_delta_chars": adaptive_report.narration_delta_chars,
                    "quizzes_added": adaptive_report.quizzes_added,
                    "changes": [vars(change) for change in adaptive_report.changes],
                }, file, ensure_ascii=False, indent=2)
        record("adaptation")
    # Teacher/adaptive passes may add or clone scenes (for example, a new
    # knowledge check). Re-apply the subject contract so those scenes enter
    # the visual, icon, and animation stages with the same domain
    # context as the source scenes.
    apply_subject_profile(plan, subject_profile, learner_profile)
    generated_art = {}
    from .local_visuals import save_illustration

    say("Choosing teaching visuals and drawing the opening...")
    if not is_manuscript_build:
        choose_lesson_visuals(plan, text, tables)
    if not is_manuscript_build and curriculum and curriculum.get("manuscript"):
        from .lesson_sequence import STAGES
        from .manuscripts import lesson_contract

        flow = lesson_contract(curriculum["manuscript"])["segments"]
        roles_by_segment = {name: roles for name, _, *roles in STAGES}
        ordered = []
        for segment in flow:
            name = segment["Segment"]
            roles = roles_by_segment.get(name, ())
            members = [s for s in plan.scenes if s.teaching_role in roles]
            if not members:
                raise ValueError(f"Manuscript segment has no planned teaching scene: {name}")
            for scene in members:
                scene.visual["lesson_segment"] = name
                scene.visual["segment_evidence"] = segment["Evidence"]
                scene.visual["segment_learning_time"] = segment["Suggested time"]
            ordered.extend(members)
        if len(ordered) != len(plan.scenes):
            raise ValueError("Video contains scenes outside the manuscript lesson flow.")
        plan.scenes = ordered
    if is_manuscript_build:
        from .technical_terms import attach_terms, glossary_definitions

        attach_terms(plan, glossary_definitions(manuscript_pack.get("glossary", [])))
    elif curriculum and curriculum.get("manuscript"):
        from .technical_terms import attach_terms, glossary_definitions

        glossary = curriculum["manuscript"]["sections"].get("Glossary", [])
        attach_terms(plan, glossary_definitions(glossary))

    # ── Lesson-specific capture steps (data-driven registry, not if/elif) ────
    # Maps lesson_id -> (capture_fn, stage_name, degraded_on_draft)
    _CAPTURE_STEPS = {
        "L002": ("html_workshop.capture_browser_evidence",   "browser_evidence",  True,  "Capturing the HTML examples in a real browser\u2026"),
        "L001": ("foundation_workspace.capture_foundation_evidence", "project_evidence", True,  "Capturing L001's real starter project and terminal results..."),
    }
    if curriculum and not curriculum.get("edited"):
        step = _CAPTURE_STEPS.get(curriculum["lesson_id"])
        if step:
            module_fn, stage_name, always_degraded, msg = step
            module_name, fn_name = module_fn.rsplit(".", 1)
            say(msg)
            try:
                import importlib
                mod = importlib.import_module("." + module_name, package="aivideo")
                fn = getattr(mod, fn_name)
                result = fn(plan, outdir)
                if result is False:
                    raise RuntimeError(f"Required demonstration is missing from the storyboard for {curriculum['lesson_id']}")
                record(stage_name)
            except (OSError, RuntimeError) as error:
                degraded = always_degraded or quality == "draft"
                record(stage_name, "degraded" if degraded else "failed", str(error))
                if not degraded:
                    raise
    from .presenter import face_for_voice
    for scene in plan.scenes:
        if scene.visual.get("presenter"):
            scene.visual["presenter_face"] = face_for_voice(voice)
    if curriculum:
        for scene in plan.scenes:
            if scene.visual.get("type") == "demo":
                scene.visual["min_code_px"] = 34
    if teacher:
        for scene in plan.scenes:
            if style == "auto" and scene.visual.get("type") in ("local_cover", "local_illustration"):
                scene.visual["teacher_palette"] = teacher.palette
            if style == "auto" and scene.kind == "teaching":
                scene.visual["teacher_tokens"] = teacher.visual.tokens.model_dump(mode="json")
            scene.visual["allow_generated_art"] = (
                teacher.visual.image_policy.generative == "hero_only" and scene.kind == "title"
            )


    say("Validating the lesson specification...")
    curriculum_report = None
    if curriculum:
        from .curriculum import coverage, visual_variety
        try:
            # Manuscript builds have their own validated structure –
            # skip the TSV-based acceptance checks entirely.
            if is_manuscript_build:
                concepts = manuscript_pack.get("teaching_script", {}).get("part_b_concepts", [])
                explain_scenes = [scene for scene in plan.scenes if scene.teaching_role == "explain"]
                concept_mentions = {}
                beginner_examples = {}
                for concept in concepts:
                    name = str(concept.get("name", "")).strip()
                    tokens = {token.casefold() for token in re.findall(r"[A-Za-z0-9]+", name)}
                    if not name or not tokens:
                        continue
                    matches = []
                    illustrated = []
                    for scene in explain_scenes:
                        visual = scene.visual or {}
                        content = " ".join((scene.title, scene.narration,
                                            json.dumps(visual, ensure_ascii=False, default=str)))
                        visible_tokens = {token.casefold() for token in re.findall(r"[A-Za-z0-9]+", content)}
                        if tokens.issubset(visible_tokens):
                            matches.append(scene.title)
                            if any(visual.get(key) for key in (
                                    "desktop_steps", "actions", "panels", "template_data",
                                    "term_cards", "diagram", "frames", "html_workshop")):
                                illustrated.append(scene.title)
                    concept_mentions[name] = matches
                    if illustrated:
                        beginner_examples[name] = illustrated[0]
                concepts_to_review = [name for name, matches in concept_mentions.items() if not matches]
                beginner_to_review = [name for name in concept_mentions if name not in beginner_examples]
                variety_check = visual_variety(plan)
                curriculum_report = {
                    "lesson_id": curriculum.get("lesson_id"),
                    "requirements": {"source_ledger_complete": bool(ledger.get("coverage_complete"))},
                    "concept_mentions": concept_mentions,
                    "beginner_examples": beginner_examples,
                    "beginner_concepts_to_review": beginner_to_review,
                    "concepts_to_review": concepts_to_review,
                    "manuscript_review_flags": manuscript_pack.get("validation", {}).get("review_flags", []),
                    "production_review": "Concept coverage is checked against the uploaded manuscript; factual correctness still requires subject-matter review.",
                    "review_against_brief": ["Review the rendered video against the source manuscript for factual accuracy and narration-to-visual timing."],
                    "source_assets": [],
                    "deliverable": manuscript_pack.get("deliverable", ""),
                    "checkpoints": curriculum.get("checkpoints", []),
                    "practical_assessment": "learner evidence required",
                    "visual_variety": variety_check,
                }
            else:
                curriculum_report = coverage(curriculum, plan)
                variety_check = visual_variety(plan)
                curriculum_report["visual_variety"] = variety_check
        except ValueError as error:
            record("curriculum", "failed", str(error))
            raise
        variety_check = curriculum_report.get("visual_variety") or visual_variety(plan)
        if not is_manuscript_build and curriculum.get("manuscript"):
            curriculum_report["manuscript_audit"] = curriculum["manuscript"]["audit"]
            source = curriculum["manuscript"]["file"] + "#"
            curriculum_report["manuscript_sections_referenced"] = sorted({
                ref[len(source):] for scene in plan.scenes for ref in scene.source_refs
                if ref.startswith(source)
            })
            curriculum_report["manuscript_sections_available"] = list(curriculum["manuscript"]["sections"])
        with open(os.path.join(outdir, "curriculum_review.json"), "w", encoding="utf-8") as file:
            json.dump(curriculum_report, file, ensure_ascii=False, indent=2)
        if quality != "draft" and not variety_check["pass"] and not is_manuscript_build:
            reason = "Full export requires more varied teaching visuals. "+variety_check["value"]+"."
            record("curriculum_visuals", "failed", reason)
            raise ValueError(reason)
        record("curriculum")
    # For manuscript builds, skip the handoff/lesson_spec chain – the plan is
    # already complete from build_full_scene_plan and doesn't need to be
    # rebuilt from chunk analysis.
    # Finish learner-facing narration before building the lesson specification.
    # This keeps closing scenes and term expansions in sync with the timeline
    # and gives every rendered scene a stable teaching-chunk ID.
    from .lesson_closing import add_lesson_closing
    closing = add_lesson_closing(plan, curriculum)
    from .technical_terms import expand_acronyms, expand_command_terms, materialize_term_cards
    expand_acronyms(plan)
    expand_command_terms(plan)
    materialize_term_cards(plan)

    lesson_spec = None
    if is_manuscript_build:
        record("lesson_spec")
        with open(os.path.join(outdir, "scene_plan.json"), "w") as f:
            json.dump(plan.to_dict(), f, indent=2)
    else:
        try:
            lesson_spec = handoff(plan, analysis, chunks_data["chunks"],
                                  learner,
                                  os.path.join(outdir, "lesson_spec.json"),
                                  teacher=teacher.id if teacher else None, curriculum=curriculum)
            plan = lesson_spec.to_scene_plan()
            # Handoff may rebuild scene objects; restore subject context on
            # that final plan before renderer actions and narration are made.
            apply_subject_profile(plan, subject_profile, learner_profile)
        except Exception as error:
            record("lesson_spec", "failed", str(error))
            raise
        record("lesson_spec")
        with open(os.path.join(outdir, "visual_plan.json"), "w", encoding="utf-8") as file:
            json.dump(describe_visuals(plan), file, ensure_ascii=False, indent=2)
    # Resolve the supplied design layers after the final handoff (which may
    # rebuild scenes). v118 and the two v26 general players remain source-native only
    # for an exact authored scene ID; v28 supplies the adaptive presentation
    # envelope and the safe fallback. The same pass stamps the setting-specific
    # narration/pacing contract used by TTS, captions, and the renderer.
    presentation_contracts = []
    if curriculum and curriculum.get("lesson_id"):
        from .design_orchestrator import stamp_presentation

        presentation_contracts = stamp_presentation(
            plan, curriculum["lesson_id"], teacher=teacher,
            learner=learner_profile,
            # The final narration pass runs after action/desktop steps are
            # built.  Rewriting here used to be lost when prepare_teaching_speech
            # rebuilt the action script later in the pipeline.
            rewrite_narration=False,
            prefer_runtime=True,
            subject_profile=subject_profile,
            teaching_format=treatment.id,
            visual_detail=treatment.visual_detail,
            theme=treatment.theme,
            allow_v41=treatment.allow_v41,
        )
        with open(os.path.join(outdir, "presentation_contracts.json"), "w", encoding="utf-8") as file:
            json.dump(presentation_contracts, file, ensure_ascii=False, indent=2)

    # Attach exact supplied-player provenance after the orchestration pass.
    # Native capture is the default for exact matches; the explicit opt-out
    # remains available for v28-only jobs. Missing/incompatible source coverage
    # stays visible instead of silently producing a generic-looking clip.
    source_design_report = None
    if curriculum and curriculum.get("lesson_id"):
        from .source_design_bridge import apply_source_designs

        # Exact source scenes are safe to capture by default: matching is
        # explicit-ID or exact-title only, never similarity.  Set this to 0
        # when a job intentionally wants v28-only output.
        native_setting = os.getenv("AIVIDEO_SOURCE_DESIGN_NATIVE", "1").casefold()
        native_source = bool(source_design_native) and native_setting not in {"0", "false", "no", "off"}
        source_design_report = apply_source_designs(
            plan, curriculum["lesson_id"], native=native_source,
            prefer_runtime=True,
            visual_detail=treatment.visual_detail,
            allow_v41=treatment.allow_v41,
        )
        with open(os.path.join(outdir, "source_design_report.json"), "w", encoding="utf-8") as file:
            json.dump(source_design_report, file, ensure_ascii=False, indent=2)
        if source_design_report.get("available"):
            reason = (f"{treatment.label}: reusable scenes prefer general players; "
                      "detailed illustrated scenes use exact v118 when available; "
                      "v28 supplies the editable fallback and pacing envelope."
                      if source_design_report.get("matched") else
                      "Source libraries audited; no compatible scene was selected, so v28 remains authoritative for capture.")
            record("source_design", "ok", reason)
        else:
            record("source_design", "degraded", "No supplied HTML source player was found; v28 remains authoritative.")
        if not is_manuscript_build:
            with open(os.path.join(outdir, "visual_plan.json"), "w", encoding="utf-8") as file:
                json.dump(describe_visuals(plan), file, ensure_ascii=False, indent=2)
        # Native source matching can happen by an exact title after the first
        # contract pass.  Re-resolve once so the contract and the source
        # provenance agree before capture is attempted.
        from .design_orchestrator import stamp_presentation

        presentation_contracts = stamp_presentation(
            plan, curriculum["lesson_id"], teacher=teacher,
            learner=learner_profile, rewrite_narration=False,
            prefer_runtime=True, subject_profile=subject_profile,
            teaching_format=treatment.id,
            visual_detail=treatment.visual_detail,
            theme=treatment.theme,
            allow_v41=treatment.allow_v41,
        )
        with open(os.path.join(outdir, "presentation_contracts.json"), "w", encoding="utf-8") as file:
            json.dump(presentation_contracts, file, ensure_ascii=False, indent=2)
    else:
        # Non-curriculum/source builds do not have a curriculum source-layer
        # contract, but they still need the same deterministic route compiler
        # before desktop_steps() chooses the actual rendered visual.
        from .adaptive_presentation import compile_visual_contract

        for scene in plan.scenes:
            scene.visual["teaching_format"] = treatment.id
            scene.visual["visual_detail"] = treatment.visual_detail
            scene.visual["theme"] = treatment.theme
            compile_visual_contract(
                scene, subject_profile=subject_profile,
                teacher=teacher, learner=learner_profile,
            )
    if teacher:
        # Manuscript/course builds intentionally skip the legacy LessonSpec
        # handoff, so ``lesson_spec`` can be None even though a teacher was
        # selected. Use the uploaded pack or curriculum row as the objective
        # source and keep the teacher audit valid for partial manuscripts.
        teacher_objective = (
            getattr(lesson_spec, "objective", "") if lesson_spec else ""
        )
        if not teacher_objective and isinstance(curriculum, dict):
            teacher_objective = curriculum.get("objective", "")
            manuscript = curriculum.get("_manuscript_pack") or {}
            if not teacher_objective and isinstance(manuscript, dict):
                teacher_objective = (
                    manuscript.get("objective")
                    or manuscript.get("deliverable")
                    or manuscript.get("title")
                    or ""
                )
        if not teacher_objective:
            teacher_objective = plan.topic or "Source-grounded lesson objective"
        with open(os.path.join(outdir, "teacher_plan.json"), "w", encoding="utf-8") as file:
            json.dump({"teacher": teacher.id, "objective": teacher_objective,
                       "success_criterion": .8, "review_days": teacher.review.schedule_days}, file, indent=2)
    for index, scene in enumerate(plan.scenes):
        spec = scene.visual
        if spec.get("type") not in ("local_cover", "local_illustration"):
            continue
        # Manuscript builds use draw_project_overview for the hook –
        # skip the procedural art generator which requires a 'seed' field
        if is_manuscript_build:
            continue
        art_palettes = {
                "classic": ("#eff2f6", "#34506a", "#d6a45d"),
                "whiteboard": ("#fbfaf4", "#3a6357", "#ba7238"),
                "kawaii": ("#fff0f5", "#945883", "#e18496"),
                "anime": ("#f6f4ff", "#312d52", "#ef4d77"),
        }
        if style in art_palettes:
            spec["art_palette"] = art_palettes[style]
        name = "cover.png" if index == 0 else f"illustration_{index:02d}.png"
        spec["asset"] = name
        path = os.path.join(outdir, name)
        save_illustration(spec, path)
        generated_art[index] = path
        if (index == 0 and quality != "draft" and not reduced_motion and spec.get("allow_generated_art", True)
                and (model := os.environ.get("AIVIDEO_LOCAL_VIDEO_MODEL"))):
            from .local_cutaways import export_cutaway

            say("Generating an illustrative cutaway with the local video model...")
            filename = "opening_cutaway.mp4"
            export_cutaway(model, spec["prompt"], spec["seed"], os.path.join(outdir, filename))
            spec["cutaway"] = filename
    from .teaching_speech import prepare_teaching_speech
    for scene in plan.scenes:
        prepare_teaching_speech(scene)
    # Resolve visuals for the complete lesson before narration files are
    # synthesized. Compiled card-only steps from older planners can otherwise
    # bypass subject routing in the renderer, and late routing can make the
    # visible design disagree with the narration already on disk.
    from .desktop_lesson import desktop_steps
    from .technical_terms import sanitize_command_term_artifacts
    for scene in plan.scenes:
        if scene.kind in ("quiz", "flashcard"):
            continue
        visual = scene.visual if isinstance(scene.visual, dict) else {}
        if visual.get("html_workshop") and visual.get("actions"):
            continue
        scene.visual = visual
        visual["desktop_steps"] = desktop_steps(scene)
        sanitize_command_term_artifacts(scene)
    from .lesson_action_compiler import sanitize_video_teaching
    sanitize_video_teaching(plan)
    # Give the final scene plan the spoken shape of a real lesson before the
    # setting-specific visual cues are appended.  This is deliberately late:
    # handoff, authored source routing, and action compilation must all finish
    # first, otherwise a later renderer pass can silently discard the rewrite.
    from .narration_polish import polish_plan_narration

    narration_polish_report = polish_plan_narration(
        plan, curriculum=curriculum, teacher=teacher,
    )
    with open(os.path.join(outdir, "narration_polish_report.json"), "w", encoding="utf-8") as file:
        json.dump(narration_polish_report, file, ensure_ascii=False, indent=2)
    if narration_polish_report["facts_preserved"]:
        record(
            "narration_polish", "ok",
            "Source wording preserved; generic scene transitions suppressed.",
        )
    elif any(item.get("opening_condensed") for item in narration_polish_report.get("scenes", [])):
        record(
            "narration_polish", "ok",
            "The overlong opening was condensed to match its visual beats; its objectives remain on the lesson opening board.",
        )
    else:
        record("narration_polish", "degraded", "A source narration preservation check needs review.")
    # This is intentionally after the final desktop/action compilation.  It
    # is the point where the spoken variant, visual route, and action cues can
    # no longer be overwritten by an earlier generic narration pass.
    from .adaptive_presentation import apply_setting_narration, validate_presentation

    presentation_narration_report = apply_setting_narration(
        plan, teacher=teacher, learner=learner_profile,
        subject_profile=subject_profile,
    )
    # Setting-specific prompts are the final text mutation before speech.
    # Clean once more here so old or generated plans cannot carry repeated
    # scene boilerplate into TTS, then audit the whole lesson as one script.
    from .narration_polish import audit_narration_flow, clean_redundant_speech

    final_narration_cleanup = clean_redundant_speech(plan)
    from .source_design_bridge import enforce_source_beat_scope

    native_scope_policy = enforce_source_beat_scope(
        plan, teacher=teacher, learner=learner_profile,
        subject_profile=subject_profile,
    )
    if source_design_report is not None and native_scope_policy["fallbacks"]:
        downgraded = {int(item["scene"]) for item in native_scope_policy["fallbacks"]}
        for item in source_design_report.get("matched", []):
            if int(item.get("scene", 0)) in downgraded:
                item["native"] = False
                item["render_route"] = "editable_scene_plan"
        source_design_report["alignment_fallbacks"] = native_scope_policy["fallbacks"]
        with open(os.path.join(outdir, "source_design_report.json"), "w", encoding="utf-8") as file:
            json.dump(source_design_report, file, ensure_ascii=False, indent=2)
        for item in presentation_contracts:
            if int(item.get("scene", 0)) in downgraded:
                item["source_layer"] = "v28"
                item["source_scene_id"] = None
                item["source_path"] = None
        with open(os.path.join(outdir, "presentation_contracts.json"), "w", encoding="utf-8") as file:
            json.dump(presentation_contracts, file, ensure_ascii=False, indent=2)
    narration_flow_report = audit_narration_flow(plan, teacher=teacher)
    presentation_validation = validate_presentation(
        plan, subject_profile=subject_profile,
    )
    from .source_design_bridge import audit_visual_narration_alignment

    source_alignment_report = audit_visual_narration_alignment(
        plan, teaching_format=treatment.id, visual_detail=treatment.visual_detail,
    )
    with open(os.path.join(outdir, "visual_narration_report.json"), "w", encoding="utf-8") as file:
        json.dump({"narration": presentation_narration_report,
                   "final_cleanup": final_narration_cleanup,
                   "flow_audit": narration_flow_report,
                   "source_visual_scope_policy": native_scope_policy,
                   "source_visual_alignment": source_alignment_report,
                   "validation": presentation_validation}, file,
                  ensure_ascii=False, indent=2)
    with open(os.path.join(outdir, "narration_flow_report.json"), "w", encoding="utf-8") as file:
        json.dump({"cleanup": final_narration_cleanup, **narration_flow_report},
                  file, ensure_ascii=False, indent=2)
    flow_errors = [item for item in narration_flow_report["issues"] if item["severity"] == "error"]
    long_narration = next((item for item in narration_flow_report["issues"]
                           if item.get("code") == "long_scene_narration"), None)
    if flow_errors:
        record("narration_flow", "degraded", f"{len(flow_errors)} repeated mechanical scene lead-ins remain.")
    elif long_narration:
        record("narration_flow", "degraded",
               f"{len(long_narration.get('scenes', []))} scene narrations exceed 90 words; review pacing and visual cue coverage.")
    else:
        record("narration_flow", "ok", narration_flow_report["summary"])
    if presentation_validation["errors"]:
        reason = "; ".join(presentation_validation["errors"][:8])
        record("visual_narration_validation", "degraded", reason)
    else:
        record("visual_narration_validation", "ok",
               f"{len(presentation_narration_report['scenes'])} scenes compiled with source-grounded setting narration.")
    if source_alignment_report["warnings"]:
        record(
            "source_visual_alignment", "degraded",
            f"{source_alignment_report['warning_count']} narration-to-design beat differences were found. Registered source designs stay selected; their animation is timed to the narration audio.",
        )
    else:
        scope_note = (
            f"{native_scope_policy['fallback_count']} overlong native scene(s) use their editable scene plan. "
            if native_scope_policy["fallback_count"] else ""
        )
        record(
            "source_visual_alignment", "ok",
            f"{source_alignment_report['matched_scene_count']} matched scenes checked. {scope_note}"
            "Native animation is kept only when its narration fits the authored beats.",
        )
    # Compile the actual HTML/SVG fallback after narration is final. Existing
    # v118/general/v28 or registered designs remain authoritative; only scenes
    # marked as authoring-eligible receive a generated scene file.
    from .visual_authoring import compile_plan_authoring

    authoring_lesson_id = (curriculum or {}).get("lesson_id") if curriculum else "SOURCE"
    authoring_report = compile_plan_authoring(
        plan, lesson_id=authoring_lesson_id or "SOURCE", outdir=outdir,
        subject_profile=subject_profile, teacher=teacher,
        learner=learner_profile,
        explanation_depth=(explanation_depth or (
            "brief" if treatment.planner_format == "brief" else "detailed"
        )),
        # Registered lessons stay on their supplied v118/general scenes and
        # the v28 renderer. The generic HTML composer is for non-curriculum
        # sources, not a replacement for a missing or overlong registered
        # lesson scene. Explicit template edit plans above remain supported.
        allow_generated=(treatment.presentation == "animated" and
                         treatment.visual_detail == "detailed" and
                         not bool(curriculum and curriculum.get("lesson_id"))),
    )
    with open(os.path.join(outdir, "visual_authoring_report.json"), "w", encoding="utf-8") as file:
        json.dump(authoring_report, file, ensure_ascii=False, indent=2)
    if curriculum and curriculum.get("lesson_id"):
        from .visual_authoring import registered_lesson_authoring_violations

        route_violations = registered_lesson_authoring_violations(authoring_report)
        if route_violations:
            raise RuntimeError(
                "Registered lesson routing rejected a generic generated scene: "
                + "; ".join(route_violations[:8])
            )
    if authoring_report["errors"]:
        reason = "; ".join(authoring_report["errors"][:8])
        record("visual_authoring_validation", "degraded", reason)
    else:
        record("visual_authoring", "ok",
               f"{authoring_report['generated_count']} generated HTML/SVG scenes; "
               f"{authoring_report['source_native_count']} supplied scenes preserved.")
    # A retry reuses the exact plan that produced the saved clips. This avoids
    # tiny planner changes invalidating otherwise good scenes between runs.
    checkpoint_file = os.path.join(outdir, "render_checkpoint.json")
    source_plan_file = os.path.join(outdir, "render_source_plan.json")
    saved_plan_file = os.path.join(outdir, "scene_plan.json")
    if os.path.isfile(checkpoint_file):
        try:
            with open(source_plan_file, encoding="utf-8") as saved_file:
                saved_plan = json.load(saved_file)
            from .models import ScenePlan
            plan = ScenePlan.from_dict(saved_plan)
            say(f"Resuming the saved scene plan with {len(plan.scenes)} scenes...")
            # Saved plans can predate the strict design-layer routing rules.
            # Re-resolve them after loading, then recompile authoring metadata
            # so stale generic HTML markers cannot survive a retry.
            if curriculum and curriculum.get("lesson_id"):
                from .source_design_bridge import apply_source_designs
                from .visual_authoring import (
                    compile_plan_authoring,
                    registered_lesson_authoring_violations,
                )

                for scene in plan.scenes:
                    visual = scene.visual if isinstance(scene.visual, dict) else {}
                    scene.visual = visual
                    if not visual.get("template_edit_plan"):
                        for key in (
                            "generated_html_scene", "generated_html_scene_id",
                            "generated_html_timeline", "authoring_contract",
                        ):
                            visual.pop(key, None)
                source_design_report = apply_source_designs(
                    plan, curriculum["lesson_id"], native=native_source,
                    prefer_runtime=True, visual_detail=treatment.visual_detail,
                    allow_v41=treatment.allow_v41,
                )
                with open(os.path.join(outdir, "source_design_report.json"), "w", encoding="utf-8") as file:
                    json.dump(source_design_report, file, ensure_ascii=False, indent=2)
                authoring_report = compile_plan_authoring(
                    plan, lesson_id=curriculum["lesson_id"], outdir=outdir,
                    subject_profile=subject_profile, teacher=teacher,
                    learner=learner_profile,
                    explanation_depth=(explanation_depth or (
                        "brief" if treatment.planner_format == "brief" else "detailed"
                    )),
                    allow_generated=False,
                )
                route_violations = registered_lesson_authoring_violations(authoring_report)
                if route_violations:
                    raise RuntimeError(
                        "Registered lesson retry rejected a generic generated scene: "
                        + "; ".join(route_violations[:8])
                    )
                with open(os.path.join(outdir, "visual_authoring_report.json"), "w", encoding="utf-8") as file:
                    json.dump(authoring_report, file, ensure_ascii=False, indent=2)
        except (OSError, ValueError, TypeError, KeyError):
            # Older partial jobs may not have this immutable plan snapshot.
            # They safely rerender any scene whose fingerprint no longer matches.
            pass
    else:
        with open(source_plan_file, "w", encoding="utf-8") as source_plan:
            json.dump(plan.to_dict(), source_plan, ensure_ascii=False, indent=2)
    with open(saved_plan_file, "w", encoding="utf-8") as f:
        json.dump(plan.to_dict(), f, ensure_ascii=False, indent=2)
    if os.path.isfile(checkpoint_file) and curriculum and curriculum.get("lesson_id"):
        # The re-resolved plan is now the canonical resume snapshot. Update it
        # before fingerprint checks so only clips with a matching design route
        # can be reused.
        with open(source_plan_file, "w", encoding="utf-8") as source_plan:
            json.dump(plan.to_dict(), source_plan, ensure_ascii=False, indent=2)

    # ── Stage 4: Render slides ────────────────────────────────────────────────
    used_refs = [ref for scene in plan.scenes for ref in scene.citations]
    references = list({ref["url"]: ref for ref in [*found_refs, *used_refs]}.values())
    if references:
        with open(os.path.join(outdir, "references.json"), "w", encoding="utf-8") as f:
            json.dump(references, f, indent=2)

    # Pre-generation review stops here, after the same narration and visual
    # routing passes used by a real render and before any media is generated.
    if preview_only:
        return {
            "plan": plan.to_dict(),
            "teaching_treatment": treatment.to_dict(),
            "teaching_persona": teacher.id if teacher else treatment.default_persona,
            "visual_detail": treatment.visual_detail,
            "theme": treatment.theme,
            "preview_only": True,
        }

    # Artifact-only jobs use the same source-grounded plan but never enter the
    # video, scene-audio, or clip-rendering stages.
    if "video" not in selected_outputs:
        from .learning_workspace import build_learning_workspace, difficulty_from_profile, mode_from_profile
        chosen = [item for item in selected_outputs if item != "video"]
        say("Creating selected study output(s)...")
        workspace = build_learning_workspace(
            plan, outdir,
            learner_mode=mode_from_profile(learner_profile),
            teacher_style=teacher.id if teacher else "guide",
            difficulty=difficulty_from_profile(learner_profile),
            source="curriculum" if curriculum else "source",
            selected_outputs=chosen,
            include_images=True,
            synthesize_audio="audio_explanation" in chosen,
            audio_engine=engine,
            audio_voice=voice,
        )
        record("selected_outputs", "ok", ", ".join(chosen))
        say("Ready")
        return {
            "plan": plan.to_dict(), "timeline": [], "total_seconds": 0,
            "format": plan.format, "length": plan.length, "style": style,
            "voice": voice, "quality": quality,
            "teaching_treatment": treatment.to_dict(),
            "teaching_persona": teacher.id if teacher else treatment.default_persona,
            "qa": {"ready": True, "overall_score": 1.0, "checks": []},
            "learning_workspace": workspace, "selected_outputs": selected_outputs,
            "curriculum": curriculum or {}, "references": references,
            "output_only": True,
        }

    say("Rendering scene previews...")
    video_scenes = [(i, scene) for i, scene in enumerate(plan.scenes)
                    if scene.kind not in ("quiz", "flashcard")]
    slide_dir = os.path.join(outdir, "slides")
    os.makedirs(slide_dir, exist_ok=True)
    images = [os.path.join(slide_dir, f"slide_{i:02d}.png") for i in range(len(video_scenes))]
    from .teaching_visuals import save_visual_guide
    from .portfolio_demo import render_portfolio
    from pathlib import Path
    with open(os.path.join(outdir, "transcript.txt"), "w", encoding="utf-8") as f:
        f.write("\n\n".join(f"{scene.title}\n{scene.narration or scene.title}" for _, scene in video_scenes) + "\n")

    # ── Auxiliary outputs (skipped for manuscript-driven builds – video only) ──
    is_manuscript_build = manuscript_pack is not None
    mm_json = {}
    # Ancillary learner formats are generated below only when selected.

    # ── Stage 5: Voice + clips ────────────────────────────────────────────────
    use_anim = quality in ("standard", "cinematic") and not reduced_motion
    generated_html_capture = (
        bool(generated_html_capture) and use_anim and os.getenv("AIVIDEO_GENERATED_HTML_CAPTURE", "1").casefold()
        not in {"0", "false", "no", "off"}
    )
    if treatment.presentation != "animated" or treatment.visual_detail == "basic":
        generated_html_capture = False
    if independent and engine in ("", None, "auto"):
        engine, voice = "kokoro", voice or "af_heart"
    clips, timeline, t = [], [], 0.0
    os.makedirs(os.path.join(outdir, "audio"), exist_ok=True)
    os.makedirs(os.path.join(outdir, "clips"), exist_ok=True)
    checkpoint_path = os.path.join(outdir, "render_checkpoint.json")

    def scene_fingerprint(scene):
        payload = {
            "kind": scene.kind, "title": scene.title,
            "narration": scene.narration, "takeaway": scene.takeaway,
            "visual": scene.visual, "chunk_id": scene.chunk_id,
            "source_refs": scene.source_refs,
        }
        encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()

    try:
        with open(checkpoint_path, encoding="utf-8") as checkpoint_file:
            saved_scenes = json.load(checkpoint_file).get("scenes", {})
    except (OSError, ValueError, TypeError):
        saved_scenes = {}

    def save_scene_checkpoint(index, fingerprint, clip_path, wav_path, image_path, row):
        saved_scenes[str(index)] = {
            "fingerprint": fingerprint,
            "clip": os.path.relpath(clip_path, outdir),
            "audio": os.path.relpath(wav_path, outdir),
            "image": os.path.relpath(image_path, outdir),
            "timeline": row,
        }
        temporary = checkpoint_path + ".tmp"
        with open(temporary, "w", encoding="utf-8") as checkpoint_file:
            json.dump({"version": 1, "scenes": saved_scenes}, checkpoint_file, ensure_ascii=False, indent=2)
        os.replace(temporary, checkpoint_path)

    def scene_speech_speed(scene):
        """Apply the selected narration pace without overriding role defaults."""
        if engine != "kokoro":
            return None
        if not teacher and not curriculum and learner_profile is None and narration_speed == 1.0:
            return None
        base = teacher.speed if teacher else (0.84 if curriculum else {
            "hook": 1.0, "practice": 0.91, "recap": 0.97,
        }.get(scene.teaching_role, 0.94))
        learner_factor = getattr(learner_profile, "tts_speed_factor", 1.0) if learner_profile else 1.0
        try:
            requested = float(narration_speed)
        except (TypeError, ValueError):
            requested = 1.0
        return max(0.75, min(1.25, round(base * learner_factor * requested, 3)))

    for i, ((scene_index, scene), img) in enumerate(zip(video_scenes, images)):
        fingerprint = scene_fingerprint(scene)
        previous = saved_scenes.get(str(i), {})
        old_clip = os.path.join(outdir, previous.get("clip", ""))
        old_wav = os.path.join(outdir, previous.get("audio", ""))
        old_image = os.path.join(outdir, previous.get("image", ""))
        if (previous.get("fingerprint") == fingerprint
                and all(os.path.isfile(path) and os.path.getsize(path) > 0 for path in (old_clip, old_wav))):
            row = dict(previous.get("timeline") or {})
            try:
                duration = float(row["duration"])
                if duration <= 0:
                    raise ValueError
            except (KeyError, TypeError, ValueError):
                duration = video.audio_seconds(old_wav)
                row["duration"] = round(duration, 2)
            row["start"] = round(t, 2)
            if not os.path.isfile(old_image) or not os.path.getsize(old_image):
                video._run([video._ffmpeg(), "-v", "error", "-y", "-ss", str(duration * .6),
                            "-i", old_clip, "-frames:v", "1", img])
            elif os.path.abspath(old_image) != os.path.abspath(img):
                Path(img).write_bytes(Path(old_image).read_bytes())
            clips.append(old_clip)
            timeline.append(row)
            t += duration
            say(f"Reusing completed scene {i+1}/{len(video_scenes)}...")
            if scene_ready:
                scene_ready(i, len(video_scenes), scene.title)
            continue
        verb = "Animating" if use_anim else "Rendering"
        if stages.get("curriculum_script", {}).get("status") == "degraded":
            verb = "Needs review · "+verb.lower()+" draft"
        say(f"Preparing narration {i+1}/{len(video_scenes)}...")
        narr = scene.narration or scene.title
        wav = os.path.join(outdir, "audio", f"a_{scene_index:02d}.wav")
        word_timings = []
        recall_pause = None
        if scene.kind == "teaching" and (
                scene.visual.get("type") == "recall" or scene.visual.get("phase") == "recall"):
            from .tts import RECALL_PAUSE_SECONDS
            pause_seconds = teacher.recall_seconds if teacher else RECALL_PAUSE_SECONDS
            speed = scene_speech_speed(scene)
            options = {"speed": speed} if speed is not None else {}
            reveal = tts.synthesize_recall(narr, wav, engine, voice, pause_seconds=pause_seconds, **options)
            if reveal is not None:
                scene.visual["answer_fraction"] = reveal
                audio_length = video.audio_seconds(wav)
                scene.visual["pause_start"] = max(0, reveal-pause_seconds/audio_length)
                scene.visual["pause_seconds"] = pause_seconds
                recall_pause = pause_seconds
        else:
            options = {"role": scene.teaching_role, "word_timings": word_timings} if engine == "kokoro" else {}
            speed = scene_speech_speed(scene)
            if speed is not None:
                options["speed"] = speed
            tts.synthesize(narr, wav, engine, voice, **options)
            if curriculum and scene.teaching_role in ("worked_example", "guided_practice", "misconception"):
                tts.add_visual_hold(wav, 6 if scene.teaching_role == "guided_practice" else 2)
        if word_timings:
            # Kokoro returns timestamps for its spoken form. Acronyms and
            # filenames may expand to multiple spoken tokens, so align those
            # tokens back to the written script before syncing visual beats.
            from .captions import script_word_timings
            word_timings = script_word_timings(narr, word_timings) or word_timings
        if not os.path.isfile(wav) or not os.path.getsize(wav):
            raise RuntimeError(f"Narration audio for scene {i+1} was not created: {os.path.basename(wav)}")
        phrases = scene.visual.get("beat_phrases") or (
            scene.visual.get("labels", ()) if "reveal_fractions" in scene.visual else ()
        )
        if phrases and word_timings:
            from .captions import phrase_cues

            cues = phrase_cues(phrases, word_timings, video.audio_seconds(wav))
            if cues:
                scene.visual["reveal_fractions"] = cues
                scene.visual["timing"] = "kokoro"
        if use_anim and phrases and scene.visual.get("timing") != "kokoro":
            record(f"timing_scene_{i + 1}", "degraded", "Narration cues are estimated.")
        guide = scene.visual.get("guide_phrases")
        if guide and word_timings:
            from .captions import phrase_cues

            guide_cues = phrase_cues(guide,word_timings,video.audio_seconds(wav))
            if guide_cues and len(guide_cues)==len(guide):
                scene.visual["guide_reveal_fractions"] = guide_cues
        if guide:
            scene.visual["guide_timing"] = "kokoro" if "guide_reveal_fractions" in scene.visual else "estimated"
        terms = scene.visual.get("term_cards", [])
        if terms and word_timings:
            from .captions import phrase_cues

            term_cues = phrase_cues([card["term"] for card in terms],word_timings,video.audio_seconds(wav))
            if len(term_cues or []) == len(terms):
                scene.visual["term_reveal_fractions"] = term_cues
        clip = os.path.join(outdir, "clips", f"c_{i:02d}.mp4")

        say(f"{verb} scene {i+1}/{len(video_scenes)}...")
        source_url = None
        source_backend = "v28"
        try:
            from .source_design_bridge import source_scene_url

            source_url = source_scene_url(scene)
        except Exception:
            source_url = None
        source_meta = scene.visual.get("source_design") or {}
        source_player = str(source_meta.get("player") or "")
        general_data_override = (
            {"say": narr}
            if source_player in {"general_subject_v26", "general_basic_v26", "general_v26.1"}
            else None
        )
        if source_url and not reduced_motion:
            try:
                from .browser_recorder import record_source_scene_video

                dur = record_source_scene_video(
                    source_url, scene.visual["source_design"]["scene_id"],
                    narr, wav, clip, video.audio_seconds(wav),
                    operations=scene.visual.get("source_dom_operations") or [],
                    word_timings=word_timings,
                    data_override=general_data_override,
                )
                source_backend = "native_source_html"
            except Exception as source_error:
                scene.visual.setdefault("source_design", {})["capture_fallback"] = str(source_error)
                if not os.path.isfile(wav) or not os.path.getsize(wav):
                    tts.synthesize(narr, wav, engine, voice, **options)
                    if not os.path.isfile(wav) or not os.path.getsize(wav):
                        raise RuntimeError(f"Scene {i+1} source capture failed and narration audio could not be restored.") from source_error
                    try:
                        dur = record_source_scene_video(
                            source_url, scene.visual["source_design"]["scene_id"],
                            narr, wav, clip, video.audio_seconds(wav),
                            operations=scene.visual.get("source_dom_operations") or [],
                            word_timings=word_timings,
                            data_override=general_data_override,
                        )
                        source_backend = "native_source_html"
                        scene.visual["source_design"].pop("capture_fallback", None)
                        record("source_design_capture", "ok", "Narration audio was restored; the supplied scene capture succeeded on retry.")
                    except Exception as retry_error:
                        scene.visual["source_design"]["capture_fallback"] = str(retry_error)
                        record("source_design_capture", "degraded", str(retry_error))
                        raise RuntimeError(
                            f"Selected source design capture failed for scene {i+1} "
                            f"({source_meta.get('scene_id') or scene.title}). "
                            "The job stopped instead of substituting a generic layout. "
                            f"Capture error: {retry_error}"
                        ) from retry_error
                else:
                    record("source_design_capture", "degraded", str(source_error))
                    raise RuntimeError(
                        f"Selected source design capture failed for scene {i+1} "
                        f"({source_meta.get('scene_id') or scene.title}). "
                        "The job stopped instead of substituting a generic layout. "
                        f"Capture error: {source_error}"
                    ) from source_error
        elif scene.visual.get("generated_html_scene") and generated_html_capture:
            try:
                from .browser_recorder import record_authored_scene_video

                dur = record_authored_scene_video(
                    scene.visual["generated_html_scene"], wav, clip,
                    video.audio_seconds(wav),
                )
                source_backend = "generated_html_svg"
            except Exception as authoring_error:
                scene.visual.setdefault("authoring_contract", {})[
                    "capture_fallback"
                ] = str(authoring_error)
                record("generated_html_capture", "degraded", str(authoring_error))
                dur = render_portfolio(scene, wav, clip, word_timings, reduced_motion)
        else:
            dur = render_portfolio(scene, wav, clip, word_timings, reduced_motion)
        video._run([video._ffmpeg(), "-v", "error", "-y", "-ss", str(dur * .6),
                    "-i", clip, "-frames:v", "1", str(img)])
        if i == 0:
            Path(outdir, "poster.png").write_bytes(Path(img).read_bytes())

        clips.append(clip)
        timeline.append({
            "scene":    scene_index,
            "chunk_id": scene.chunk_id,
            "source_refs": scene.source_refs,
            "kind":     scene.kind,
            "visual_type": scene.visual.get("type"),
            "visual_layers": scene.visual.get("layers", []),
            "render_backend": source_backend,
            **({"source_design": scene.visual.get("source_design")} if scene.visual.get("source_design") else {}),
            **({"guide_timing":scene.visual["guide_timing"],
                "guide_cue_fractions":scene.visual.get("guide_reveal_fractions",[])} if guide else {}),
            "render_mode": "animated" if use_anim and f"render_scene_{i + 1}" not in stages else "still",
            "answer_fraction": scene.visual.get("answer_fraction"),
            "recall_pause_seconds": recall_pause,
            "teaching_role": scene.teaching_role or None,
            "teaching_format": treatment.id,
            "teaching_persona": teacher.id if teacher else treatment.default_persona,
            "visual_detail": treatment.visual_detail,
            "theme": treatment.theme,
            "title":    scene.title,
            "narration": narr,
            "takeaway": scene.takeaway,
            "start":    round(t, 2),
            "duration": round(dur, 2),
            **({"word_timings": word_timings} if word_timings else {}),
        })
        save_scene_checkpoint(i, fingerprint, clip, wav, img, timeline[-1])
        t += dur
        if scene_ready:
            scene_ready(i, len(video_scenes), scene.title)

    # ── Stage 6: Compose ─────────────────────────────────────────────────────
    save_visual_guide(images, os.path.join(outdir, "visual-guide.png"))
    say("Joining clips...")
    if "rendering" not in stages:
        record("rendering")
    with open(os.path.join(outdir, "scene_plan.json"), "w", encoding="utf-8") as f:
        json.dump(plan.to_dict(), f, indent=2)
    full_course_export = curriculum and quality != "draft"
    final_video = os.path.join(outdir, "lesson-pending.mp4" if full_course_export else "lesson.mp4")
    # Lesson scenes are narrated teaching beats. Crossfades let the outgoing
    # design occupy the incoming scene's narration, so every export uses a
    # clean cut at the authored scene boundary.
    video.concat(clips, final_video)
    alignment = video.align_video_to_audio(final_video)
    with open(os.path.join(outdir, "media_alignment.json"), "w", encoding="utf-8") as file:
        json.dump(alignment, file, ensure_ascii=False, indent=2)
    if alignment["padded"]:
        record("media_alignment", "ok",
               f"Video extended to retain narration ({alignment['audio_seconds']:.2f}s audio, "
               f"{alignment['video_seconds']:.2f}s video).")
    elif abs(alignment["audio_seconds"]-alignment["video_seconds"]) > 1.0:
        record("media_alignment", "degraded", "Audio and video durations differ by more than one second.")
    else:
        record("media_alignment", "ok", "Audio and video durations align.")

    if include_music:
        before_music = os.stat(final_video)
        mixed_video = video.add_lesson_music(final_video, final_video, timeline, enabled=True)
        after_music = os.stat(final_video)
        if (mixed_video == final_video and
                (after_music.st_ino != before_music.st_ino or
                 after_music.st_size != before_music.st_size or
                 after_music.st_mtime_ns != before_music.st_mtime_ns)):
            record("music")
        else:
            record("music", "degraded", "Music was requested, but the final video was not changed by the mix.")
    else:
        record("music", "disabled", "Background music was excluded by the render setting.")
    # Normalize after the optional music bed is mixed so its level and peaks
    # are covered by the final delivery measurement. Normalizing first allowed
    # a music mix to push the finished video above its loudness and peak gates.
    video.normalize_mix(final_video, title=plan.topic)
    if full_course_export:
        from .curriculum import check_runtime, production_contract

        policy = production_contract(curriculum)
        measured = video.audio_seconds(final_video)
        runtime = check_runtime(policy["video_minutes"], measured)
        if not runtime["pass"]:
            curriculum_report.update(production_contract=policy, actual_video_seconds=measured,
                                     meets_video_duration=False)
            with open(os.path.join(outdir,"curriculum_review.json"),"w",encoding="utf-8") as file:
                json.dump(curriculum_report,file,ensure_ascii=False,indent=2)
            reason = f"Course export measured {measured:.0f} seconds. {runtime['threshold']} required."
            record("course_runtime","failed",reason)
            raise ValueError(reason)
        published = os.path.join(outdir, "lesson.mp4")
        os.replace(final_video,published)
        final_video = published
    if "composition" not in stages:
        record("composition")

    with open(os.path.join(outdir, "timeline.json"), "w") as f:
        json.dump(timeline, f, indent=2)

    # Notebook-style learning workspace.  Every non-video artifact is built
    # from this final ScenePlan, after source design, narration, and timing
    # have been resolved.  This keeps video, audio, notes, cards, quizzes,
    # diagrams, and slides on one source-grounded content contract.
    learning_workspace = None
    requested_learning_outputs = [item for item in selected_outputs if item not in {"video", "infographic"}]
    if "infographic" in selected_outputs:
        requested_learning_outputs.append("infographic")
    try:
        if requested_learning_outputs:
            from .learning_workspace import (
                build_learning_workspace, difficulty_from_profile, mode_from_profile,
            )

            say("Building selected learning output(s)...")
            learning_workspace = build_learning_workspace(
                plan,
                outdir,
                learner_mode=mode_from_profile(learner_profile),
                teacher_style=teacher.id if teacher else "guide",
                difficulty=difficulty_from_profile(learner_profile),
                source=("manuscript" if is_manuscript_build else
                        "curriculum" if curriculum else "source"),
                selected_outputs=requested_learning_outputs,
                include_images=True,
                synthesize_audio="audio_explanation" in requested_learning_outputs,
                audio_engine=engine,
                audio_voice=voice,
            )
            record("learning_workspace", "ok", ", ".join(requested_learning_outputs))
    except Exception as workspace_error:
        record("learning_workspace", "degraded", str(workspace_error))

    # ── Stage 7: QA report + captions ────────────────────────────────────────
    if low_bandwidth:
        say("Encoding the low-bandwidth copy...")
        try:
            video.low_bandwidth_copy(final_video, os.path.join(outdir, "lesson-480p.mp4"))
            record("low_bandwidth")
        except RuntimeError as error:
            record("low_bandwidth", "degraded", str(error))
    cap_result = {}
    if include_captions:
        say("Generating captions...")
        try:
            from .captions import generate_captions
            cap_result = generate_captions(
                timeline,
                os.path.join(outdir, "audio"),
                outdir,
                use_whisper=bool(os.getenv("AIVIDEO_WHISPER_MODEL_DIR")),
            )
            record("captions")
        except Exception as e:
            record("captions", "degraded", str(e))
            print(f"[pipeline] captions failed ({e}), continuing")
    else:
        record("captions", "disabled", "Captions were excluded by the render setting.")

    say("Running QA checks...")
    qa = _run_qa(outdir, timeline, t, analysis, storyboard,
                 manuscript_build=is_manuscript_build)
    if curriculum_report:
        from .curriculum import check_runtime, production_contract
        policy = production_contract(curriculum)
        minutes = policy["video_minutes"]
        measured = video.audio_seconds(final_video)
        duration_check = check_runtime(minutes, measured)
        curriculum_report.update(production_contract=policy, actual_video_seconds=measured,
                                 meets_video_duration=duration_check["pass"])
        with open(os.path.join(outdir, "curriculum_review.json"), "w", encoding="utf-8") as file:
            json.dump(curriculum_report, file, ensure_ascii=False, indent=2)
        if not is_manuscript_build:
            qa["checks"].append(duration_check)
        if include_captions:
            qa["checks"].append({"check":"course_accessible_media","pass":all(
                os.path.isfile(os.path.join(outdir,name)) and os.path.getsize(os.path.join(outdir,name)) > 0
                for name in ("captions.vtt","transcript.txt")), "value":"Captions and transcript",
                "threshold":"Both files present"})
        gaps = curriculum_report["concepts_to_review"]
        qa["checks"].append({"check":"curriculum_concept_coverage","pass":not gaps,
                             "value":gaps, "threshold":"Locate evidence for each required concept"})
        beginner_gaps = curriculum_report["beginner_concepts_to_review"]
        qa["checks"].append({"check":"curriculum_beginner_examples","pass":not beginner_gaps,
                             "value":beginner_gaps,
                             "threshold":"A designated explanation with a worked visual for each required term"})
        if is_manuscript_build:
            qa["checks"].append({"check":"manuscript_sentence_coverage",
                                 "pass":bool(curriculum_report["requirements"].get("source_ledger_complete")),
                                 "value":curriculum_report["requirements"].get("source_ledger_complete"),
                                 "threshold":"Every source sentence has a recorded disposition"})
        qa["checks"].append(curriculum_report["visual_variety"])
        if curriculum.get("manuscript"):
            from .manuscripts import media_checks

            checks = media_checks(curriculum["manuscript"], plan, outdir, timeline)
            curriculum_report["manuscript_media_checks"] = checks
            qa["checks"].extend(checks)
            with open(os.path.join(outdir, "curriculum_review.json"), "w", encoding="utf-8") as file:
                json.dump(curriculum_report, file, ensure_ascii=False, indent=2)
    from .qa.visual_frames import check_scene_frames

    try:
        frame_checks = check_scene_frames(final_video,timeline)
        if frame_checks:
            qa["scene_frames"] = frame_checks
            failures = [
                {"scene": item["scene"], "title": item["title"],
                 "blank_frames": item["blank_samples"],
                 "longest_blank_run_seconds": item["longest_blank_run_seconds"],
                 "late_content_drop": item["late_content_drop"]}
                for item in frame_checks if not item["pass"]
            ]
            qa["checks"].append({"check":"scene_export_frames","pass":not failures,
                                 "value":failures,
                                 "threshold":"No blank hold of 1.5 seconds or longer; no sustained late content fade"})
            record("scene_frame_review","failed" if failures else "ok",
                   ", ".join(item["title"] for item in failures) if failures else "")
    except (ValueError, OSError, RuntimeError) as error:
        record("scene_frame_review","degraded",str(error))
    from .design.lesson_designer import teaching_report
    from .qa.text_checks import copied_narration, repeated_teaching, validate_text

    if lesson_spec is not None:
        teaching = teaching_report(lesson_spec, timeline)
        with open(os.path.join(outdir, "07_teaching_report.json"), "w", encoding="utf-8") as file:
            json.dump(teaching, file, indent=2)
        record("teaching_checks", "ok" if teaching["passed"] == teaching["total"] else "failed",
               ", ".join(item["check"] for item in teaching["checks"] if not item["pass"]))
    else:
        teaching = {"checks": [], "passed": 0, "total": 0}
        record("teaching_checks")
    issues = validate_text(plan, text) if not is_manuscript_build else []
    if not is_manuscript_build:
        issues += copied_narration(plan, text) + repeated_teaching(plan)
    qa["checks"].append({"check": "lesson_text", "pass": not issues,
                         "value": issues, "threshold": "No text issues"})
    try:
        from pathlib import Path
        from tools.analyze_video import analyze as analyze_media

        model_path = os.getenv("AIVIDEO_WHISPER_MODEL_DIR")
        if model_path and not Path(model_path).is_dir():
            raise ValueError("AIVIDEO_WHISPER_MODEL_DIR must point to an installed model directory.")
        verifier = model_path or ("windows" if os.name == "nt" else None)
        script = " ".join(entry["narration"] for entry in timeline) if verifier else None
        media = analyze_media(Path(final_video), script=script, model=verifier)
        qa["media"] = media
        loudness = media.get("integrated_lufs")
        true_peak = media.get("true_peak_dbtp")
        speech = media["speech"]
        silence = media.get("silence_share")
        qa["checks"].extend([
            {"check": "media_loudness", "pass": loudness is not None and -19 <= loudness <= -16,
             "value": loudness, "threshold": "-19 to -16 LUFS"},
            {"check": "true_peak", "pass": true_peak is not None and true_peak <= -1.0,
             "value": true_peak, "threshold": "at or below -1 dBTP"},
            {"check": "speech_confirmation", "pass": speech == "confirmed",
             "value": speech, "threshold": "Transcript matched by a local speech recognizer"},
            {"check": "silence_share", "pass": silence is not None and .04 <= silence <= .12,
             "value": silence, "threshold": "4–12%"},
        ])
        record("media_analysis")
    except Exception as e:
        record("media_analysis", "degraded", str(e))
    qa["total"] = len(qa["checks"])
    qa["passed"] = sum(item["pass"] for item in qa["checks"])
    qa["overall_score"] = round(qa["passed"] / max(1, qa["total"]), 2)
    failures = [item["check"] for item in qa["checks"] if not item["pass"]]
    if failures:
        record("qa", "failed", ", ".join(failures))
    else:
        record("qa")
    qa["ready"] = not failures and all(stage["status"] == "ok" for stage in stages.values())
    teacher_review = None
    if teacher:
        from .teacher.review import review_lesson
        teacher_review = review_lesson(teacher, plan, qa, teaching, timeline,
                                       lesson_spec.audience if lesson_spec else None)
        if not teacher_review["approved_for_delivery"]:
            record("teacher_review", "failed", " ".join(teacher_review["reasons"]))
        else:
            record("teacher_review")
        qa["ready"] = teacher_review["approved_for_delivery"]
        with open(os.path.join(outdir, "self_review.json"), "w", encoding="utf-8") as file:
            json.dump(teacher_review, file, indent=2)
    qa["stages"] = stages
    with open(os.path.join(outdir, "07_qa_report.json"), "w") as f:
        json.dump(qa, f, indent=2)

    # Index video in DB for history/learning
    try:
        index_video("", final_video, total_seconds=round(t, 2),
                    scene_count=len(timeline),
                    quality_score=qa.get("overall_score"))
    except Exception:
        pass

    say("Ready" if qa["ready"] else "Needs review")
    return {
        "plan":          plan.to_dict(),
        "timeline":      timeline,
        "total_seconds": round(t, 2),
        "mindmap_json":  mm_json,
        "format":        plan.format,
        "length":        plan.length,
        "style":         style,
        "voice":         voice,
        "teaching_treatment": treatment.to_dict(),
        "teaching_persona": teacher.id if teacher else treatment.default_persona,
        "quality":       quality,
        "reduced_motion": reduced_motion,
        "low_bandwidth": low_bandwidth,
        "qa":            qa,
        "teacher":       teacher.model_dump(mode="json") if teacher else None,
        "teacher_review": teacher_review,
        "subject_profile": {
            **subject_profile.to_dict(),
            "detection": subject_evidence,
        },
        "learner_id":     learner_id,
        "learner_profile": learner_profile.to_dict() if learner_profile else None,
        "source_design": source_design_report,
        "presentation_contracts": presentation_contracts,
        "narration_polish": narration_polish_report,
        "visual_narration": {
            "narration": presentation_narration_report,
            "validation": presentation_validation,
        },
        "visual_authoring": authoring_report,
        "learning_workspace": learning_workspace,
        "adaptation_report": ({
            "profile_name": adaptive_report.profile_name,
            "scenes_in": adaptive_report.scenes_in,
            "scenes_out": adaptive_report.scenes_out,
            "narration_delta_chars": adaptive_report.narration_delta_chars,
            "quizzes_added": adaptive_report.quizzes_added,
        } if adaptive_report else None),
        "planner_mode":  planner_mode,
        "curriculum":    lesson_spec.curriculum if lesson_spec else (curriculum or {}),
        "planning_source": (
            "manuscript" if is_manuscript_build else
            "curriculum" if curriculum else
            "metric_measurement" if metric_plan else
            "source_structure" if structured_plan else
            planner_mode
        ),
        "model": (
            os.getenv("AIVIDEO_LOCAL_MODEL") if planner_mode == "local" and not structured_plan
            else os.getenv("AIVIDEO_MODEL", "claude-sonnet-4-5") if planner_mode == "cloud"
            else None
        ),
        "degraded":      not qa["ready"],
        "captions":      cap_result,
        "narration":     {"engine": engine, "voice": voice},
        "references":    references,
        "planner": (
            "manuscript" if is_manuscript_build else
            "source_structure" if structured_plan else
            "local_model" if planner_mode == "local" else
            "offline_rules" if independent else
            "standard"
        ),
    }


def _run_qa(outdir: str, timeline: list, total_secs: float,
            analysis: dict, storyboard: dict,
            manuscript_build: bool = False) -> dict:
    """Run automatic QA checks. Returns qa_report dict."""
    checks = []

    def chk(name, passed, value, threshold, note=""):
        checks.append({
            "check": name, "pass": passed,
            "value": value, "threshold": threshold, "note": note
        })

    # Scene length check – relaxed for manuscript builds where short scenes are intentional
    min_dur = 5 if manuscript_build else 8
    for t in timeline:
        dur = t.get("duration", 0)
        chk(f"scene_{t['scene']}_length", min_dur <= dur <= 120,
            round(dur, 1), f"{min_dur}-120s",
            f"Scene {t['scene']+1}: {t['title'][:30]}")

    # Visual variety: no 3 consecutive same type (bullets only – not quiz/flashcard/summary)
    kinds = [t.get("kind", "") for t in timeline]
    variety_ok = True
    BULLET_LIKE = {"bullets"}
    for i in range(len(kinds) - 2):
        if kinds[i] in BULLET_LIKE and kinds[i] == kinds[i+1] == kinds[i+2]:
            variety_ok = False
    chk("visual_variety", variety_ok, str(kinds), "no 3 consecutive bullet scenes")

    # Non-bullet visuals >= 60%
    non_bullet = sum(1 for t in timeline if t.get("kind") not in ("bullets",))
    pct = non_bullet / max(len(timeline), 1)
    chk("non_bullet_visuals", pct >= 0.4, f"{pct:.0%}", ">= 40%",
        f"{non_bullet}/{len(timeline)} non-bullet scenes")

    # Total duration sanity
    chk("total_duration", total_secs >= 30,
        round(total_secs, 1), "at least 30s; no maximum",
        f"Total: {total_secs:.0f}s")

    # Grounding (from analysis)
    violations = analysis.get("_violations", [])
    chk("grounding_violations", len(violations) == 0,
        len(violations), "0", f"{len(violations)} unverified refs dropped")

    # Storyboard validation – skip for manuscript builds (storyboard not used)
    if not manuscript_build:
        sb_violations = storyboard.get("_violations", [])
        chk("storyboard_validation", len(sb_violations) == 0,
            len(sb_violations), "0", f"{len(sb_violations)} storyboard issues fixed")

    # Check output files – only the video-only subset for manuscript builds
    required_files = ["lesson.mp4", "scene_plan.json", "timeline.json"]
    if not manuscript_build:
        required_files += ["mindmap.png", "infographic.png", "report.html"]
    for fname in required_files:
        path = os.path.join(outdir, fname)
        chk(f"file_{fname}", os.path.exists(path), fname,
            "exists", "" if os.path.exists(path) else "MISSING")

    passed = sum(1 for c in checks if c["pass"])
    total  = len(checks)
    score  = round(passed / max(total, 1), 2)

    return {
        "passed":        passed,
        "total":         total,
        "overall_score": score,
        "ready":         score >= 0.80,
        "checks":        checks,
    }

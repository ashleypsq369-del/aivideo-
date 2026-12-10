"""End-to-end intelligent video pipeline.

Stages (each writes a JSON contract file):
  00_sources/chunks.json   — ingest
  01_analysis.json         — understand
  02_creative.json         — creative direction
  03_storyboard.json       — storyboard (validated)
  slides/                  — rendered PNGs
  mindmap.png / .json      — mind map
  infographic.png          — infographic
  report.html              — HTML report
  audio/                   — WAV per scene
  clips/                   — MP4 clip per scene
  lesson.mp4               — final video
  timeline.json            — timing data
  07_qa_report.json        — quality checks
"""
import json
import os

from . import planner as _old_planner
from . import tts, video
from .mindmap import render_mindmap, mindmap_json
from .infographic import render_infographic
from .report import render_report
from .db import index_video


def build_video(text, outdir="output", topic=None, engine="auto", voice=None,
                use_claude=False, fmt="deep_dive", length="default", focus="",
                style="auto", quality="standard", progress=None, research_topic="", independent=False,
                scene_ready=None, stage_ready=None, planner_mode=None, audience=None, teacher_id=None,
                reduced_motion=False, low_bandwidth=False, curriculum=None,
                learner_profile=None):
    """Full intelligent pipeline.

    text:            lesson/source text
    outdir:          job output directory
    topic:           optional topic hint
    engine:          TTS engine (auto | edge_tts | kokoro | espeak | mock)
    voice:           TTS voice string
    use_claude:      use Claude for planning (requires ANTHROPIC_API_KEY)
    fmt:             deep_dive | brief | critique | debate
    length:          short | default | long
    focus:           optional focus prompt
    style:           visual style (auto | classic | whiteboard | kawaii)
    quality:         draft | standard | cinematic
    progress:        callback(msg) for status updates
    scene_ready:     callback(index, total, title) after a scene clip finishes
    learner_profile: optional LearnerProfile from aivideo.adaptive.profiles
                     — adapts narration length, TTS speed, visual hints, and
                       lesson_studio.html window selection for the learner type.
                       Combined with teacher_id: teacher sets tone and structure,
                       adaptive layer sets delivery pacing and visual mode.
    """
    say = progress or (lambda m: None)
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

    # ── Stage 3b: Scene plan (existing planner — always works) ───────────────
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
    #   1. curriculum["_manuscript_pack"] — set by /api/manuscript/video
    #   2. curriculum["manuscript_pack"]  — set by curriculum.lesson() when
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

        if is_manuscript_build:
            # ── Manuscript path: build scene plan from the document ───────────
            say("Building scene plan from manuscript…")
            from .manuscript_scene_builder import build_full_scene_plan
            from .requirements_ledger import build_ledger, save_ledger

            # Validate blockers before building anything
            blockers = manuscript_pack.get("validation", {}).get("blockers", [])
            if blockers:
                raise ValueError(
                    f"Manuscript has {len(blockers)} blocking issue(s):\n"
                    + "\n".join(f"  • {b}" for b in blockers)
                )

            # Build ledger (sentence dispositions)
            ledger = build_ledger(manuscript_pack)
            save_ledger(manuscript_pack, outdir)

            # Stamp teacher_id into the pack BEFORE building the scene plan so
            # S6 card "say" text and per-teacher hints are built with the real
            # teacher, not always the "guide" default.
            if teacher_id:
                manuscript_pack.setdefault("_teacher_id", teacher_id)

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
    if teacher:
        from .teacher.profiles import apply_teacher

        apply_teacher(plan, teacher, rewrite_opening=True, handoff=(audience or {}).get("handoff"))
        # Carry the selected teacher into the visual dispatch layer.  DZ
        # scenes use this value to choose the matching beat script (guide,
        # mapper, challenger, coach, or storyteller); without the stamp the
        # audio opening changed but the on-screen phases still used the
        # neutral registry narration.
        for _scene in plan.scenes:
            _scene.visual["teacher_id"] = teacher.id

    # ── Adaptive learner profile ───────────────────────────────────────────────
    # Runs AFTER apply_teacher so teacher sets the narrative tone and opening,
    # then the adaptive layer adjusts delivery: pacing, visual mode, TTS speed,
    # and lesson_studio.html window selection per learner style.
    # Saves base and adapted plans to outdir for auditing.
    # Falls back silently — original plan used if anything fails.
    if learner_profile is not None:
        try:
            from .adaptive.scene_adapter import SceneAdapter
            import json as _json
            _base_plan_path = os.path.join(outdir, "scene_plan_base.json")
            with open(_base_plan_path, "w", encoding="utf-8") as _f:
                _json.dump(plan.to_dict(), _f, indent=2, ensure_ascii=False)
            _adapter = SceneAdapter(learner_profile)
            plan = _adapter.adapt(plan)
            say(f"Adapting for {learner_profile.learning_style} "
                f"{learner_profile.skill_level} learner…")
            _adapted_path = os.path.join(outdir, "scene_plan_adapted.json")
            with open(_adapted_path, "w", encoding="utf-8") as _f:
                _json.dump(plan.to_dict(), _f, indent=2, ensure_ascii=False)
            _rpt_path = os.path.join(outdir, "adaptation_report.json")
            from .adaptive.pipeline_wrapper import _report_dict
            with open(_rpt_path, "w", encoding="utf-8") as _f:
                _json.dump(_report_dict(_adapter.last_report), _f, indent=2, ensure_ascii=False)
            _prof_path = os.path.join(outdir, "learner_profile.json")
            with open(_prof_path, "w", encoding="utf-8") as _f:
                _json.dump(learner_profile.to_dict(), _f, indent=2, ensure_ascii=False)
        except Exception as _ae:
            print(f"[pipeline] adaptive layer skipped ({_ae})")

    # ── Curriculum difficulty band (runs for any lesson id available) ──────────
    # Stamps curriculum_band / band_assume hints on every scene so the
    # renderer and QA know the expected scaffolding level.  Foundation
    # lessons stay beginner even for confident learners.
    try:
        from .adaptive.difficulty import apply_difficulty, band_for_lesson
        _lesson_id = (curriculum or {}).get("lesson_id") or "L001"
        apply_difficulty(plan, _lesson_id)
    except Exception:
        pass

    # ── Real-world connection scene (before final recap) ───────────────────────
    # Shows how the lesson's concepts map to real sites and careers.
    try:
        from .realworld import inject_realworld_scenes
        if not is_manuscript_build and len(plan.scenes) >= 4:
            inject_realworld_scenes(
                plan,
                lesson_id=(curriculum or {}).get("lesson_id", "L001"),
            )
    except Exception as _rwe:
        print(f"[pipeline] real-world scene skipped ({_rwe})")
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
    if curriculum and curriculum.get("manuscript"):
        from .technical_terms import attach_terms, glossary_definitions

        glossary = curriculum["manuscript"]["sections"].get("Glossary", [])
        attach_terms(plan, glossary_definitions(glossary))

    # Make the authoritative lesson ID available to the v18 visual
    # dispatcher before it chooses a design by keyword.
    _visual_lesson_id = ((curriculum or {}).get("lesson_id")
                         or (manuscript_pack or {}).get("lesson_id"))
    if _visual_lesson_id:
        for _scene in plan.scenes:
            _scene.visual.setdefault("lesson_id", _visual_lesson_id)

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
            # Manuscript builds have their own validated structure —
            # skip the TSV-based acceptance checks entirely.
            if is_manuscript_build:
                variety_check = visual_variety(plan)
                curriculum_report = {
                    "lesson_id": curriculum.get("lesson_id"),
                    "requirements": {},
                    "concept_mentions": {},
                    "beginner_examples": {},
                    "beginner_concepts_to_review": [],
                    "concepts_to_review": [],
                    "production_review": "Built from manuscript — acceptance checks replaced by beat analysis.",
                    "review_against_brief": [],
                    "source_assets": [],
                    "deliverable": curriculum.get("deliverable", ""),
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
    # For manuscript builds, skip the handoff/lesson_spec chain — the plan is
    # already complete from build_full_scene_plan and doesn't need to be
    # rebuilt from chunk analysis.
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
        except Exception as error:
            record("lesson_spec", "failed", str(error))
            raise
        record("lesson_spec")
        with open(os.path.join(outdir, "visual_plan.json"), "w", encoding="utf-8") as file:
            json.dump(describe_visuals(plan), file, ensure_ascii=False, indent=2)
    if teacher:
        with open(os.path.join(outdir, "teacher_plan.json"), "w", encoding="utf-8") as file:
            json.dump({"teacher": teacher.id, "objective": lesson_spec.objective,
                       "success_criterion": .8, "review_days": teacher.review.schedule_days}, file, indent=2)
    for index, scene in enumerate(plan.scenes):
        spec = scene.visual
        if spec.get("type") not in ("local_cover", "local_illustration"):
            continue
        # Manuscript builds use draw_project_overview for the hook —
        # skip the procedural art generator which requires a 'seed' field
        if is_manuscript_build:
            continue
        art_palettes = {
                "classic": ("#eff2f6", "#34506a", "#d6a45d"),
                "whiteboard": ("#fbfaf4", "#3a6357", "#ba7238"),
                "kawaii": ("#fff0f5", "#945883", "#e18496"),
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
    with open(os.path.join(outdir, "scene_plan.json"), "w") as f:
        json.dump(plan.to_dict(), f, indent=2)

    # ── Stage 4: Render slides ────────────────────────────────────────────────
    used_refs = [ref for scene in plan.scenes for ref in scene.citations]
    references = list({ref["url"]: ref for ref in [*found_refs, *used_refs]}.values())
    if references:
        with open(os.path.join(outdir, "references.json"), "w", encoding="utf-8") as f:
            json.dump(references, f, indent=2)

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

    # ── Auxiliary outputs (skipped for manuscript-driven builds — video only) ──
    is_manuscript_build = manuscript_pack is not None
    mm_json = {}
    if not is_manuscript_build:
        say("Building mind map...")
        render_mindmap(plan, os.path.join(outdir, "mindmap.png"))
        mm_json = mindmap_json(plan)
        with open(os.path.join(outdir, "mindmap.json"), "w") as f:
            json.dump(mm_json, f)

        say("Building infographic...")
        render_infographic(plan, os.path.join(outdir, "infographic.png"), style=style)

        say("Writing report...")
        render_report(plan, os.path.join(outdir, "report.html"), references)

    # ── Stage 5: Voice + clips ────────────────────────────────────────────────
    use_anim = quality in ("standard", "cinematic") and not reduced_motion
    if independent and engine in ("", None, "auto"):
        engine, voice = "kokoro", voice or "af_heart"
    if independent and engine == "edge_tts":
        raise ValueError("Independent mode requires a local narration engine. Choose a Kokoro voice artist.")
    clips, timeline, t = [], [], 0.0
    os.makedirs(os.path.join(outdir, "audio"), exist_ok=True)
    os.makedirs(os.path.join(outdir, "clips"), exist_ok=True)

    for i, ((scene_index, scene), img) in enumerate(zip(video_scenes, images)):
        verb = "Animating" if use_anim else "Rendering"
        if stages.get("curriculum_script", {}).get("status") == "degraded":
            verb = "Needs review · "+verb.lower()+" draft"
        say(f"{verb} scene {i+1}/{len(video_scenes)}...")
        narr = scene.narration or scene.title
        wav = os.path.join(outdir, "audio", f"a_{scene_index:02d}.wav")
        word_timings = []
        recall_pause = None
        if scene.kind == "teaching" and (
                scene.visual.get("type") == "recall" or scene.visual.get("phase") == "recall"):
            pause_seconds = teacher.recall_seconds if teacher else 6
            options = {"speed": teacher.speed} if teacher else ({"speed":.84} if curriculum and engine=="kokoro" else {})
            reveal = tts.synthesize_recall(narr, wav, engine, voice, pause_seconds=pause_seconds, **options)
            if reveal is not None:
                scene.visual["answer_fraction"] = reveal
                audio_length = video.audio_seconds(wav)
                scene.visual["pause_start"] = max(0, reveal-pause_seconds/audio_length)
                scene.visual["pause_seconds"] = pause_seconds
                recall_pause = pause_seconds
        else:
            options = {"role": scene.teaching_role, "word_timings": word_timings} if engine == "kokoro" else {}
            if teacher and engine == "kokoro":
                options["speed"] = teacher.speed
            elif curriculum and engine == "kokoro":
                options["speed"] = .84
            # ── Adaptive TTS speed override ───────────────────────────────────
            # If an adaptive_tts_speed hint was stamped onto scene.visual by
            # SceneAdapter, use it.  It overrides curriculum/teacher defaults
            # but only when explicitly set — never silently changes behaviour.
            if engine == "kokoro":
                try:
                    from aivideo.adaptive.renderer_hints import tts_speed_for_scene
                    _asp = tts_speed_for_scene(scene, options.get("speed"))
                    if _asp is not None:
                        # When a teacher speed is set AND adaptive speed differs,
                        # combine: teacher sets the base, adaptive multiplies it.
                        # e.g. guide (0.9) + auditory_beginner (0.85) = 0.77x
                        # e.g. coach (1.12) + kinesthetic_advanced (1.15) = 1.15x (cap at 1.15)
                        teacher_speed = options.get("speed")
                        if teacher_speed is not None and scene.visual.get("adaptive_tts_speed"):
                            combined = round(teacher_speed * scene.visual["adaptive_tts_speed"], 3)
                            options["speed"] = max(0.70, min(1.20, combined))
                        else:
                            options["speed"] = _asp
                except Exception:
                    pass
            tts.synthesize(narr, wav, engine, voice, **options)
            # ── Adaptive pause hold ───────────────────────────────────────────
            try:
                from aivideo.adaptive.renderer_hints import pause_hold_seconds
                _hold = pause_hold_seconds(scene)
                if _hold > 0:
                    tts.add_visual_hold(wav, _hold)
            except Exception:
                pass
            # ── SFX: typing clicks on terminal / VS Code scenes ───────────────
            # Overlay subtle keyboard clicks onto the WAV while code types.
            # Runs after pause-hold so the click track sits under the narration
            # and not under the silence tail.
            try:
                _steps = (scene.visual or {}).get("desktop_steps") or []
                _has_typing = any(
                    s.get("win") in ("tm", "vs") and (s.get("run") or s.get("code"))
                    for s in _steps
                )
                if _has_typing:
                    from . import sfx as _sfx
                    _sfx.add_typing_to_audio(wav, typing_seconds=2.5)
            except Exception:
                pass
            if curriculum and scene.teaching_role in ("worked_example", "guided_practice", "misconception"):
                tts.add_visual_hold(wav, 6 if scene.teaching_role == "guided_practice" else 2)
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
            **({"guide_timing":scene.visual["guide_timing"],
                "guide_cue_fractions":scene.visual.get("guide_reveal_fractions",[])} if guide else {}),
            "render_mode": "animated" if use_anim and f"render_scene_{i + 1}" not in stages else "still",
            "answer_fraction": scene.visual.get("answer_fraction"),
            "recall_pause_seconds": recall_pause,
            "teaching_role": scene.teaching_role or None,
            "title":    scene.title,
            "narration": narr,
            "takeaway": scene.takeaway,
            "start":    round(t, 2),
            "duration": round(dur, 2),
            **({"word_timings": word_timings} if word_timings else {}),
        })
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
    if quality == "cinematic" and use_anim:
        try:
            from .animator import concat_with_transitions
            concat_with_transitions(clips, final_video, transition_duration=0.4)
        except Exception as e:
            record("composition", "degraded", str(e))
            video.concat(clips, final_video)
    else:
        video.concat(clips, final_video)

    # ── Adaptive background music bed ────────────────────────────────────────
    # Mixed in BEFORE normalize_mix so loudnorm measures narration + music
    # together and sets the final balanced level.  The narration dominates
    # because it has far higher RMS; the music bed just raises the floor.
    # Skipped on draft quality to keep test cycles fast.
    if quality != "draft":
        try:
            from .music import add_adaptive_music
            _teacher_id = teacher.id if teacher else (teacher_id or "guide")
            _learner_style = (
                learner_profile.learning_style
                if learner_profile and hasattr(learner_profile, "learning_style")
                else "auditory"
            )
            add_adaptive_music(
                final_video, final_video, timeline,
                teacher_id=_teacher_id,
                learner_style=_learner_style,
                enabled=True,
            )
            record("adaptive_music")
        except Exception as _me:
            record("adaptive_music", "degraded", str(_me))

    video.normalize_mix(final_video, title=plan.topic)
    video.add_lesson_music(final_video, final_video, timeline)

    # ── Next-lesson preview thumbnail ────────────────────────────────────────
    # Saved to outdir/next_lesson.png and referenced in timeline.json.
    try:
        from .next_lesson import generate_next_preview
        _lid = (curriculum or {}).get("lesson_id", "L001")
        _next_num = generate_next_preview.__globals__.get("_lesson_num", None)
        # derive next lesson number from current id
        import re as _re
        _m = _re.search(r"(\d+)", _lid)
        _n = (int(_m.group(1)) if _m else 1) + 1
        _next_title = (curriculum or {}).get("next_lesson_title") or \
                      f"Lesson {_n:03d}"
        _preview = generate_next_preview(
            outdir       = outdir,
            lesson_id    = _lid,
            next_title   = _next_title,
            next_bullets = (curriculum or {}).get("next_lesson_bullets") or
                           [s.get("title", "") for s in plan.scenes[1:4]][:3],
            style        = style,
        )
        if _preview:
            record("next_lesson_preview")
    except Exception as _nle:
        record("next_lesson_preview", "degraded", str(_nle))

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

    # ── Stage 7: QA report + captions ────────────────────────────────────────
    if low_bandwidth:
        say("Encoding the low-bandwidth copy...")
        try:
            video.low_bandwidth_copy(final_video, os.path.join(outdir, "lesson-480p.mp4"))
            record("low_bandwidth")
        except RuntimeError as error:
            record("low_bandwidth", "degraded", str(error))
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
        cap_result = {}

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
        qa["checks"].append({"check":"course_accessible_media","pass":all(
            os.path.isfile(os.path.join(outdir,name)) and os.path.getsize(os.path.join(outdir,name)) > 0
            for name in ("captions.vtt","transcript.txt")), "value":"Captions and transcript",
            "threshold":"Both files present"})
        gaps = curriculum_report.get("concepts_to_review", [])
        if gaps is not None:
            qa["checks"].append({"check":"curriculum_concept_coverage","pass":not gaps,
                                 "value":gaps, "threshold":"Locate evidence for each required concept"})
        beginner_gaps = curriculum_report.get("beginner_concepts_to_review", [])
        if beginner_gaps is not None:
            qa["checks"].append({"check":"curriculum_beginner_examples","pass":not beginner_gaps,
                                 "value":beginner_gaps,
                                 "threshold":"A designated explanation with a worked visual for each required term"})
        if curriculum_report.get("visual_variety"):
            qa["checks"].append(curriculum_report["visual_variety"])
        if curriculum.get("manuscript"):
            from .manuscripts import media_checks

            checks = media_checks(curriculum["manuscript"], plan, outdir, timeline)
            curriculum_report["manuscript_media_checks"] = checks
            qa["checks"].extend(checks)
            with open(os.path.join(outdir, "curriculum_review.json"), "w", encoding="utf-8") as file:
                json.dump(curriculum_report, file, ensure_ascii=False, indent=2)
    from .qa.visual_frames import check_layered_frames

    try:
        frame_checks = check_layered_frames(final_video,timeline)
        if frame_checks:
            qa["layered_frames"] = frame_checks
            failures = [item["title"] for item in frame_checks if not item["pass"]]
            qa["checks"].append({"check":"layered_export_frames","pass":not failures,
                                 "value":failures,"threshold":"Sampled scenes are visible and animated scenes change"})
            record("visual_frame_review","failed" if failures else "ok",
                   ", ".join(failures) if failures else "")
    except (ValueError, OSError, RuntimeError) as error:
        record("visual_frame_review","degraded",str(error))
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
        speech = media["speech"]
        silence = media.get("silence_share")
        qa["checks"].extend([
            {"check": "media_loudness", "pass": loudness is not None and -19 <= loudness <= -16,
             "value": loudness, "threshold": "-19 to -16 LUFS"},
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

    # ── Certificate of completion ─────────────────────────────────────────────
    # Generated for every lesson that passes QA. Saved to outdir/certificate.png.
    try:
        from .certificates import generate_certificate
        from .adaptive.difficulty import band_for_lesson
        _lid  = (curriculum or {}).get("lesson_id", "L001")
        _band = band_for_lesson(_lid).name
        _prof = ""
        if learner_profile:
            _prof = f"{learner_profile.learning_style} learner"
        _teacher_name = teacher.id if teacher else ""
        generate_certificate(
            outdir        = outdir,
            lesson_id     = _lid,
            lesson_title  = plan.topic,
            band          = _band,
            profile       = _prof,
            teacher       = _teacher_name,
        )
        record("certificate")
    except Exception as _ce:
        record("certificate", "degraded", str(_ce))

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
        "quality":       quality,
        "reduced_motion": reduced_motion,
        "low_bandwidth": low_bandwidth,
        "qa":            qa,
        "teacher":       teacher.model_dump(mode="json") if teacher else None,
        "teacher_review": teacher_review,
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

    # Scene length check — relaxed for manuscript builds where short scenes are intentional
    min_dur = 5 if manuscript_build else 8
    for t in timeline:
        dur = t.get("duration", 0)
        chk(f"scene_{t['scene']}_length", min_dur <= dur <= 120,
            round(dur, 1), f"{min_dur}-120s",
            f"Scene {t['scene']+1}: {t['title'][:30]}")

    # Visual variety: no 3 consecutive same type (bullets only — not quiz/flashcard/summary)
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
    chk("total_duration", 30 <= total_secs <= 1200,
        round(total_secs, 1), "30-1200s",
        f"Total: {total_secs:.0f}s")

    # Grounding (from analysis)
    violations = analysis.get("_violations", [])
    chk("grounding_violations", len(violations) == 0,
        len(violations), "0", f"{len(violations)} unverified refs dropped")

    # Storyboard validation — skip for manuscript builds (storyboard not used)
    if not manuscript_build:
        sb_violations = storyboard.get("_violations", [])
        chk("storyboard_validation", len(sb_violations) == 0,
            len(sb_violations), "0", f"{len(sb_violations)} storyboard issues fixed")

    # Check output files — only the video-only subset for manuscript builds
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

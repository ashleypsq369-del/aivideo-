"""Build a browser-only comparison frame for lesson/teacher/learner settings.

The preview deliberately reports the runtime source.  It does not silently
claim that the owner's v41 HTML files are part of the Python render path.
"""

from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import html
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from aivideo import curriculum
from aivideo.adaptive.profiles import get_profile
from aivideo.adaptive.scene_adapter import SceneAdapter
from aivideo.adaptive_presentation import apply_setting_narration
from aivideo.design_registry import resolve_scene_design
from aivideo.design_orchestrator import stamp_presentation
from aivideo.source_design_bridge import apply_source_designs
from aivideo.teacher.profiles import apply_teacher, profile_for
from aivideo.subject_library import apply_subject_profile, detect_subject
from aivideo.v28_designs import resolve_scene_template


OUT = ROOT / "output" / "previews" / "lesson_001_all_settings_narration_review.html"
TEACHERS = ("standard", "guide", "mapper", "challenger", "coach", "storyteller")
LEARNERS = ("standard", "visual_beginner", "auditory_beginner", "kinesthetic_beginner", "reading_beginner")
SUBJECT_OVERRIDES = {"L001": "web_frontend"}


def _source_label(scene) -> str:
    visual = scene.visual or {}
    contract = visual.get("presentation_contract") or {}
    layer = str(visual.get("source_layer") or contract.get("source_layer") or "v28")
    scene_id = visual.get("source_design", {}).get("scene_id") or contract.get("source_scene_id")
    if layer == "v41":
        return f"v41 exact scene {scene_id or 'matched'}"
    if layer == "general_v26.1":
        return f"general v26.1 scene {scene_id or 'matched'}"
    return "v28 animated fallback / generated authoring"


def _teacher_name(identifier) -> str:
    return "Standard narration" if identifier == "standard" else profile_for(identifier).display_name


def _learner_name(identifier) -> str:
    if identifier == "standard":
        return "Standard learner"
    profile = get_profile(identifier)
    return f"{profile.learning_style.replace('_', '/')} {profile.skill_level}"


def _scene_data(scene, index: int) -> dict:
    template, _ = resolve_scene_template(scene)
    visual = scene.visual or {}
    intent = visual.get("subject_visual_intent") or {}
    contract = visual.get("presentation_contract") or {}
    director = visual.get("narration_director") or {}
    source_design = visual.get("source_design") or {}
    named, _ = resolve_scene_design(scene)
    hint_keys = {
        "adaptive_learning_style", "adaptive_teacher", "adaptive_text_density",
        "adaptive_animation_level", "adaptive_skill_level", "adaptive_scaffolding",
        "adaptive_tts_speed", "adaptive_prefer_diagram", "adaptive_prefer_live_code",
        "adaptive_show_annotations",
    }
    hints = {key: visual[key] for key in hint_keys if key in visual}
    return {
        "index": index,
        "kind": scene.kind,
        "role": scene.teaching_role,
        "title": scene.title,
        "narration": scene.narration,
        "base_narration": director.get("base_text", scene.narration),
        "narration_mode": visual.get("adaptive_narration_mode", "source_explanation"),
        "narration_cues": list(visual.get("adaptive_narration_cues") or director.get("added_cues") or []),
        "visual_type": visual.get("type") or visual.get("visual_type") or "concept_map",
        "source": _source_label(scene),
        "source_layer": visual.get("source_layer", contract.get("source_layer", "v28")),
        "source_scene_id": source_design.get("scene_id") or contract.get("source_scene_id"),
        "template": template or named or "runtime fallback",
        "animation": contract.get("animation_profile") or contract.get("visual_animation") or "adaptive reveal",
        "source_native": bool(source_design.get("native")),
        "subject_id": visual.get("subject_id", ""),
        "subject_icon": visual.get("subject_icon", "book-open"),
        "grammar": intent.get("visual_grammar", "explanation_card"),
        "density": intent.get("content_density", "balanced"),
        "hints": hints,
    }


def build_data() -> dict:
    lessons = {}
    for lesson_id in ("L001",):
        row = curriculum.lesson(lesson_id)
        base = curriculum.teaching_plan(row)
        subject_id = SUBJECT_OVERRIDES[lesson_id]
        subject, evidence = detect_subject(base.topic, base.topic, subject_id)
        variants = []
        for teacher_id in TEACHERS:
            for learner_id in LEARNERS:
                plan = deepcopy(base)
                teacher = None if teacher_id == "standard" else profile_for(teacher_id)
                learner = None if learner_id == "standard" else get_profile(learner_id)
                if teacher:
                    apply_teacher(plan, teacher, rewrite_opening=True)
                if learner:
                    plan = SceneAdapter(learner).adapt(plan)
                apply_subject_profile(plan, subject, learner)
                # Mirror the production order: stamp the source contract,
                # attach exact native provenance, stamp again, then compile
                # the final setting-aware narration.
                stamp_presentation(plan, lesson_id, teacher=teacher, learner=learner,
                                   prefer_runtime=True, subject_profile=subject)
                source_report = apply_source_designs(
                    plan, lesson_id, native=True, prefer_runtime=True,
                )
                stamp_presentation(plan, lesson_id, teacher=teacher, learner=learner,
                                   prefer_runtime=True, subject_profile=subject)
                narration_report = apply_setting_narration(
                    plan, teacher=teacher, learner=learner, subject_profile=subject,
                )
                variants.append({
                    "id": f"{teacher_id}:{learner_id}",
                    "teacher": teacher_id,
                    "teacher_name": _teacher_name(teacher_id),
                    "learner": learner_id,
                    "learner_name": _learner_name(learner_id),
                    "learner_style": learner.learning_style if learner else "standard",
                    "skill_level": learner.skill_level if learner else "standard",
                    "pace": learner.pace_preference if learner else "standard",
                    "source_summary": {
                        "matched": len(source_report.get("matched", [])),
                        "fallback": len(source_report.get("fallback", [])),
                        "available_layers": source_report.get("available_layers", {}),
                    },
                    "narration_summary": {
                        "modes": sorted({item["mode"] for item in narration_report["scenes"]}),
                        "scene_count": narration_report["scene_count"],
                    },
                    "scenes": [_scene_data(scene, index) for index, scene in enumerate(plan.scenes)],
                })
        lessons[lesson_id] = {
            "id": lesson_id,
            "title": row["title"],
            "subject": subject.to_dict(),
            "subject_evidence": evidence,
            "variants": variants,
        }
    return {
        "runtime": "Current production path: v41 exact source → general v26.1 reusable source → v28/generated fallback, with adaptive narration compiled after visual actions",
        "external_files": [
            {"file": "UPGRADE_INSTRUCTIONS_general_player.md", "status": "design/instruction reference used to define the integration contract"},
            {"file": "general_scenes_v26.1.html", "status": "general reusable source layer, selected only by exact lesson/scene match"},
            {"file": "HANDOFF_v41.md", "status": "runtime/source-control specification"},
            {"file": "scene_visuals_v41.html", "status": "v41 custom source layer; exact scene matches override general scenes"},
        ],
        "teachers": list(TEACHERS),
        "learners": list(LEARNERS),
        "lessons": lessons,
    }


PAGE = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lesson 001 · all settings and narration review</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#0d1522;color:#e8edf4;font:14px "Segoe UI",Arial,sans-serif}.wrap{max-width:1800px;margin:auto;padding:18px}h1{margin:0 0 6px;font-size:24px}.lead{color:#aebdd0;max-width:1250px;line-height:1.5}.notice{margin:14px 0;padding:12px 14px;border:1px solid #536a85;background:#18263a;border-radius:9px;color:#d8e5f5}.controls{display:flex;gap:10px;flex-wrap:wrap;margin:14px 0;padding:12px;background:#152238;border-radius:9px;align-items:center}.controls label{color:#aebdd0}.controls select{background:#263851;color:#fff;border:1px solid #58708d;border-radius:6px;padding:7px 10px}.meta{color:#9eb1c9;margin:8px 0 14px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(390px,1fr));gap:14px}.variant{background:#142033;border:1px solid #344b68;border-radius:10px;padding:12px;min-width:0}.vhead{display:flex;justify-content:space-between;gap:10px;align-items:flex-start;margin-bottom:8px}.vhead h2{font-size:16px;margin:0}.badge{font-size:11px;color:#162033;background:#7ed6ff;border-radius:12px;padding:4px 8px;white-space:nowrap}.subbadge{display:inline-block;font-size:11px;color:#c3d5e9;background:#223750;border-radius:12px;padding:4px 8px;margin:0 4px 6px 0}.frame{height:300px;background:radial-gradient(circle at 72% 20%,#2e91c2,transparent 40%),linear-gradient(135deg,#092f5b,#1b679d 60%,#267ea9);border-radius:8px;position:relative;overflow:hidden;padding:15px}.desktop{height:100%;position:relative}.window{position:absolute;background:#1d2026;border-radius:7px;box-shadow:0 10px 25px #0008;overflow:hidden;color:#d5d9e0}.window.left{left:3%;top:7%;width:58%;height:76%}.window.right{right:3%;top:17%;width:38%;height:61%;background:#fff;color:#17212d}.bar{height:23px;background:#15171b;padding:5px 9px;font-size:11px;color:#adb6c2;white-space:nowrap;overflow:hidden}.right .bar{background:#eef1f4;color:#555}.body{padding:10px;font:12px/1.55 Consolas,monospace;height:calc(100% - 23px);overflow:hidden}.right .body{font:13px/1.4 "Segoe UI",Arial;padding:13px}.line{padding:2px 4px;border-left:3px solid transparent;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.line.hot{border-color:#ffbe44;background:#5a451f}.caption{position:absolute;left:15px;right:15px;bottom:10px;color:#fff;font-size:13px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.tag{position:absolute;right:13px;top:10px;background:#ffbe44;color:#211700;padding:5px 8px;border-radius:5px;font-size:11px;font-weight:700}.foot{margin-top:8px;color:#aebdd0;font-size:12px;line-height:1.45}.foot strong{color:#e8edf4}.narr{margin-top:7px;padding:8px;background:#0d1726;border-radius:6px;color:#dbe6f3;line-height:1.4}.script{margin-top:8px;border-top:1px solid #344b68;padding-top:8px}.script summary{cursor:pointer;color:#7ed6ff}.script ol{margin:8px 0 0 20px;padding:0}.script li{margin:0 0 8px;color:#cbd9e9}.route{color:#ffcf78;font-size:11px}.small{font-size:11px;color:#8fa5bf}.hidden{display:none}
</style></head><body><main class="wrap">
<h1>Lesson 001 · all teacher, learner, design and narration scenarios</h1>
<p class="lead">Lesson 1 settings board: compare all 30 teacher/learner combinations for the selected scene. Each card shows the exact setting-aware narration, narration mode, visual grammar, animation profile and source-design layer that the current engine selects.</p>
<div class="notice"><strong>Runtime truth:</strong> this board uses the current production contract: exact v41 scene first, general v26.1 scene second, then v28/generated fallback. The source facts remain fixed; teacher and learner settings change the delivery, density, pauses, cues and narration shape.</div>
<div class="controls"><label>Lesson <select id="lesson"></select></label><label>Scene <select id="scene"></select></label><span id="lessonMeta" class="meta"></span></div>
<section id="grid" class="grid"></section>
<details class="notice"><summary>Four supplied files: integration status</summary><div id="sources"></div></details>
</main><script>
const DATA=__DATA__;
const $=id=>document.getElementById(id),esc=s=>String(s??"").replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const lessons=Object.values(DATA.lessons);for(const l of lessons)$('lesson').add(new Option(l.id+" · "+l.title,l.id));
function current(){return DATA.lessons[$('lesson').value]||lessons[0]}
function fillScenes(){const l=current();$('scene').replaceChildren(...l.variants[0].scenes.map((s,i)=>new Option(String(i+1).padStart(2,'0')+" · "+s.title,i)));$('lessonMeta').textContent=l.subject.name+" · "+l.variants.length+" teacher/learner settings · "+(l.variants[0].source_summary.matched||0)+" exact native scene match(es) in this lesson plan; remaining scenes use fallback by evidence.";draw()}
function visual(s){const t=esc(s.title),n=esc(s.narration),type=String(s.visual_type).toLowerCase(),grammar=esc(s.grammar);const isBrowser=/browser|html|web|dom|page/.test(type),isTerm=/term|command|debug|run/.test(type),isChart=/chart|graph|timeline|map|comparison|tree/.test(type);let left=isTerm?"Terminal · "+s.subject_id:(isChart?"Lesson board · "+grammar:"VS Code · "+s.subject_id);let right=isBrowser?"Browser preview":(isChart?"Visual explanation":"Narration cue");let lines=[t,"source: "+s.source,"grammar: "+grammar,n].map((x,i)=>`<div class="line ${i===0?'hot':''}">${esc(x)}</div>`).join('');let rightBody=isBrowser?`<h3>${t}</h3><p>${n}</p>`:(isChart?`<div class="line hot">${grammar}</div><div class="line">${esc(s.subject_icon)} · ${esc(s.density)} density</div>`:`<p>${n}</p>`);return `<div class="frame"><div class="desktop"><div class="window left"><div class="bar">${esc(left)}</div><div class="body">${lines}</div></div><div class="window right"><div class="bar">${esc(right)}</div><div class="body">${rightBody}</div></div><div class="tag">${esc(s.role||s.kind)}</div><div class="caption">${t}</div></div></div>`}
function allNarration(v){return `<details class="script"><summary>Open the full Lesson 1 narration for this setting</summary><ol>${v.scenes.map(s=>`<li><strong>${esc(s.title)}</strong><br><span class="route">${esc(s.narration_mode)} · ${esc(s.source)} · ${esc(s.animation)}</span><br>${esc(s.narration)}</li>`).join('')}</ol></details>`}
function draw(){const l=current(),i=Number($('scene').value||0);$('grid').innerHTML=l.variants.map(v=>{const s=v.scenes[i]||v.scenes[0];const hints=Object.entries(s.hints||{}).map(([k,val])=>`<span class="subbadge">${esc(k.replaceAll('_',' '))}: ${esc(Array.isArray(val)?val.join(', '):val)}</span>`).join('');return `<article class="variant"><div class="vhead"><h2>${esc(v.teacher_name)} · ${esc(v.learner_name)}</h2><span class="badge">${esc(v.pace)} pace</span></div><span class="subbadge">skill: ${esc(v.skill_level)}</span><span class="subbadge">${esc(l.subject.name)} · ${esc(s.subject_icon)}</span><span class="subbadge">${esc(s.narration_mode)}</span>${hints}<div class="small">${esc(s.source)} · ${esc(s.template)} · ${esc(s.grammar)} · ${esc(s.animation)}</div>${visual(s)}<div class="narr"><strong>Selected-scene narration:</strong> ${esc(s.narration)}<br><span class="route">Base preserved: ${esc(s.base_narration)}${s.narration_cues.length?" · Added cues: "+esc(s.narration_cues.join(" | ")):""}</span></div>${allNarration(v)}<div class="foot"><strong>Source layer:</strong> ${esc(s.source_layer)}. <strong>Changes:</strong> teacher voice, learner pacing/density, pauses, cues and visual budget. <strong>Stays:</strong> lesson facts and source-grounded evidence.</div></article>`}).join('')}
$('lesson').onchange=fillScenes;$('scene').onchange=draw;fillScenes();$('sources').innerHTML=DATA.external_files.map(x=>`<p><strong>${esc(x.file)}</strong><br>${esc(x.status)}</p>`).join('');
</script></body></html>'''


def main() -> None:
    data = build_data()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(PAGE.replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")), encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main()

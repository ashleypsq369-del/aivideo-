"""Build a real-runtime review of the merged v41/general/v28 design system.

The source layer is resolved per scene slot, not per lesson: v41 custom scene
overrides win, the general player fills reusable scenes, and v28 renders the
adaptive fallback/envelope. Each card is still a real iframe, while the panel
shows the setting-specific narration, density, illustration level, and motion
contract used around that frame.
"""

from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from aivideo import curriculum
from aivideo.adaptive.profiles import get_profile
from aivideo.adaptive.scene_adapter import SceneAdapter
from aivideo.adaptive_presentation import compile_visual_contract, direct_narration
from aivideo.desktop_lesson import desktop_steps
from aivideo.desktop_stage import pack_lesson
from aivideo.design_orchestrator import resolve_presentation
from aivideo.design_registry import resolve_scene_design
from aivideo.models import Scene
from aivideo.source_design_bridge import player_for, source_catalog
from aivideo.subject_library import apply_subject_profile, detect_subject
from aivideo.teacher.profiles import apply_teacher, profile_for
from aivideo.v28_designs import resolve_scene_template


OUT_DIR = ROOT / "output" / "previews" / "lesson_001_real_design_settings_review"
OUT = ROOT / "output" / "previews" / "lesson_001_real_design_settings_review.html"
V28_SOURCE = ROOT / "aivideo" / "design_stage_v28.html"
TEACHERS = ("standard", "guide", "mapper", "challenger", "coach", "storyteller")
LEARNERS = ("standard", "visual_beginner", "auditory_beginner", "kinesthetic_beginner", "reading_beginner")
LESSONS = ("L001",)
SUBJECTS = {"L001": "web_frontend"}

V28_BRIDGE = r'''<script>
(function(){
  function shape(){
    const wrap=document.querySelector('body > .wrap');
    const stage=document.querySelector('#stage');
    const fit=document.querySelector('#fit');
    const screen=document.querySelector('#screen');
    const cap=document.querySelector('.cap');
    if(!wrap||!stage||!fit||!screen)return;
    const capHeight=Math.min(82,Math.max(76,Math.round(innerHeight*.11)));
    const screenHeight=Math.max(1,innerHeight-capHeight);
    const screenWidth=Math.min(innerWidth,Math.floor(screenHeight*16/9));
    document.body.style.margin='0';document.body.style.overflow='hidden';document.body.style.background='#0b1420';
    wrap.style.maxWidth='none';wrap.style.width='100%';wrap.style.height='100%';wrap.style.margin='0';wrap.style.padding='0';
    Array.from(wrap.children).forEach(el=>{if(el!==stage)el.style.display='none'});
    ['#task','#tbar'].forEach(selector=>document.querySelectorAll(selector).forEach(element=>element.style.display='none'));
    const scene=document.querySelector('#sc');if(scene)scene.style.inset='0';
    stage.style.width=screenWidth+'px';stage.style.margin='0 auto';stage.style.background='#0b1420';
    fit.style.width=screenWidth+'px';fit.style.height=screenHeight+'px';fit.style.maxWidth='none';fit.style.margin='0';fit.style.borderRadius='0';fit.style.boxShadow='none';
    screen.style.transform=`scale(${screenWidth/1280})`;
    if(cap){cap.style.width=screenWidth+'px';cap.style.height=capHeight+'px';cap.style.minHeight=capHeight+'px';cap.style.maxHeight=capHeight+'px';cap.style.margin='0';cap.style.borderRadius='0';cap.style.padding='6px 12px';cap.style.overflow='hidden';cap.style.flex='0 0 auto';const say=cap.querySelector('#say');if(say){say.style.fontSize='18px';say.style.lineHeight='1.2';say.style.maxHeight='2.4em';say.style.overflow='hidden'}}
  }
  function ready(){shape();parent.postMessage({type:'frame-review-ready'},'*')}
  addEventListener('message',e=>{const m=e.data||{};if(m.type!=='frame-review-v28'||!m.lesson||typeof setL!=='function')return;
    shape();const voice=document.querySelector('#vo');if(voice)voice.checked=false;document.body.dataset.reviewDensity=m.density||'';
    setL(m.lesson);play(Number(m.sceneIndex)||0);
    try{const scale=Number(m.paceScale)||1;if(typeof D!=='undefined'){D=Math.max(900,D/scale);t0=performance.now()}}catch(_){ }
    ready();
  });
  shape();
})();
</script>
'''


_LEGACY_SOURCE_BRIDGE = r'''<script>
(function(){
  function text(v){return String(v==null?'':v)}
  function adapt(m){
    document.body.dataset.reviewDensity=text(m.density);
    document.body.dataset.reviewAnimation=text(m.animation);
    let box=document.getElementById('__adaptive_review_envelope');
    if(!box){box=document.createElement('div');box.id='__adaptive_review_envelope';
      box.style.cssText='position:fixed;left:12px;right:12px;bottom:12px;z-index:2147483647;padding:9px 12px;border-radius:8px;background:rgba(12,26,43,.94);color:#eaf5ff;font:12px Segoe UI,Arial,sans-serif;box-shadow:0 3px 18px #0008;';document.body.appendChild(box)}
    box.textContent='Adaptive envelope · '+text(m.teacher)+' × '+text(m.learner)+' · '+text(m.density)+' visuals · '+text(m.animation)+' · '+text(m.narration);
    const say=document.querySelector('#say');if(say&&m.narration)say.textContent=m.narration;
    const voice=document.querySelector('#vo');if(voice)voice.checked=false;
    try{const scale=Number(m.paceScale)||1;if(typeof D!=='undefined'){D=Math.max(900,D/scale);t0=performance.now();}if(window.engine&&window.engine.play)window.engine.play()}catch(_){ }
  }
  addEventListener('message',e=>{const m=e.data||{};
    if(m.type==='source-load'&&m.sceneId){
      if(typeof ALL!=='undefined'){const x=ALL.find(s=>s.id===m.sceneId);if(x){V=[x];load(0,false)}}
      else if(window.engine&&window.engine.load)window.engine.load(m.sceneId);
    }
    if(m.type==='frame-review-adapt')adapt(m);
  });
})();
</script>
'''


SOURCE_BRIDGE = r'''<script>
(function(){
  function text(v){return String(v==null?'':v)}
  function normalizeText(root){
    const fixes=[
      [String.fromCodePoint(0x00e2,0x20ac,0x201c),'-'],
      [String.fromCodePoint(0x00e2,0x02dc,0x0080,0x0090),'[]'],
      [String.fromCodePoint(0x00e2,0x0153,0x2022),'x'],
      [String.fromCodePoint(0x00c2,0x00b7),' - '],
      [String.fromCodePoint(0x00c3,0x0097),' x '],
      [String.fromCodePoint(0x00e2,0x2020,0x2019),' -> '],
      [String.fromCodePoint(0x00e2,0x2020,0x0090),' <- '],
      [String.fromCodePoint(0x00e2,0x009c,0x0093),'OK'],
      [String.fromCodePoint(0x00e2,0x2014,0x2039),'o']
    ];
    const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
    const nodes=[];let node;while(node=walker.nextNode())nodes.push(node);
    for(const item of nodes){let value=item.nodeValue||'';for(const [bad,good] of fixes)value=value.split(bad).join(good);if(value!==item.nodeValue)item.nodeValue=value}
  }
  function shapePlayer(){
    const wrap=document.querySelector('body > .wrap');const fit=document.querySelector('#fit');const screen=document.querySelector('#screen');const cap=document.querySelector('.cap');if(!wrap||!fit||!screen)return;
    const capHeight=Math.min(82,Math.max(76,Math.round(innerHeight*.11)));const screenHeight=Math.max(1,innerHeight-capHeight);const screenWidth=Math.min(innerWidth,Math.floor(screenHeight*16/9));
    document.body.style.margin='0';document.body.style.overflow='hidden';document.body.style.background='#0b1420';wrap.style.width=screenWidth+'px';wrap.style.maxWidth='none';wrap.style.height=innerHeight+'px';wrap.style.margin='0 auto';wrap.style.padding='0';wrap.style.display='flex';wrap.style.flexDirection='column';wrap.style.alignItems='stretch';
    Array.from(wrap.children).forEach(el=>{if(el!==fit&&el!==cap)el.style.display='none'});
    ['#tbar','#task'].forEach(selector=>document.querySelectorAll(selector).forEach(element=>element.style.display='none'));
    const scene=document.querySelector('#sc');if(scene)scene.style.inset='0';
    fit.style.width=screenWidth+'px';fit.style.height=screenHeight+'px';fit.style.maxWidth='none';fit.style.margin='0';fit.style.borderRadius='0';fit.style.boxShadow='none';screen.style.transform=`scale(${screenWidth/1280})`;
    if(cap){cap.style.width=screenWidth+'px';cap.style.height=capHeight+'px';cap.style.minHeight=capHeight+'px';cap.style.maxHeight=capHeight+'px';cap.style.margin='0';cap.style.borderRadius='0';cap.style.padding='6px 12px';cap.style.overflow='hidden';cap.style.flex='0 0 auto';const say=cap.querySelector('#say');if(say){say.style.fontSize='18px';say.style.lineHeight='1.2';say.style.maxHeight='2.4em';say.style.overflow='hidden'}}
    const envelope=document.getElementById('__adaptive_review_envelope');if(envelope)envelope.remove();
    normalizeText(document.body);
  }
  function ready(){shapePlayer();parent.postMessage({type:'frame-review-ready'},'*')}
  function loadScene(id){
    if(window.engine&&window.engine.scenes)return window.engine.load(id);
    if(typeof DATA!=='undefined'&&typeof load==='function'){
      const rows=Array.isArray(DATA)?DATA:[];const index=rows.findIndex(x=>x&&x.id===id);
      if(index<0)return{ok:false,error:'no scene '+id};
      if(typeof V!=='undefined')V=[rows[index]];load(0,false);return{ok:true};
    }
    if(typeof ALL!=='undefined'&&typeof load==='function'){
      const index=ALL.findIndex(x=>x&&x.id===id);if(index<0)return{ok:false,error:'no scene '+id};
      if(typeof V!=='undefined')V=[ALL[index]];load(0,false);return{ok:true};
    }
    return{ok:false,error:'player has no compatible scene loader'};
  }
  function adapt(m){
    shapePlayer();document.body.dataset.reviewDensity=text(m.density);document.body.dataset.reviewAnimation=text(m.animation);
    const say=document.querySelector('#say');if(say&&m.narration)say.textContent=m.narration;const voice=document.querySelector('#vo');if(voice)voice.checked=false;
    try{const scale=Number(m.paceScale)||1;if(typeof D!=='undefined'){D=Math.max(900,D/scale);t0=performance.now()}if(window.engine&&window.engine.play)window.engine.play()}catch(_){ }
    ready();
  }
  addEventListener('message',e=>{const m=e.data||{};if(m.type==='source-load'&&m.sceneId){loadScene(m.sceneId);shapePlayer();setTimeout(()=>normalizeText(document.body),0)}if(m.type==='frame-review-adapt')adapt(m)});
  shapePlayer();
})();
</script>
'''


def copy_with_bridge(source: Path, destination: Path, bridge: str) -> None:
    text = source.read_text(encoding="utf-8", errors="replace")
    # Repair malformed symbol decoding in the review copy only. The supplied
    # files in Downloads remain untouched and remain the source of truth.
    for bad, good in (
        ("\u00e2\u20ac\u201c", "-"),
        ("\u00e2\u02dc\u0080\u0090", "[]"),
        ("\u00e2\u0153\u2022", "x"),
        ("\u00c2\u00b7", " - "),
        ("\u00c3\u0097", " x "),
        ("\u00e2\u2020\u2019", " -> "),
        ("\u00e2\u009c\u0093", "OK"),
    ):
        text = text.replace(bad, good)
    marker = "</script>"
    head, tail = text.rsplit(marker, 1)
    destination.write_text(head + marker + bridge + tail, encoding="utf-8")


def _source_label(scene) -> str:
    template, _ = resolve_scene_template(scene)
    if template:
        return f"v28 template: {template}"
    named, _ = resolve_scene_design(scene)
    if named:
        return f"v28 named design: {named}"
    return f"v28 renderer: {(scene.visual or {}).get('type', 'lesson card')}"


def _scene_meta(scene, index: int) -> dict:
    visual = scene.visual or {}
    intent = visual.get("subject_visual_intent") or {}
    return {
        "index": index,
        "title": scene.title,
        "role": scene.teaching_role or scene.kind,
        "narration": scene.narration,
        "design": _source_label(scene),
        "visual_type": visual.get("type") or visual.get("visual_type") or "lesson card",
        "grammar": intent.get("visual_grammar", "explanation_card"),
        "density": intent.get("content_density", "balanced"),
        "subject_icon": visual.get("subject_icon", "book-open"),
        "hints": {key: value for key, value in visual.items()
                  if key.startswith("adaptive_") or key in {"content_density", "subject_icon"}},
    }


def _pack_variant(plan, lesson_id: str) -> tuple[dict, list[dict]]:
    packed_scenes = []
    scene_map = []
    for index, scene in enumerate(plan.scenes):
        if scene.kind in ("quiz", "flashcard"):
            scene_map.append(None)
            continue
        steps = desktop_steps(scene)
        packed = pack_lesson(scene, steps, with_intro=False)
        scene_map.append(len(packed_scenes))
        packed_scenes.extend(packed.get("scenes", []))
    lesson = {
        "k": lesson_id,
        "title": plan.topic,
        "scenes": packed_scenes or [{"n": plan.topic, "s": []}],
    }
    return lesson, scene_map


def _source_file(player: str) -> str:
    filenames = {
        "v41": "scene_visuals_v41.html",
        "general_subject_v26": "general_scenes_subject_custom_v26.html",
        "general_basic_v26": "general_scenes_basic_v26.html",
        "general_v26.1": "general_scenes_v26.1.html",
    }
    filename = filenames.get(player, f"{player}.html")
    return f"lesson_001_real_design_settings_review/source_designs/{filename}"


def _lesson_slots(lesson_id: str) -> list[dict]:
    """Build the complete scene-slot union, including missing custom scenes."""
    catalog = source_catalog(prefer_runtime=True)
    by_player = {
        player: {item.scene_id: item for item in catalog.get(player, ())
                 if item.lesson_id == lesson_id}
        for player in ("v41", "general_subject_v26", "general_basic_v26", "general_v26.1")
    }
    all_items = [item for rows in by_player.values() for item in rows.values()]
    numbers = [int(item.scene_id.rsplit("S", 1)[1]) for item in all_items]
    if not numbers:
        return []
    slots = []
    for number in range(1, max(numbers) + 1):
        scene_id = f"{lesson_id}-S{number:02d}"
        source = next((by_player[player].get(scene_id)
                       for player in by_player if by_player[player].get(scene_id)), None)
        source_player = source.player if source else ""
        source_label = {
            "v41": "v41 custom override",
            "general_subject_v26": "subject-custom general reusable scene",
            "general_basic_v26": "basic general reusable scene",
            "general_v26.1": "legacy general reusable scene",
        }.get(source_player, "v28 fallback")
        slots.append({
            "id": scene_id,
            "number": number,
            "source": ({
                "player": source.player, "title": source.title,
                "say": source.narration, "path": source.path,
                "file": _source_file(source.player),
                "source_player": source.player,
            } if source else None),
            "precedence": source_label,
        })
    return slots


def _slot_meta(scene, slot: dict, teacher, learner, lesson_id: str,
               plan_index: int, subject) -> dict:
    source = slot.get("source") or {}
    base_scene = scene or Scene("teaching", slot["id"], narration=source.get("say", ""))
    # Use the source player's own words when reviewing a supplied scene.  The
    # plan scene can have a different teaching role or a different narration.
    preview_scene = deepcopy(base_scene)
    preview_scene.title = source.get("title") or getattr(base_scene, "title", slot["id"])
    preview_scene.narration = source.get("say") or getattr(base_scene, "narration", "")
    preview_scene.visual = dict(getattr(base_scene, "visual", {}) or {})
    preview_scene.visual["source_scene_number"] = slot["number"]
    contract = resolve_presentation(
        preview_scene, lesson_id, teacher=teacher, learner=learner,
        scene_number=slot["number"], prefer_runtime=True,
    )
    visual_contract = compile_visual_contract(
        preview_scene, subject_profile=subject, teacher=teacher,
        learner=learner, presentation_contract=contract,
    )
    result = direct_narration(
        preview_scene, teacher=teacher, learner=learner,
        subject_profile=subject, presentation_contract=contract,
        visual_contract=visual_contract,
    )
    base_narration = result.base_text
    narration = result.text
    visual = getattr(preview_scene, "visual", {}) or {}
    return {
        "index": slot["number"] - 1,
        "slot_id": slot["id"],
        "plan_index": plan_index,
        "title": source.get("title") or getattr(base_scene, "title", slot["id"]),
        "role": getattr(base_scene, "teaching_role", "") or getattr(base_scene, "kind", "teaching"),
        "narration": narration,
        "source_narration": base_narration,
        "design": (f"{contract.source_player} · {contract.source_title}"
                    if contract.source_scene_id else _source_label(base_scene)),
        "source_layer": contract.source_layer,
        "source_scene_id": contract.source_scene_id,
        "source_player": contract.source_player,
        "visual_type": visual.get("type") or visual.get("visual_type") or "lesson card",
        "grammar": visual_contract.grammar,
        "density": contract.visual_density,
        "illustration_level": contract.illustration_level,
        "animation_profile": contract.animation_profile,
        "visual_route": visual_contract.route,
        "visual_budget": visual_contract.budget,
        "narration_mode": result.mode,
        "subject_icon": visual.get("subject_icon", "book-open"),
        "hints": {key: value for key, value in visual.items()
                  if key.startswith("adaptive_") or key in {"content_density", "subject_icon"}},
        "contract": contract.to_dict(),
        "precedence": slot["precedence"],
    }


def build_data() -> dict:
    lessons = {}
    for lesson_id in LESSONS:
        catalog = source_catalog(prefer_runtime=True)
        slots = _lesson_slots(lesson_id)
        source_layers = {
            player: {
                "file": _source_file(player),
                "scenes": [{"id": item.scene_id, "title": item.title, "say": item.narration}
                           for item in rows if item.lesson_id == lesson_id],
            }
            for player, rows in catalog.items() if any(item.lesson_id == lesson_id for item in rows)
        }
        row = curriculum.lesson(lesson_id)
        base = curriculum.teaching_plan(row)
        subject, evidence = detect_subject(base.topic, base.topic, SUBJECTS[lesson_id])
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
                packed, scene_map = _pack_variant(plan, lesson_id)
                slot_meta = []
                slot_v28_map = []
                for slot in slots:
                    plan_index = min(slot["number"] - 1, max(0, len(plan.scenes) - 1)) if plan.scenes else 0
                    slot_meta.append(_slot_meta(
                        plan.scenes[plan_index] if plan.scenes else None,
                        slot, teacher, learner, lesson_id, plan_index, subject,
                    ))
                    packed_index = scene_map[plan_index] if scene_map and plan_index < len(scene_map) else None
                    if packed_index is None:
                        packed_index = next((item for item in scene_map if item is not None), 0)
                    slot_v28_map.append(packed_index)
                variants.append({
                    "id": f"{teacher_id}:{learner_id}",
                    "teacher": "Standard narration" if teacher is None else teacher.display_name,
                    "learner": "Standard learner" if learner is None else learner_id.replace("_", " ").title(),
                    "learning_style": "standard" if learner is None else learner.learning_style,
                    "skill_level": "standard" if learner is None else learner.skill_level,
                    "pace": "standard" if learner is None else learner.pace_preference,
                    "scene_meta": slot_meta,
                    "v28": packed,
                    "v28_scene_map": slot_v28_map,
                })
        lessons[lesson_id] = {
            "id": lesson_id,
            "title": row["title"],
            "subject": subject.to_dict(),
            "evidence": evidence,
            "backend": "v41 custom override → general reusable scene → v28 adaptive fallback",
            "variants": variants,
            "source": {"layers": source_layers, "slots": slots},
        }
    for lesson in lessons.values():
        lesson["backend"] = "v41 custom override -> subject-custom general -> basic general -> v28 adaptive fallback"
    # Copy the real source players and add the message bridge used by this
    # review.  The source files themselves remain unchanged in Downloads.
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    source_dir = OUT_DIR / "source_designs"
    source_dir.mkdir(parents=True, exist_ok=True)
    source_files = (
        ("v41", "scene_visuals_v41.html"),
        ("general_subject_v26", "general_scenes_subject_custom_v26.html"),
        ("general_basic_v26", "general_scenes_basic_v26.html"),
        ("general_v26.1", "general_scenes_v26.1.html"),
    )
    for player, filename in source_files:
        rows = source_catalog(prefer_runtime=True).get(player, ())
        target = source_dir / filename
        if rows:
            copy_with_bridge(Path(rows[0].path), target, SOURCE_BRIDGE)
        elif target.exists():
            # Do not leave an old source layer in the review assets after its
            # authoritative input has been removed or renamed.
            target.unlink()
    copy_with_bridge(V28_SOURCE, OUT_DIR / "design_stage_v28.html", V28_BRIDGE)
    return {
        "lessons": lessons,
        "teachers": list(TEACHERS),
        "learners": list(LEARNERS),
        "external_files": [
            {"file": "UPGRADE_INSTRUCTIONS_general_player.md", "role": "rules/reference; not executable"},
            {"file": "general_scenes subect custom v26..html", "role": "subject-custom general scene/type/theme player; editable source layer"},
            {"file": "general_scenes basic v26.html", "role": "basic general scene/type player; editable source layer"},
            {"file": "general_scenes_v26.1.html", "role": "legacy general player when present"},
            {"file": "HANDOFF_v41.md", "role": "handoff/coverage contract; not executable"},
            {"file": "scene_visuals_v41.html", "role": "custom scene override player (v41 coverage)"},
        ],
    }


PAGE = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lesson 1 · real v41, general and v28 frame review</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#0a1220;color:#eaf1f8;font:14px "Segoe UI",Arial,sans-serif}.wrap{max-width:1800px;margin:auto;padding:18px}h1{margin:0 0 8px;font-size:25px}.lead{color:#b8c9dc;line-height:1.5;max-width:1300px}.notice{padding:12px 14px;margin:14px 0;background:#15263b;border:1px solid #4c6786;border-radius:9px;line-height:1.5}.controls{display:flex;gap:10px;flex-wrap:wrap;align-items:center;padding:12px;margin:14px 0;background:#132238;border-radius:9px}.controls label{color:#b5c6d8}.controls select{margin-left:6px;background:#263b57;color:#fff;border:1px solid #607b9c;border-radius:6px;padding:7px 9px}.meta{color:#aebfd2;margin:8px 0 12px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(390px,1fr));gap:14px}.card{background:#142238;border:1px solid #3a5573;border-radius:10px;overflow:hidden}.head{padding:12px 13px 8px;display:flex;justify-content:space-between;gap:10px}.head h2{margin:0;font-size:16px}.pill{display:inline-block;padding:4px 8px;border-radius:12px;background:#29415e;color:#dceafb;font-size:11px;margin:0 4px 5px 0}.source{background:#1d684d}.v28{background:#75591b}.mapping{padding:0 13px 7px;color:#b2c4d8;font-size:12px;line-height:1.45}.frame{position:relative;margin:0 10px;aspect-ratio:16/11;background:#0c1726;border:1px solid #304a67;border-radius:7px;overflow:hidden}.frame::after{content:'Preparing scene...';position:absolute;inset:0;display:grid;place-items:center;color:#91a8c0;font-size:12px;letter-spacing:.3px}.frame.ready::after{display:none}.frame iframe{position:relative;z-index:1;width:100%;height:100%;border:0;background:#111;opacity:0;transition:opacity .15s ease}.frame.ready iframe{opacity:1}.detail{padding:10px 13px;color:#c4d4e5;line-height:1.45}.detail strong{color:#fff}.narr{margin-top:7px;padding:8px;background:#0b1625;border-radius:6px;max-height:110px;overflow:auto;color:#d9e7f4}.small{font-size:11px;color:#90a8c1}.error{color:#ffb4ad;background:#43272b;padding:12px;border-radius:7px}.docs{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:8px}.doc{padding:9px;background:#0c1726;border-radius:6px;color:#c8d7e7}.doc strong{color:#fff}@media(max-width:700px){.grid{grid-template-columns:1fr}.frame{aspect-ratio:16/11}}
</style></head><body><main class="wrap">
<h1>Lesson 1 · real v41, general and v28 design settings</h1>
<p class="lead">Every card below is one teacher × learner setting. The frame is the actual supplied player or the actual v28 player, not a painted mock. Select a Lesson 1 scene and design layer to compare all 30 settings and their narration.</p>
<div id="truth" class="notice"></div>
<div class="notice"><strong>Coverage rule:</strong> This board lets you inspect every supplied Lesson 1 source slot. A production render uses v41/general only when the lesson scene has an exact compatible ID or title; it never silently remaps a merely similar scene. Unmatched generated scenes stay on the actual v28 fallback.</div>
<div class="controls"><label>Lesson <select id="lesson"></select></label><label>Scene <select id="scene"></select></label><label>Design layer <select id="layer"><option value="precedence">Engine precedence</option><option value="v41">v41 custom source</option><option value="general_subject_v26">General subject-custom v26 source</option><option value="general_basic_v26">General basic v26 source</option><option value="general_v26.1">General v26.1 source</option><option value="v28">v28 animated fallback</option></select></label><span id="meta" class="meta"></span></div>
<section id="grid" class="grid"></section>
<details class="notice"><summary>Four supplied files and their runtime roles</summary><div id="docs" class="docs"></div></details>
</main><script>
const DATA=__DATA__, FRAME_CONFIG={}, $=id=>document.getElementById(id), esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const assetPath=value=>{const text=String(value||'');if(location.pathname.includes('/lesson-001-design-review'))return '/lesson-001-design-review/assets/'+text.replace(/^lesson_001_real_design_settings_review\//,'');return new URL(text,location.href).href};
const ids=Object.keys(DATA.lessons);for(const id of ids)$('lesson').add(new Option(id+' · '+DATA.lessons[id].title,id));
function current(){return DATA.lessons[$('lesson').value]||DATA.lessons[ids[0]]}
addEventListener('message',e=>{const m=e.data||{};if(m.type!=='frame-review-ready')return;document.querySelectorAll('.frame iframe').forEach(f=>{if(f.contentWindow===e.source)f.parentElement.classList.add('ready')})});
function selectedSlot(l){return l.source?.slots?.find(s=>s.id===$('scene').value)||null}
function sceneChoices(){const l=current();const slots=l.source?.slots||[];$('scene').replaceChildren(...slots.map(s=>new Option((s.source?'✓ ':'○ ')+s.id+' · '+(s.source?.title||'v28 fallback: source scene not supplied'),s.id)));if(slots.length)$('scene').value=slots[0].id;draw()}
function sourceFrame(l,sceneId){const s=l.source?.slots?.find(x=>x.id===sceneId);return s?.source?[assetPath(s.source.file),sceneId]:null}
function card(l,v){const selected=$('scene').value;const slotIndex=(l.source?.slots||[]).findIndex(s=>s.id===selected);const slot=(l.source?.slots||[])[slotIndex]||{};const src=sourceFrame(l,selected);const sourceMode=!!src;const meta=v.scene_meta[slotIndex]||v.scene_meta[0]||{};const runtime=sourceMode?(meta.source_player==='v41'?'v41 custom source':'v26.1 general source'):'v28 adaptive fallback';const frameId='f_'+v.id.replace(':','_');const frameSrc=sourceMode?src[0]:'three_lesson_frame_review/design_stage_v28.html';const load=sourceMode?{type:'source-load',sceneId:selected}:{type:'frame-review-v28',lesson:v.v28,sceneIndex:v.v28_scene_map[slotIndex]??0,density:meta.density,paceScale:meta.contract?.pace_scale||1};const adapt={type:'frame-review-adapt',teacher:v.teacher,learner:v.learner,density:meta.density,animation:meta.animation_profile,narration:meta.narration,paceScale:meta.contract?.pace_scale||1};FRAME_CONFIG[frameId]={src:frameSrc,load,adapt};const hints=Object.entries(meta.hints||{}).map(([k,x])=>`<span class="pill">${esc(k.replaceAll('_',' '))}: ${esc(Array.isArray(x)?x.join(', '):x)}</span>`).join('');const layerClass=sourceMode?'source':'v28';return `<article class="card"><div class="head"><div><h2>${esc(v.teacher)} · ${esc(v.learner)} learner</h2><span class="pill">${esc(v.learning_style)}</span><span class="pill">${esc(v.skill_level)}</span><span class="pill">${esc(v.pace)} pace</span></div><span class="pill ${layerClass}">${esc(runtime)}</span></div><div class="mapping"><strong>Precedence:</strong> ${esc(meta.precedence||'v28 fallback')}<br><strong>Design:</strong> ${esc(meta.design||selected)}<br><strong>Setting behavior:</strong> ${esc(sourceMode?'The authored source scene stays intact; v28 applies the adaptive narration, cue timing, density and emphasis envelope.':'v28 renders the fallback with this teacher/learner setting\'s lesson data, template route, density and pacing.')}</div><div>${hints}<span class="pill">visuals: ${esc(meta.density)}</span><span class="pill">budget: ${esc(meta.visual_budget??'')}</span><span class="pill">illustration: ${esc(meta.illustration_level)}</span><span class="pill">motion: ${esc(meta.animation_profile)}</span></div><div class="frame"><iframe id="${frameId}" loading="lazy" title="${esc(runtime)} frame"></iframe></div><div class="detail"><strong>Current engine scene:</strong> ${esc(meta.title||selected)}<br><strong>Route:</strong> ${esc(meta.visual_route||'source-native')} · <strong>Grammar:</strong> ${esc(meta.grammar||'source-native')} · <strong>Narration mode:</strong> ${esc(meta.narration_mode||'source-scene')}<br><strong>Visual type:</strong> ${esc(meta.visual_type||'source-native')}<div class="narr"><strong>Setting narration:</strong> ${esc(meta.narration||'No narration supplied.')}</div><div class="small"><strong>Source fact narration:</strong> ${esc(meta.source_narration||'This slot has no supplied source narration; v28 must be authored from the lesson source.')}</div></div></article>`}
function draw(){const l=current();const selected=$('scene').value;for(const key of Object.keys(FRAME_CONFIG))delete FRAME_CONFIG[key];const slot=selectedSlot(l);$('truth').innerHTML=`<strong>Runtime truth:</strong> ${esc(l.backend)}. ${slot?.source?`This slot resolves to ${esc(slot.source.player)} and is rendered by that real source player, with a v28 adaptive envelope per setting.`:`This slot has no supplied v41/general frame, so v28 is the honest fallback and the source gap remains visible.`}`;$('meta').textContent=`${l.subject.name} · ${l.variants.length} settings · ${l.source?.slots?.length||0} source slots · selected ${selected}`;$('grid').innerHTML=l.variants.map(v=>card(l,v)).join('');for(const [id,cfg] of Object.entries(FRAME_CONFIG)){const f=$(id);if(!f)continue;const send=()=>{if(!f.contentWindow)return;f.contentWindow.postMessage(cfg.load,'*');setTimeout(()=>f.contentWindow.postMessage(cfg.adapt,'*'),80)};f.onload=send;f.src=cfg.src;setTimeout(send,500)}}
$('lesson').onchange=sceneChoices;$('scene').onchange=draw;sceneChoices();$('docs').innerHTML=DATA.external_files.map(x=>`<div class="doc"><strong>${esc(x.file)}</strong><br>${esc(x.role)}</div>`).join('');
function sourceFrameReal(l,sceneId,layer){
  const slot=l.source?.slots?.find(x=>x.id===sceneId);
  if(layer==='v28')return null;
  if(layer==='precedence')return slot?.source?[slot.source.file,sceneId]:null;
  const sourceLayer=l.source?.layers?.[layer];
  const row=sourceLayer?.scenes?.find(x=>x.id===sceneId);
  return row&&sourceLayer.file?[assetPath(sourceLayer.file),sceneId]:null;
}
function layerLabel(layer,src){
  if(layer==='v41')return 'v41 custom source';
  if(layer==='general_subject_v26')return 'general subject-custom v26 source';
  if(layer==='general_basic_v26')return 'general basic v26 source';
  if(layer==='general_v26.1')return 'general v26.1 source';
  if(src&&src[0].includes('scene_visuals_v41'))return 'v41 custom source';
  if(src&&src[0].includes('subject_custom'))return 'general subject-custom v26 source';
  if(src&&src[0].includes('basic_v26'))return 'general basic v26 source';
  return 'v28 animated runtime';
}
function cardReal(l,v){
  const selected=$('scene').value,layer=$('layer').value;
  const slotIndex=(l.source?.slots||[]).findIndex(s=>s.id===selected),slot=(l.source?.slots||[])[slotIndex]||{};
  const src=sourceFrameReal(l,selected,layer),sourceMode=!!src,meta=v.scene_meta[slotIndex]||v.scene_meta[0]||{};
  const runtime=sourceMode?layerLabel(layer,src):'v28 animated runtime';
  const frameId='real_'+v.id.replace(':','_'),frameSrc=sourceMode?src[0]:assetPath('lesson_001_real_design_settings_review/design_stage_v28.html');
  const load=sourceMode?{type:'source-load',sceneId:selected}:{type:'frame-review-v28',lesson:v.v28,sceneIndex:v.v28_scene_map[slotIndex]??0,density:meta.density,paceScale:meta.contract?.pace_scale||1};
  const adapt={type:'frame-review-adapt',teacher:v.teacher,learner:v.learner,density:meta.density,animation:meta.animation_profile,narration:meta.narration,paceScale:meta.contract?.pace_scale||1};
  FRAME_CONFIG[frameId]={src:frameSrc,load,adapt};
  const hints=Object.entries(meta.hints||{}).filter(([k])=>!k.includes('animation_plan')).slice(0,9).map(([k,x])=>`<span class="pill">${esc(k.replaceAll('_',' '))}: ${esc(Array.isArray(x)?x.join(', '):x)}</span>`).join('');
  const layerClass=sourceMode?'source':'v28';
  return `<article class="card"><div class="head"><div><h2>${esc(v.teacher)} · ${esc(v.learner)}</h2><span class="pill">${esc(v.learning_style)}</span><span class="pill">${esc(v.skill_level)}</span><span class="pill">${esc(v.pace)} pace</span></div><span class="pill ${layerClass}">${esc(runtime)}</span></div><div class="mapping"><strong>Selected layer:</strong> ${esc(layer)}<br><strong>Precedence result:</strong> ${esc(meta.precedence||'v28 fallback')}<br><strong>Design behavior:</strong> ${esc(sourceMode?'This is the supplied player frame. The setting changes the narration envelope, cue timing, density and emphasis around the real design.':'No supplied frame exists for this selected layer/slot; this is the actual v28 animated fallback.')}</div><div>${hints}<span class="pill">visuals: ${esc(meta.density)}</span><span class="pill">illustration: ${esc(meta.illustration_level)}</span><span class="pill">motion: ${esc(meta.animation_profile)}</span></div><div class="frame"><iframe id="${frameId}" loading="lazy" title="${esc(runtime)} frame"></iframe></div><div class="detail"><strong>Lesson 1 scene:</strong> ${esc(meta.title||selected)}<br><strong>Route:</strong> ${esc(meta.visual_route||'source-native')} · <strong>Grammar:</strong> ${esc(meta.grammar||'source-native')} · <strong>Narration mode:</strong> ${esc(meta.narration_mode||'source-scene')}<div class="narr"><strong>Setting narration:</strong> ${esc(meta.narration||'No narration supplied.')}</div><div class="small"><strong>Source narration:</strong> ${esc(meta.source_narration||'No supplied narration for this slot; v28 uses the lesson source.')}</div></div></article>`;
}
function drawReal(){
  const l=current(),selected=$('scene').value,layer=$('layer').value;
  for(const key of Object.keys(FRAME_CONFIG))delete FRAME_CONFIG[key];
  const slot=selectedSlot(l),src=sourceFrameReal(l,selected,layer);
  $('truth').innerHTML=`<strong>Real frame:</strong> ${esc(layer==='precedence'?l.backend:layer+' selected')}. ${src?`This card uses the actual supplied ${esc(layer==='precedence'?(slot?.source?.player||'source'):layer)} player scene; the adaptive narration envelope is applied on top.`:'This slot/layer has no supplied source scene, so the actual v28 player is shown and the gap remains visible.'}`;
  $('meta').textContent=`${l.subject.name} · ${l.variants.length} teacher/learner settings · ${l.source?.slots?.length||0} Lesson 1 source slots · selected ${selected} · layer ${layer}`;
  $('grid').innerHTML=l.variants.map(v=>cardReal(l,v)).join('');
  for(const [id,cfg] of Object.entries(FRAME_CONFIG)){const f=$(id);if(!f)continue;const send=()=>{if(!f.contentWindow)return;f.contentWindow.postMessage(cfg.load,'*');setTimeout(()=>f.contentWindow.postMessage(cfg.adapt,'*'),80)};f.onload=send;f.src=cfg.src;setTimeout(send,500)}
}
$('lesson').onchange=sceneChoices;$('scene').onchange=drawReal;$('layer').onchange=drawReal;sceneChoices=()=>{const l=current();const slots=l.source?.slots||[];$('scene').replaceChildren(...slots.map(s=>new Option((s.source?'✓ ':'○ ')+s.id+' · '+(s.source?.title||'v28 fallback: source scene not supplied'),s.id)));if(slots.length)$('scene').value=slots[0].id;drawReal()};sceneChoices();
</script></body></html>'''


def main() -> None:
    data = build_data()
    page = PAGE.replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    # The v28 fallback lives beside the copied source players in the review
    # bundle. Resolve it through the same direct-preview/app-aware resolver as
    # the four supplied design layers.
    page = page.replace(
        "'three_lesson_frame_review/design_stage_v28.html'",
        "assetPath('lesson_001_real_design_settings_review/design_stage_v28.html')",
    )
    # Keep the review chrome ASCII-stable even when it is opened through a
    # browser/file association with a legacy code page. Lesson/source text is
    # left intact; these replacements target only known export artifacts.
    for bad, good in (
        ("\u00b7", " - "),
        ("\u00d7", " x "),
        ("\ufffd", ""),
        ("\u00c2\u00b7", " - "),
        ("\u00c3\u0097", " x "),
        ("\u00e2\u2020\u2019", " -> "),
        ("\u00e2\u009c\u0093", "OK"),
    ):
        page = page.replace(bad, good)
    OUT.write_text(page, encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main()

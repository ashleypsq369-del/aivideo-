"""Build a faithful audit page around the supplied HTML design players.

This is intentionally separate from the production renderer.  It proves which
source design is actually available for each scene and exposes missing source
coverage instead of replacing it with a generic mock frame.
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.build_lesson_settings_preview import build_data


DOWNLOADS = Path(r"C:\Users\User\Downloads")
OUT_DIR = ROOT / "output" / "previews" / "source_designs"
OUT = ROOT / "output" / "previews" / "lesson_001_021_source_design_integration_audit.html"
LEGACY_OUT = ROOT / "output" / "previews" / "lesson_001_021_teacher_learner_design_matrix.html"
# The supplied v26.1 export is the subject-custom general player.
GENERAL_SOURCE = DOWNLOADS / "general_scenes subect custom v26..html"
V41_SOURCE = DOWNLOADS / "scene_visuals_v41.html"

GENERAL_BRIDGE = r'''
<script>
/* Audit bridge: preserve the general player and add scene selection for the wrapper. */
addEventListener('message',e=>{const m=e.data||{};if(m.type!=='source-load')return;
  if(m.sceneId){const match=ALL.find(x=>x.id===m.sceneId);if(match){V=[match];load(0,false)}}
});
</script>
'''

V41_BRIDGE = r'''
<script>
/* Audit bridge: use the v41 player's real scene engine. */
addEventListener('message',e=>{const m=e.data||{};if(m.type==='source-load'&&m.sceneId&&window.engine)window.engine.load(m.sceneId)});
</script>
'''


def copy_with_bridge(source: Path, destination: Path, bridge: str) -> None:
    text = source.read_text(encoding="utf-8", errors="replace")
    marker = "</script>"
    head, tail = text.rsplit(marker, 1)
    destination.write_text(head + marker + bridge + tail, encoding="utf-8")


def source_ids() -> tuple[list[str], list[str], dict[str, dict], dict[str, dict]]:
    general = GENERAL_SOURCE.read_text(encoding="utf-8", errors="replace")
    start = general.index("const DATA=") + len("const DATA=")
    data, _ = json.JSONDecoder().raw_decode(general[start:])
    general_rows = [item for item in data if item.get("L") == 21]
    general_ids = [item["id"] for item in general_rows]
    general_meta = {item["id"]: {"title": item.get("title", ""), "say": item.get("say", "")} for item in general_rows}
    v41 = V41_SOURCE.read_text(encoding="utf-8", errors="replace")
    v41_ids = list(dict.fromkeys(re.findall(r"L001-S\d+", v41)))
    v41_meta = {}
    direct = re.compile(r"SC\.push\(\{id:'(L001-S\d+)',name:([\"'])(.*?)\2,apps:", re.S)
    for match in direct.finditer(v41):
        scene_id, _, title = match.groups()
        v41_meta[scene_id] = {"title": title, "say": ""}
    for match in re.finditer(r"RUN\('(L001-S\d+)','([^']*)'", v41):
        v41_meta.setdefault(match.group(1), {"title": match.group(2), "say": ""})
    return v41_ids, general_ids, v41_meta, general_meta


PAGE = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Source design integration audit · L001 and L021</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#0b1320;color:#e8edf4;font:14px "Segoe UI",Arial,sans-serif}.wrap{max-width:1500px;margin:auto;padding:18px}h1{margin:0 0 8px;font-size:24px}.lead{color:#b8c7d8;line-height:1.5;max-width:1150px}.notice{margin:14px 0;padding:12px 15px;border-radius:9px;background:#17263a;border:1px solid #526d8d;line-height:1.5}.controls{display:flex;flex-wrap:wrap;align-items:center;gap:10px;padding:12px;background:#152238;border-radius:9px;margin:14px 0}.controls label{color:#b8c7d8}.controls select{background:#243952;color:#fff;border:1px solid #597594;border-radius:6px;padding:7px 9px}.source{display:grid;grid-template-columns:minmax(0,1fr) 290px;gap:14px;align-items:start}.player{background:#101a29;border:1px solid #38516e;border-radius:9px;padding:8px}.player iframe{width:100%;height:820px;border:0;border-radius:6px;background:#0e1621}.panel{background:#142238;border:1px solid #38516e;border-radius:9px;padding:14px;line-height:1.45;position:sticky;top:12px}.panel h2{font-size:16px;margin:0 0 9px}.pill{display:inline-block;border-radius:12px;padding:4px 8px;margin:0 4px 6px 0;background:#2b405d;color:#d9e8f7;font-size:11px}.ok{background:#1c684b}.warn{background:#76521a}.bad{background:#713535}.missing{padding:28px;background:#321f25;border:1px solid #9a5c61;border-radius:8px;color:#ffdfe0;font-size:16px}.small{font-size:12px;color:#9fb2c8}.narr{margin-top:9px;padding:9px;background:#0d1726;border-radius:6px;max-height:180px;overflow:auto}.list{margin-top:12px;display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:8px}.source-note{margin:8px 0;padding:9px;background:#0d1726;border-radius:6px}.source-note strong{color:#fff}.hidden{display:none}@media(max-width:1000px){.source{grid-template-columns:1fr}.panel{position:static}}
</style></head><body><main class="wrap">
<h1>Source-design integration audit · Lesson 001 and Lesson 021</h1>
<p class="lead">This page uses the actual supplied design players. The large frame is not a generic recreation: it is the copied v41 hand-built player or the copied subject-custom v26 general player. The panel reports whether that scene exists in the supplied source and how the current teacher/learner adapter would alter the lesson contract.</p>
<div class="notice"><strong>Important:</strong> the four files are not equivalent runtime modules. The instruction and handoff files define rules; the two HTML files contain the actual browser design players. This audit makes that boundary visible and does not invent missing L021 scenes 04–07.</div>
<div class="controls"><label>Lesson <select id="lesson"><option value="L001">L001 · v41 hand-built source</option><option value="L021">L021 · subject-custom general v26 source</option></select></label><label>Scene <select id="scene"></select></label><label>Teacher <select id="teacher"></select></label><label>Learner <select id="learner"></select></label></div>
<div class="notice"><strong>Runtime boundary:</strong> the teacher/learner selectors audit the current engine contract beside the source player; they do not silently rewrite the supplied HTML. Production native capture requires an explicit compatible source scene ID. The instruction and handoff files remain constraints, not executable players.</div>
<div class="source"><section class="player"><iframe id="frame" title="Actual supplied source design player"></iframe></section><aside id="panel" class="panel"></aside></div>
<script>
const DATA=__DATA__,SOURCE=__SOURCE__,VARIANTS=__VARIANTS__;
const $=id=>document.getElementById(id),esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const lessonIds={L001:SOURCE.L001.ids,L021:SOURCE.L021.ids};const names={L001:'v41 hand-built source',L021:'subject-custom general v26 source'};
for(const [id,name] of Object.entries(VARIANTS.teachers))$('teacher').add(new Option(name,id));for(const [id,name] of Object.entries(VARIANTS.learners))$('learner').add(new Option(name,id));
function sourceFor(lid){return SOURCE[lid].file}
function currentVariant(){return VARIANTS.data[$('lesson').value][$('teacher').value+':'+$('learner').value]||{}}
function findScene(){const l=$('lesson').value,id=$('scene').value;return currentVariant().scenes?.find(s=>s.id===id)||{id,title:SOURCE[l].scenes[id]?.title||id,narration:SOURCE[l].scenes[id]?.say||'No exact current-engine scene mapping is available for this source scene.',hints:{},subject_id:l==='L001'?'web_frontend':'javascript',grammar:'source-native',visual_type:'source-native',source_native:true}}
function sceneOptions(){const lid=$('lesson').value;const actual=new Set(lessonIds[lid]);const all=lessonIds[lid].map(id=>({id,title:SOURCE[lid].scenes[id]?.title||id}));$('scene').replaceChildren(...all.map(s=>new Option((actual.has(s.id)?'✓ ':'○ ')+s.id+' · '+s.title,s.id)));if(all.length)$('scene').value=all[0].id;draw()}
function draw(){const l=$('lesson').value,s=findScene(),actual=new Set(lessonIds[l]),id=$('scene').value;const present=actual.has(id);const v=currentVariant();if(present){$('frame').classList.remove('hidden');$('frame').src=sourceFor(l);$('frame').onload=()=>{ $('frame').contentWindow.postMessage({type:'source-load',sceneId:id},'*')};}else{$('frame').classList.add('hidden');$('frame').removeAttribute('src')}
if(!s){$('panel').innerHTML='<div class="missing">No engine scene metadata available.</div>';return}
const status=present?`<span class="pill ok">source scene present</span>`:`<span class="pill bad">missing from supplied HTML</span>`;const source=present?SOURCE[l].label:'No faithful frame can be shown yet';const hints=Object.entries(s.hints||{}).map(([k,x])=>`<span class="pill">${esc(k.replaceAll('_',' '))}: ${esc(Array.isArray(x)?x.join(', '):x)}</span>`).join('');$('panel').innerHTML=`<h2>${esc(s.id)} · ${esc(s.title)}</h2>${status}<span class="pill">${esc(source)}</span><div class="source-note"><strong>Actual source:</strong><br>${esc(SOURCE[l].path)}</div><div class="source-note"><strong>Subject:</strong> ${esc(s.subject_id)}<br><strong>Base grammar:</strong> ${esc(s.grammar)}<br><strong>Engine visual:</strong> ${esc(s.visual_type)}</div><div>${hints}</div><div class="narr"><strong>Current engine narration for this setting:</strong><br>${esc(s.narration)}</div>${present?'':'<div class="missing">The supplied v41 handoff says L021 scene 04 is next. Scenes 04–07 are not present in either supplied player, so they must be designed before the engine can faithfully render them from these files.</div>'}`}
$('lesson').onchange=()=>{sceneOptions();$('frame').src=sourceFor($('lesson').value)};$('scene').onchange=draw;$('teacher').onchange=draw;$('learner').onchange=()=>{sceneOptions()};sceneOptions();
const sourceBox=document.createElement('div');sourceBox.className='notice';sourceBox.innerHTML=`<p><strong>Runtime design players</strong></p>`+Object.values(SOURCE).map(x=>`<p><strong>${esc(x.label)}</strong><br>${esc(x.path)}<br><span class="small">${x.ids.length} supplied scenes for this lesson selection.</span></p>`).join('')+`<p><strong>Instruction / handoff contracts</strong><br>UPGRADE_INSTRUCTIONS_general_player.md<br>HANDOFF_v41.md<br><span class="small">These documents are reviewed as constraints; they are not executed as scene players.</span></p>`;document.querySelector('.wrap').appendChild(sourceBox);
</script></main></body></html>'''


def main() -> None:
    v41_ids, general_ids, v41_meta, general_meta = source_ids()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    v41_copy = OUT_DIR / "scene_visuals_v41.html"
    general_copy = OUT_DIR / "general_scenes_subject_custom_v26.html"
    copy_with_bridge(V41_SOURCE, v41_copy, V41_BRIDGE)
    copy_with_bridge(GENERAL_SOURCE, general_copy, GENERAL_BRIDGE)
    data = build_data()
    compact = {}
    for lesson_id, lesson in data["lessons"].items():
        compact[lesson_id] = {}
        for variant in lesson["variants"]:
            compact[lesson_id][variant["id"]] = {
                "scenes": [
                    {"id": f"{lesson_id}-S{scene['index'] + 1:02d}", **scene}
                    for scene in variant["scenes"]
                ]
            }
    variants = {
        "teachers": {key: key.title() for key in data["teachers"]},
        "learners": {key: key.replace("_", " ").title() for key in data["learners"]},
        "data": compact,
    }
    source = {
        "L001": {"file": "source_designs/scene_visuals_v41.html", "label": "scene_visuals_v41.html", "path": str(V41_SOURCE), "ids": v41_ids, "scenes": v41_meta},
        "L021": {"file": "source_designs/general_scenes_subject_custom_v26.html", "label": "general_scenes subect custom v26..html", "path": str(GENERAL_SOURCE), "ids": general_ids, "scenes": general_meta},
    }
    html = PAGE.replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    html = html.replace("__SOURCE__", json.dumps(source, ensure_ascii=False).replace("</", "<\\/"))
    html = html.replace("__VARIANTS__", json.dumps(variants, ensure_ascii=False).replace("</", "<\\/"))
    OUT.write_text(html, encoding="utf-8")
    LEGACY_OUT.write_text(html, encoding="utf-8")
    print(OUT)
    print("L001 source scenes:", len(v41_ids), "L021 source scenes:", len(general_ids))


if __name__ == "__main__":
    main()

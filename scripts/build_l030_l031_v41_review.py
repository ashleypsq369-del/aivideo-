from __future__ import annotations

from html import escape
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "visual_library" / "custom_designs" / "scene_visuals_v41.html"
OUT = ROOT / "output" / "previews" / "design_playground" / "runs" / "l030-l031-engine-authored"


SCENES_JS = r"""
LESSON_LABEL='JavaScript Programming & Interactive Web Applications';
SC.splice(0,SC.length);
const codeLine=(n,html,id='')=>`<div class="rv demo-line" ${id?`id="${id}"`:''}><span class="ln">${n}</span><code>${html}</code></div>`;
const showOnly=s=>()=>{on(s)();only(s)()};
const moveVS=(html,id,left,top,width,height)=>html.replace(`id="${id}" style="left:60px;top:24px;width:1160px;height:620px"`,`id="${id}" style="left:${left}px;top:${top}px;width:${width}px;height:${height}px"`);
const appBrowser=(id,title,left,top,width,height,body)=>W(id,'lt',left,top,width,height,title,`<div class="nav"><span style="font-size:19px;color:#777">‹</span><span style="font-size:19px;color:#777">›</span><div class="addr">localhost:5500/index.html</div><span style="color:#777">⋮</span></div>${body}`);

SC.push({id:'L030-S07',name:'Breakpoint demonstration',apps:['code','browser'],say:"Let's look at a responsive layout. A breakpoint is the viewport width where a media query takes effect and the layout changes. Choose it where the content starts to feel cramped, rather than choosing a width only because it matches a device label. Here, the same project cards shift from one column to three as the browser gets wider.",html:
moveVS(VS({id:'l30-ide',title:'responsive-layout - Visual Studio Code',side:`<div class="row">${file.d}<span>responsive-layout</span></div><div class="row" style="padding-left:26px">${file.h}<span>index.html</span></div><div class="row" style="padding-left:26px">${file.c}<span>styles.css</span></div><div class="row" style="padding-left:26px">${file.j}<span>projects.js</span></div>`,tabs:`<div class="tab">styles.css</div>`,ed:`<div class="demo-editor"><div class="demo-file">styles.css</div>${codeLine(1,'.project-list {','l30-a')}${codeLine(2,'  display: grid;')}${codeLine(3,'  grid-template-columns: 1fr;')}${codeLine(4,'  gap: 16px;')}${codeLine(5,'}')}${codeLine(6,'','l30-gap')}${codeLine(7,'@media (min-width: 48rem) {','l30-b')}${codeLine(8,'  .project-list {')}${codeLine(9,'    grid-template-columns: repeat(3, 1fr);','l30-c')}${codeLine(10,'  }')}${codeLine(11,'}')}</div>`,panel:`<div class="panel"><div class="ptabs"><u>PROBLEMS</u><span>OUTPUT</span><span>TERMINAL</span></div><div class="term">CSS rule ready. Resize the browser to compare layouts.</div></div>`,sb:'CSS  Ln 1, Col 1'}),'l30-ide',30,38,770,570)+
appBrowser('l30-browser','Responsive project page - Chromium',760,84,490,475,`<main class="page" style="font:16px/1.45 'Segoe UI',Arial;color:#202124;padding:20px 22px"><div style="font-size:12px;letter-spacing:.08em;color:#5f6368">PROJECTS</div><h2 style="font:700 25px 'Segoe UI',Arial;margin:5px 0 14px">Your projects</h2><div id="l30-cards" class="project-grid"><article class="project-card rv" id="l30-p1"><b>Portfolio</b><span>Personal site</span></article><article class="project-card rv" id="l30-p2"><b>Weather app</b><span>Live forecast</span></article><article class="project-card rv" id="l30-p3"><b>Task tracker</b><span>Weekly tasks</span></article></div><div class="viewport-label" id="l30-width">Browser viewport: narrow</div></main>`),
steps:[A(.01,on('#l30-ide,#l30-browser,#l30-a,#l30-p1')),A(.12,on('#l30-browser')),
A(.32,showOnly('#l30-b')),
A(.48,()=>{on('#l30-b,#l30-c,#l30-p2,#l30-p3')();const g=$('#l30-cards',sc);g&&g.classList.add('wide');const w=$('#l30-width',sc);if(w)w.textContent='Browser viewport: wide'})]});

SC.push({id:'L031-S04',name:'Append a new DOM child',apps:['code','browser'],say:"The list already contains its existing content. First, create a new list item. Set its text to Project A, then append it to the list. The browser shows Project A at the end because append adds the new child after the existing children. This change appears in the live page immediately.",html:
moveVS(VS({id:'l31-append-ide',title:'script.js - Visual Studio Code',side:`<div class="row">${file.d}<span>project-list</span></div><div class="row" style="padding-left:26px">${file.h}<span>index.html</span></div><div class="row" style="padding-left:26px">${file.j}<span>script.js</span></div>`,tabs:`<div class="tab">script.js</div>`,ed:`<div class="demo-editor"><div class="demo-file">script.js</div>${codeLine(1,'const list = document.querySelector("#projects");','l31-ap1')}${codeLine(2,'const li = document.createElement("li");','l31-ap2')}${codeLine(3,'li.textContent = "Project A";','l31-ap3')}${codeLine(4,'list.append(li);','l31-ap4')}</div>`,panel:`<div class="panel"><div class="ptabs"><u>TERMINAL</u><span>OUTPUT</span></div><div class="term">&gt; Rendering project list…</div></div>`,sb:'JavaScript  Ln 1, Col 1'}),'l31-append-ide',30,38,770,570)+
appBrowser('l31-append-browser','Projects - Chromium',760,84,490,475,`<main class="page" style="font:16px/1.45 'Segoe UI',Arial;color:#202124;padding:20px 22px"><div style="font-size:12px;letter-spacing:.08em;color:#5f6368">LIVE PAGE</div><h2 style="font:700 25px 'Segoe UI',Arial;margin:5px 0 14px">Projects</h2><ul class="live-list"><li>Portfolio</li><li>Weather app</li><li class="rv" id="l31-new-item">Project A</li></ul><div class="dom-note rv" id="l31-result">New last child appended to <code>#projects</code></div></main>`),
steps:[A(.01,on('#l31-append-ide,#l31-append-browser,#l31-ap1')),A(.18,showOnly('#l31-ap2')),A(.38,showOnly('#l31-ap3')),A(.58,()=>{showOnly('#l31-ap4')();on('#l31-new-item')()}),A(.78,on('#l31-result'))]});

SC.push({id:'L031-S05',name:'Build markup with a template literal',apps:['code','browser'],say:"A template literal uses backticks and can place an expression inside a string with dollar sign and braces. Here, the project title becomes part of an li element in the markup string. That string can be inserted with innerHTML when the structure is known in advance. The browser then displays the generated project row.",html:
moveVS(VS({id:'l31-template-ide',title:'script.js - Visual Studio Code',side:`<div class="row">${file.d}<span>project-list</span></div><div class="row" style="padding-left:26px">${file.h}<span>index.html</span></div><div class="row" style="padding-left:26px">${file.j}<span>script.js</span></div>`,tabs:`<div class="tab">script.js</div>`,ed:`<div class="demo-editor"><div class="demo-file">Illustrative snippet</div>${codeLine(1,'const project = { title: "Project A" };','l31-t1')}${codeLine(2,'const markup = `<li>${project.title}</li>`;','l31-t2')}${codeLine(3,'list.innerHTML = markup;','l31-t3')}</div>`,panel:`<div class="panel"><div class="ptabs"><u>OUTPUT</u><span>TERMINAL</span></div><div class="term">Template string built from project data.</div></div>`,sb:'JavaScript  Template literal'}),'l31-template-ide',30,38,770,570)+
appBrowser('l31-template-browser','Projects - Chromium',760,84,490,475,`<main class="page" style="font:16px/1.45 'Segoe UI',Arial;color:#202124;padding:20px 22px"><div style="font-size:12px;letter-spacing:.08em;color:#5f6368">GENERATED PAGE</div><h2 style="font:700 25px 'Segoe UI',Arial;margin:5px 0 14px">Projects</h2><ul class="live-list"><li class="rv" id="l31-template-result">Project A</li></ul><div class="dom-note rv" id="l31-template-dom">Markup string inserted into the page</div></main>`),
steps:[A(.01,on('#l31-template-ide,#l31-template-browser,#l31-t1')),A(.2,showOnly('#l31-t2')),A(.43,showOnly('#l31-t3')),A(.7,on('#l31-template-result,#l31-template-dom'))]});

SC.push({id:'L031-S06',name:'Render functions connect data and UI',apps:['code','browser'],say:"A render function is a React idea for organizing a user interface into reusable units driven by data and state. Follow the path from the current data and state, through the render function, to the interface it produces. Keeping those responsibilities clear makes it easier to reason about what should appear and what causes it to update.",html:
moveVS(VS({id:'l31-render-ide',title:'project-dashboard - Visual Studio Code',side:`<div class="row">${file.d}<span>project-dashboard</span></div><div class="row" style="padding-left:26px">${file.j}<span>data.js</span></div><div class="row" style="padding-left:26px">${file.j}<span>state.js</span></div><div class="row" style="padding-left:26px">${file.j}<span>ProjectCard.jsx</span></div><div class="row" style="padding-left:26px">${file.j}<span>render.js</span></div>`,tabs:`<div class="tab">render.js</div>`,ed:`<div class="demo-editor"><div class="demo-file">UI update path</div><div class="render-flow"><div class="flow-node rv" id="l31-rdata"><small>INPUT</small><b>Data + state</b><span>What the UI can use</span></div><div class="flow-arrow rv" id="l31-rarr1">↓</div><div class="flow-node render-node rv" id="l31-rfn"><small>FUNCTION</small><b>Render function</b><span>Organizes reusable UI</span></div><div class="flow-arrow rv" id="l31-rarr2">↓</div><div class="flow-node rv" id="l31-rui"><small>RESULT</small><b>Rendered interface</b><span>Project cards on screen</span></div></div></div>`,panel:`<div class="panel"><div class="ptabs"><u>OUTPUT</u><span>PROBLEMS</span></div><div class="term">UI responsibilities are separated by role.</div></div>`,sb:'React concept  Data → render → UI'}),'l31-render-ide',30,38,770,570)+
appBrowser('l31-render-browser','Project dashboard - Chromium',760,84,490,475,`<main class="page" style="font:16px/1.45 'Segoe UI',Arial;color:#202124;padding:20px 22px"><div style="font-size:12px;letter-spacing:.08em;color:#5f6368">RENDERED UI</div><h2 style="font:700 25px 'Segoe UI',Arial;margin:5px 0 14px">Project dashboard</h2><div class="dashboard-card rv" id="l31-card1"><b>Portfolio</b><span>In progress</span></div><div class="dashboard-card rv" id="l31-card2"><b>Weather app</b><span>Ready to review</span></div><div class="state-label rv" id="l31-state">Shown from the current data and state</div></main>`),
steps:[A(.01,on('#l31-render-ide,#l31-render-browser,#l31-rdata')),A(.3,on('#l31-rarr1,#l31-rfn')),A(.52,on('#l31-rarr2,#l31-rui')),A(.76,on('#l31-card1,#l31-card2,#l31-state'))]});
"""


FRAME_CSS = r"""
html,body{margin:0!important;background:#0e1621!important;color:#e8edf4!important}
.wrap{width:100%!important;max-width:none!important;margin:0!important;padding:0!important}
.wrap>h1,.ctl,.sl,.note{display:none!important}
#fit{width:100%!important;max-width:none!important;border-radius:0!important;box-shadow:none!important}
#screen{background:radial-gradient(ellipse at 70% 30%,#3aa0d6 0,transparent 55%),linear-gradient(135deg,#0b3a6f,#1b6ca8 55%,#2b8fbf)!important}
#sc{inset:0!important}
#tbar{display:none!important}
.cap{margin:0!important;min-height:112px!important;justify-content:center!important;align-items:center!important;background:#0e1621!important;border-radius:0!important;padding:18px clamp(18px,5vw,72px)!important}
.cap>div{width:100%;max-width:1280px}
.cap .n,.cap .bar{display:none!important}
.cap #say{margin:0!important;text-align:center!important;font-size:clamp(22px,2.35vw,32px)!important;line-height:1.38!important;color:#f3f6fa!important}
.demo-editor{height:100%;padding:18px 20px;background:#1e1e1e;color:#d4d4d4;font:19px/1.65 Consolas,'Courier New',monospace;overflow:hidden}
.demo-file{color:#9cdcfe;font:600 14px/1.4 'Segoe UI',Arial,sans-serif;margin-bottom:14px}
.demo-line{white-space:pre;min-height:30px;padding:1px 6px;border-radius:3px}
.demo-line .ln{display:inline-block;width:32px;margin-right:16px;color:#858585;text-align:right;user-select:none}
.demo-line code{font:inherit;color:#d4d4d4}
.demo-line.hl{outline:2px solid #ffb020;outline-offset:-2px;background:#3a3324}
.project-grid{display:grid;grid-template-columns:1fr;gap:10px;transition:grid-template-columns .55s ease}
.project-grid.wide{grid-template-columns:repeat(3,minmax(0,1fr))}
.project-card{min-height:96px;border:1px solid #dadce0;border-radius:7px;padding:13px 11px;background:#f8f9fa;display:flex;flex-direction:column;gap:8px;font:14px 'Segoe UI',Arial,sans-serif;color:#202124}
.project-card span{font-size:12px;color:#5f6368}
.viewport-label{margin-top:12px;color:#5f6368;font:12px 'Segoe UI',Arial,sans-serif}
.live-list{font:18px/1.5 'Segoe UI',Arial,sans-serif;padding-left:24px;color:#202124}
.live-list li{padding:5px 2px}
.dom-note,.state-label{border-top:1px solid #dadce0;margin-top:16px;padding-top:12px;color:#5f6368;font:14px 'Segoe UI',Arial,sans-serif}
.dashboard-card{display:flex;justify-content:space-between;gap:8px;padding:13px 12px;margin:10px 0;background:#f8f9fa;border:1px solid #dadce0;border-radius:7px;font:14px 'Segoe UI',Arial,sans-serif;color:#202124}
.dashboard-card span{color:#5f6368}
.render-flow{display:flex;flex-direction:column;align-items:center;gap:7px;padding:3px 12px}
.flow-node{width:min(470px,95%);padding:11px 14px;border:1px solid #454545;border-left:4px solid #1e88e5;border-radius:5px;background:#252526;display:grid;grid-template-columns:86px 1fr;column-gap:12px;row-gap:4px;font:14px 'Segoe UI',Arial,sans-serif;color:#e8edf4}
.flow-node small{grid-row:span 2;color:#9cdcfe;letter-spacing:.08em;font-size:10px;align-self:center}
.flow-node b{font-size:16px}.flow-node span{color:#b8c1cc;font-size:12px}
.render-node{border-left-color:#ffb020}
.flow-arrow{color:#ffb020;font:700 22px 'Segoe UI',Arial,sans-serif;line-height:1}
@media(max-width:760px){.win#l30-ide,.win#l31-append-ide,.win#l31-template-ide,.win#l31-render-ide{transform:scale(.85);transform-origin:top left}.win#l30-browser,.win#l31-append-browser,.win#l31-template-browser,.win#l31-render-browser{transform:scale(.78);transform-origin:top right;left:auto!important;right:12px!important}.cap{min-height:132px!important}}
"""


def build_player() -> None:
    source = SOURCE.read_text(encoding="utf-8")
    marker = "/* ---------- player ---------- */"
    if marker not in source:
        raise RuntimeError("Could not locate the v41 player injection point")
    source = source.replace(marker, SCENES_JS + "\n" + marker, 1)
    source = source.replace("â€“ â˜ âœ•", "−  □  ×")
    old_load = "load(0,true);"
    new_load = "const requestedScene=new URLSearchParams(location.search).get('scene');const requestedIndex=SC.findIndex(s=>s.id===requestedScene);load(requestedIndex>=0?requestedIndex:0,true);"
    if old_load not in source:
        raise RuntimeError("Could not locate v41 initial scene load")
    source = source.replace(old_load, new_load, 1)
    old_caption = "$('#n').textContent=s.id+': '+s.name+'  ('+(cur+1)+' of '+SC.length+' in this batch)';$('#say').textContent=s.say;"
    new_caption = "$('#n').textContent='';const parts=s.say.match(/[^.!?]+[.!?]+(?:\\s|$)|[^.!?]+$/g)||[s.say];$('#say').textContent=parts[0].trim();"
    if old_caption not in source:
        raise RuntimeError("Could not locate v41 caption assignment")
    source = source.replace(old_caption, new_caption, 1)
    old_tick = "const p=el/D;"
    new_tick = "const p=el/D;const parts=SC[cur].say.match(/[^.!?]+[.!?]+(?:\\s|$)|[^.!?]+$/g)||[SC[cur].say];$('#say').textContent=(parts[Math.min(parts.length-1,Math.floor(p*parts.length))]||parts[0]).trim();"
    if old_tick not in source:
        raise RuntimeError("Could not locate v41 scene timing loop")
    source = source.replace(old_tick, new_tick, 1)
    if "</style>" not in source:
        raise RuntimeError("Could not locate v41 stylesheet end")
    source = source.replace("</style>", FRAME_CSS + "\n</style>", 1)
    target = OUT / "v41-preview.html"
    target.write_text(source, encoding="utf-8")


def build_index() -> None:
    scenes = [
        ("L030-S07", "Breakpoint demonstration", "Responsive layout", "An illustrative media-query example generated from the narration. The supplied scene source pairs breakpoint narration with unrelated JavaScript type-check code, so the mismatch is called out here."),
        ("L031-S04", "Append a new DOM child", "Code + live browser", "Uses the source-grounded worked example: create an li, set its text to Project A, then append it to the list. The browser result reveals as the code is narrated."),
        ("L031-S05", "Build markup with a template literal", "Code + live browser", "The snippet is an illustrative example authored from the source definition of template literals and innerHTML. It is marked illustrative rather than quoted as supplied lesson code."),
        ("L031-S06", "Render functions connect data and UI", "Concept model + live UI", "The source calls render functions a React concept but reuses a plain JavaScript DOM example. This scene uses the source's stated data, state, reusable-unit, and rendered-UI concepts without presenting that DOM snippet as React code."),
    ]
    cards = []
    for index, (sid, title, kind, note) in enumerate(scenes):
        cards.append(f'<button class="tab{" active" if index == 0 else ""}" data-scene="{escape(sid)}"><b>{escape(sid.replace("-", " · "))}</b><span>{escape(title)}</span></button>')
    html = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>L030 and L031 | v41-based scene review</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#101720;color:#edf2f7;font:16px/1.5 "Segoe UI",Arial,sans-serif}}main{{max-width:1500px;margin:0 auto;padding:24px clamp(14px,3vw,40px) 48px}}header{{display:flex;justify-content:space-between;align-items:end;gap:20px;margin-bottom:16px}}h1{{margin:0;font-size:clamp(24px,3vw,38px);line-height:1.12}}header p{{margin:6px 0 0;color:#bac5d1}}.source-label{{color:#60cdff;text-transform:uppercase;letter-spacing:.12em;font-weight:700;font-size:12px}}.tabs{{display:flex;gap:8px;flex-wrap:wrap;margin:18px 0 12px}}.tab{{text-align:left;cursor:pointer;background:#1c2938;color:#e8edf4;border:1px solid #3d5066;border-radius:8px;padding:10px 14px;min-width:185px;display:flex;flex-direction:column;gap:2px;font:inherit}}.tab span{{font-size:13px;color:#b9c5d2}}.tab.active{{border-color:#60cdff;box-shadow:inset 0 -3px #60cdff;background:#233448}}.stage{{border:1px solid #35475b;border-radius:9px;overflow:hidden;background:#0e1621}}iframe{{display:block;border:0;width:100%;height:calc((100vw - 2 * clamp(14px,3vw,40px)) * .5625 + 126px);max-height:960px;min-height:470px}}.meta{{margin-top:12px;padding:12px 16px;border:1px solid #35475b;border-radius:8px;background:#172331;color:#c5cfda}}.meta strong{{color:#fff}}.meta p{{margin:4px 0}}.limit{{border-left:4px solid #ffb020;padding-left:12px}}@media(max-width:650px){{header{{display:block}}.tabs{{display:grid;grid-template-columns:1fr 1fr}}.tab{{min-width:0}}iframe{{height:calc(100vw * .5625 + 142px);min-height:420px}}}}
</style></head><body><main><header><div><div class="source-label">Scene preview | v41 desktop language</div><h1>L030 and L031 scene review</h1><p>Real editor, file explorer, browser and output surfaces, with one scene at a time.</p></div></header><nav class="tabs" aria-label="Choose scene">{''.join(cards)}</nav><div class="stage"><iframe id="scene" title="Selected lesson scene" src="v41-preview.html?scene=L030-S07"></iframe></div><section class="meta"><strong id="scene-title">L030 · Scene 07 · Breakpoint demonstration</strong><p id="scene-kind">Responsive layout</p><p class="limit" id="scene-note">An illustrative media-query example generated from the narration. The supplied scene source pairs breakpoint narration with unrelated JavaScript type-check code, so the mismatch is called out here.</p></section></main><script>
const scenes={json.dumps(scenes, ensure_ascii=False)};const frame=document.querySelector('#scene');document.querySelectorAll('.tab').forEach((button,index)=>button.addEventListener('click',()=>{{document.querySelectorAll('.tab').forEach(item=>item.classList.toggle('active',item===button));const [id,title,kind,note]=scenes[index];frame.src='v41-preview.html?scene='+encodeURIComponent(id);document.querySelector('#scene-title').textContent=id.replace(/-S/, ' · Scene ')+' · '+title;document.querySelector('#scene-kind').textContent=kind;document.querySelector('#scene-note').textContent=note;}}));
</script></body></html>'''
    (OUT / "index.html").write_text(html, encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    build_player()
    build_index()
    print(f"Wrote {OUT / 'index.html'}")
    print(f"Wrote {OUT / 'v41-preview.html'}")


if __name__ == "__main__":
    main()

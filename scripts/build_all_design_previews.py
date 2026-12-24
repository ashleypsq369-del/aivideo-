import base64
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PREVIEW_DIR = ROOT / "output" / "previews" / "all_designs"
manifest = json.loads((PREVIEW_DIR / "manifest.json").read_text(encoding="utf-8"))
templates = manifest["templates"]
if len(templates) != 196:
    raise SystemExit(f"Expected 196 design templates, found {len(templates)}")

for template in templates:
    image_path = PREVIEW_DIR / f"{template['id']}.jpg"
    if not image_path.is_file():
        raise SystemExit(f"Missing rendered preview: {image_path.name}")

page = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>All 196 design previews - AI Video Studio</title>
<style>
:root{color-scheme:light;--ink:#172638;--muted:#5d6a77;--paper:#fffdf8;--line:#d8dedf;--blue:#1f5bb5;--navy:#13263e;font:15px/1.5 "Segoe UI",system-ui,sans-serif}*{box-sizing:border-box}body{margin:0;background:#f1f4f2;color:var(--ink)}header{background:var(--navy);color:white;padding:14px max(4vw,18px);display:flex;align-items:center;justify-content:space-between;gap:18px}header strong{font-size:18px}header a{color:white;font-weight:700}main{max-width:1600px;margin:auto;padding:22px}h1{font-size:clamp(26px,3vw,38px);margin:0 0 6px}.muted{color:var(--muted);margin:0 0 18px}.controls{display:flex;gap:12px;flex-wrap:wrap;align-items:end;padding:14px;background:var(--paper);border:1px solid var(--line);border-radius:10px;margin:16px 0}.controls label{display:grid;gap:5px;font-weight:700}.controls input,.controls select{font:inherit;padding:9px 11px;border:1px solid #bac5cf;border-radius:6px;background:white;color:var(--ink);min-width:240px}.count{margin-left:auto;color:var(--muted);font-weight:700}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:14px}.card{overflow:hidden;background:var(--paper);border:1px solid var(--line);border-radius:10px;box-shadow:0 2px 10px #14283b0c}.thumb-button{display:block;width:100%;padding:0;border:0;background:#0b1b2a;cursor:zoom-in}.thumb{display:block;width:100%;aspect-ratio:16/9;object-fit:cover}.info{padding:11px 13px 13px}.line{display:flex;gap:9px;align-items:baseline}.num{color:#b66a13;font-weight:800;letter-spacing:.05em;flex:none}.name{font-size:16px;font-weight:750}.group{color:var(--muted);font-size:13px;margin-top:3px}.animate{display:inline-block;margin-top:8px;color:var(--blue);font-weight:700}.empty{padding:24px;background:var(--paper);border:1px dashed var(--line);border-radius:10px}dialog{border:0;padding:0;background:#0b1119;color:white;border-radius:10px;max-width:min(96vw,1450px);box-shadow:0 16px 60px #0009}dialog::backdrop{background:#000b}dialog img{display:block;max-width:94vw;max-height:88vh}dialog button{position:absolute;right:10px;top:10px;border:0;border-radius:5px;padding:8px 12px;background:#fff;color:#111;font:700 14px inherit;cursor:pointer}@media(max-width:600px){main{padding:14px}.count{margin-left:0;width:100%}header{align-items:flex-start;flex-direction:column}}
</style></head><body>
<header><strong>Design template previews - 196</strong><a href="/aivideo/design_stage_v28.html">Open animated template studio</a></header>
<main><h1>All 196 design previews</h1><p class="muted">These are rendered frames from all 196 templates in the design engine. Search or filter by category, click an image to enlarge it, or open a template in the studio to edit and animate it.</p>
<section class="controls"><label>Search designs<input id="search" type="search" placeholder="Name, ID, or category"></label><label>Category<select id="group"><option value="">All categories</option></select></label><span id="count" class="count"></span></section>
<section id="grid" class="grid" aria-live="polite"></section><dialog id="zoom"><button type="button" id="close">Close</button><img id="zoomImage" alt="Expanded template preview"></dialog></main>
<script>
const designs=__DESIGNS__;
const grid=document.getElementById('grid'),search=document.getElementById('search'),group=document.getElementById('group'),count=document.getElementById('count'),zoom=document.getElementById('zoom'),zoomImage=document.getElementById('zoomImage');
for(const category of [...new Set(designs.map(x=>x.group))].sort()){const option=document.createElement('option');option.value=category;option.textContent=category;group.append(option)}
for(const item of designs){const card=document.createElement('article');card.className='card';card.dataset.key=(item.id+' '+item.name+' '+item.group).toLowerCase();card.dataset.group=item.group;card.dataset.number=item.number;
 const button=document.createElement('button');button.type='button';button.className='thumb-button';button.setAttribute('aria-label','Enlarge '+item.name+' preview');
 const img=document.createElement('img');img.className='thumb';img.src=item.src;img.alt='Rendered preview of '+item.name;img.loading='lazy';button.append(img);button.addEventListener('click',()=>{zoomImage.src=img.src;zoomImage.alt=img.alt;zoom.showModal()});
 const info=document.createElement('div');info.className='info';const line=document.createElement('div');line.className='line';const num=document.createElement('span');num.className='num';num.textContent=item.number;const name=document.createElement('span');name.className='name';name.textContent=item.name;line.append(num,name);
 const category=document.createElement('div');category.className='group';category.textContent=item.group;const link=document.createElement('a');link.className='animate';link.textContent='Animate this design';link.href='/aivideo/design_stage_v28.html?template='+encodeURIComponent(item.id);info.append(line,category,link);card.append(button,info);grid.append(card)}
function filter(){let shown=0;for(const card of grid.children){const ok=(!group.value||card.dataset.group===group.value)&&card.dataset.key.includes(search.value.toLowerCase().trim());card.hidden=!ok;if(ok)shown++}count.textContent=shown+' of 196 designs'}
search.addEventListener('input',filter);group.addEventListener('change',filter);document.getElementById('close').addEventListener('click',()=>zoom.close());zoom.addEventListener('click',e=>{if(e.target===zoom)zoom.close()});filter();
</script></body></html>'''

payload = []
for template in templates:
    item = {key: template[key] for key in ("id", "name", "group", "number")}
    image_path = PREVIEW_DIR / f"{template['id']}.jpg"
    item["src"] = "data:image/jpeg;base64," + base64.b64encode(image_path.read_bytes()).decode("ascii")
    payload.append(item)

output = page.replace("__DESIGNS__", json.dumps(payload, ensure_ascii=True, separators=(",", ":")))
(PREVIEW_DIR / "all_196_designs_preview.html").write_text(output, encoding="utf-8")
print(f"Wrote preview gallery with {len(payload)} rendered designs: {PREVIEW_DIR / 'all_196_designs_preview.html'}")

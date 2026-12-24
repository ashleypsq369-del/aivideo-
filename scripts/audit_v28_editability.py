"""Measure actual v28 field substitution without modifying the design library."""
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def audit():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        page.goto((ROOT / "aivideo/design_stage_v28.html").as_uri(), wait_until="load")
        rows = page.evaluate("""() => TPL_LIST.map(t => {
          try {
            const data = defaults(t), sentinels = [];
            for (const f of t.f || []) {
              const key=f[0], type=f[2], marker='EDITMARKER'+sentinels.length+'END';
              if (type === 'text' || type === 'textarea' || type === 'lines') {
                data[key] = Array.isArray(f[3]) ? [marker] : marker;
                sentinels.push({key, marker});
              }
            }
            const steps = t.make(data), encoded=JSON.stringify(steps);
            return {id:t.id,name:t.name,group:t.group,step_count:steps.length,
              checked_fields:sentinels.map(x=>({key:x.key, visible_in_step:encoded.includes(x.marker)})),
              has_design_fragment:steps.some(s=>!!(s.dz?.frag || s.hero?.frag)),
              warning:'Step serialization does not prove final render, animation, or removal of old artwork.'};
          } catch(e) { return {id:t.id,error:String(e)}; }
        })""")
        browser.close()
    return rows


if __name__ == "__main__":
    rows = audit()
    output = ROOT / "output/previews/v28_editability_audit.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    checked = sum(len(x.get("checked_fields", [])) for x in rows)
    found = sum(f["visible_in_step"] for x in rows for f in x.get("checked_fields", []))
    print(json.dumps({"designs":len(rows), "errors":sum(bool(x.get("error")) for x in rows),
                      "checked_fields":checked,"markers_in_steps":found,"report":str(output)}))

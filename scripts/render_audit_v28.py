"""Render every v28 template through the production capture playback path."""

from __future__ import annotations

import json
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "aivideo" / "design_stage_v28.html"


JS_AUDIT = r"""async () => {
  const out = [];
  const pageErrors = [];
  const visible = id => {
    const e = $(id);
    return e && e.classList.contains('on') && !e.hidden;
  };
  const activeName = () => {
    const win = WIN.filter(id => visible(id));
    if (visible('hero')) win.push('hero');
    if ($('dz') && !$('dz').hidden && $('dz').children.length) win.push('dz');
    if ($('lvhost') && getComputedStyle($('lvhost')).display !== 'none') win.push('lvhost');
    if ($('lab') && getComputedStyle($('lab')).display !== 'none') win.push('lab');
    return win;
  };
  const stageMetrics = () => {
    const screen = $('screen');
    const active = activeName();
    const roots = active.map(id => $(id)).filter(Boolean);
    const contentRoot = e => e && e.shadowRoot ? e.shadowRoot : e;
    const text = roots.map(e => {
      const r = contentRoot(e);
      return r.innerText || r.textContent || '';
    }).join(' ').trim();
    const sr = screen && screen.getBoundingClientRect();
    const screen_children = screen ? [...screen.children].map(e => {
      const b = e.getBoundingClientRect();
      return {id: e.id, className: String(e.className || ''), left: Math.round(b.left), right: Math.round(b.right),
        width: Math.round(b.width), scroll_width: e.scrollWidth, display: getComputedStyle(e).display};
    }) : [];
    const overflow_nodes = sr ? roots.flatMap(root => {
      const r = contentRoot(root);
      const elements = r.nodeType === 1 ? [r, ...r.querySelectorAll('*')] : [...r.querySelectorAll('*')];
      return elements.map(e => {
        const b = e.getBoundingClientRect();
        const parent = e.parentElement;
        const p = parent ? parent.getBoundingClientRect() : null;
        return {tag: e.tagName + (e.id ? '#' + e.id : '') + ((e.getAttribute && e.getAttribute('class')) ? '.' + e.getAttribute('class') : ''), left: Math.round(b.left), right: Math.round(b.right),
          parent: parent ? {tag: parent.tagName, className: parent.getAttribute('class'), left: Math.round(p.left), right: Math.round(p.right), width: Math.round(p.width)} : null,
          top: Math.round(b.top), bottom: Math.round(b.bottom)};
      }).filter(b => b.right > sr.right + 2 || b.left < sr.left - 2).slice(0, 12);
    }) : [];
    const surfaces = [...WIN, 'hero', 'dz'].map(id => {
      const e = $(id);
      if (!e) return {id, missing: true};
      const style = getComputedStyle(e);
      return {id, className: e.className, hidden: e.hidden,
        display: style.display, visibility: style.visibility,
        opacity: style.opacity, pointer_events: style.pointerEvents,
        children: e.querySelectorAll('*').length,
        text_length: (e.innerText || e.textContent || '').trim().length};
    });
    return {
      active,
      text_length: text.length,
      screen_width: screen ? screen.clientWidth : 0,
      screen_height: screen ? screen.clientHeight : 0,
      screen_scroll_width: screen ? screen.scrollWidth : 0,
      screen_scroll_height: screen ? screen.scrollHeight : 0,
      visible_children: roots.reduce((n, e) => n + contentRoot(e).querySelectorAll('*').length, 0),
      overflow_nodes,
      screen_children,
      surfaces,
    };
  };
  ++run;
  for (const t of TPL_LIST) {
    const record = {id: t.id, name: t.name, group: t.group, status: 'ok'};
    try {
      setL({k: 'RENDER AUDIT', title: t.name, scenes: [{tpl: t.id, data: defaults(t)}]});
      const first = L.scenes[0] && L.scenes[0].s && L.scenes[0].s[0];
      record.first_keys = first ? Object.keys(first) : [];
      record.expanded_steps = L.scenes[0] && L.scenes[0].s ? L.scenes[0].s.length : 0;
      if (first && first.win) show(first.win);
      if (first && first.hero) {
        const hero = $('hero');
        hero.innerHTML = first.hero.h;
        hero.className = 'on ' + first.hero.c;
      }
      const h = mk(run);
      h.sl = async () => {};
      for (const beat of L.scenes) {
        for (const action of (beat.s || [])) {
          await step(h, {...action, say: ''});
        }
      }
      await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
      const metrics = stageMetrics();
      Object.assign(record, metrics);
      if (!metrics.active.length) throw new Error('no visible render window');
      if (!metrics.visible_children && !metrics.text_length) throw new Error('rendered stage is empty');
      if (metrics.screen_width !== 1280 || metrics.screen_height !== 720) {
        throw new Error(`stage size ${metrics.screen_width}x${metrics.screen_height}`);
      }
      if (metrics.screen_scroll_width > metrics.screen_width + 2) {
        throw new Error(`horizontal stage overflow ${metrics.screen_scroll_width}px`);
      }
    } catch (error) {
      record.status = 'failed';
      record.error = String(error && error.stack || error);
    }
    out.push(record);
  }
  return out;
}"""


def main() -> None:
    errors: list[str] = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(BUNDLE.as_uri(), wait_until="load")
        page.wait_for_function("typeof window.setL === 'function'")
        records = page.evaluate(JS_AUDIT)
        browser.close()

    failed = [record for record in records if record["status"] != "ok"]
    result = {
        "bundle": str(BUNDLE),
        "rendered": len(records),
        "failed": len(failed),
        "page_errors": errors,
        "failures": failed,
        "status": "ok" if not errors and not failed else "failed",
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))
    if result["status"] != "ok":
        raise SystemExit(1)


if __name__ == "__main__":
    main()

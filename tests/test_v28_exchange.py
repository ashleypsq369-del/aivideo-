from aivideo.external_scene_plan import *
from playwright.sync_api import sync_playwright

def test_v28_exchange(tmp_path,monkeypatch):
    from aivideo import external_scene_plan as exchange
    monkeypatch.setattr(exchange,'STORE',tmp_path)
    rows=[t for t in exchange_library() if t['player']=='v28']
    assert len(rows)==198 and all(t.get('html_template') for t in rows)
    source="Earth Science. Water moves from the ocean to the clouds. Explore the water cycle."
    pid,data=export_package(source,['v28:intro-course'],Settings(visuals='basic'))
    manifest=json.loads(zipfile.ZipFile(io.BytesIO(data)).read('templates/1.json'))
    words=['Earth Science','Water','Water','moves','from','the','ocean','to','the','clouds','Explore the water cycle.','','']
    bindings=[dict(slot=s['id'],text=w,evidence=source) for s,w in zip(manifest['slots'],words,strict=True)]
    target=next(x['key'] for x in manifest['elements'] if x['tag']=='h1')
    raw=dict(title='Water cycle',package_id=pid,scenes=[dict(title='Water',narration=source,evidence=[source],
        edit=dict(template_id='v28:intro-course',bindings=bindings,cues=[dict(element=target,phrase='Water moves')]))])
    review=import_plan(raw)
    path=tmp_path/pid/review['review_id']/'scene-001.html'
    with sync_playwright() as pw:
        page=pw.chromium.launch().new_page(viewport={'width':1280,'height':720})
        page.goto(path.as_uri())
        page.evaluate('engine.seek(3)')
        assert 'Terminal' not in page.locator('#hero').inner_text()
        assert page.locator('#hero h1.engine-focus').is_visible()
        assert page.locator('#hero h1 .hw').first.evaluate("el=>getComputedStyle(el).opacity") == '1'
        assert 'ocean' in page.locator('#hero h1').inner_text().lower()
        page.screenshot(path=str(tmp_path/'review.png'))

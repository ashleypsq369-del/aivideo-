"""Build blank editable copies of the visible v28 stage using its own renderer."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from aivideo.design_template_library import _blank_fragment

ROOT = Path(__file__).resolve().parents[1]
STAGE = ROOT / 'aivideo/design_stage_v28.html'
DEST = ROOT / 'visual_library/design_templates/v28_frames.json'

CAPTURE = """async id=>{
 const t=TPL_MAP[id];
 L=expand({title:t.name,scenes:[{tpl:id}]});
 $('auto').checked=false;
 await play(0);
 for(const a of document.getAnimations())try{a.finish()}catch{}
 const nodes=[...$('screen').children].filter(n=>{
   const s=getComputedStyle(n);
   return !['task','spot','coach','key','rip','cur'].includes(n.id)&&s.display!='none'&&s.visibility!='hidden'&&+s.opacity>.01&&n.offsetWidth;
 });
 const styles=[];
 const html=nodes.map(n=>{
   const copy=n.cloneNode(true);
   if(n.shadowRoot)copy.innerHTML=n.shadowRoot.innerHTML;
   copy.querySelectorAll('style').forEach(x=>{styles.push(x.textContent.replaceAll(':host','#'+n.id));x.remove()});
   copy.querySelectorAll('script,iframe,object,embed,link,base').forEach(x=>x.remove());
   for(const x of [copy,...copy.querySelectorAll('*')])for(const a of [...x.attributes]){
     if(/^on|^src|^action|^formaction/i.test(a.name)||(/href$/i.test(a.name)&&!a.value.startsWith('#')))x.removeAttribute(a.name);
   }
   return copy.outerHTML
 }).join('');
 return {html,css:styles.join(' '),roots:nodes.map(n=>n.id)}
}"""

def build():
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        page=browser.new_page(viewport={'width':1280,'height':720})
        page.route('http**',lambda route:route.abort())
        page.goto(STAGE.as_uri())
        css='\n'.join(page.locator('style').all_text_contents())
        page.evaluate("""()=>{
          ++run;
          const original=mk;
          mk=id=>{const h=original(id);h.sl=h.say=h.pr=async()=>{};return h};
          narrate=async()=>{};
          const timeout=window.setTimeout;
          window.setTimeout=(fn,ms,...args)=>timeout(fn,0,...args);
        }""")
        rows={}
        for key in page.evaluate('TPL_LIST.map(t=>t.id)'):
            try:
                row=page.evaluate(CAPTURE,key)
                html,slots=_blank_fragment(row.pop('html'))
                if not html: raise ValueError('empty')
                rows[key]=dict(row,html_template=html,slots=slots)
            except Exception as exc:
                print(key,str(exc)[:120],flush=True)
        browser.close()
    print(len(rows),flush=True)
    DEST.write_text(json.dumps(dict(rows=rows,css=css),ensure_ascii=False),encoding='utf8')

if __name__=='__main__':
    build()

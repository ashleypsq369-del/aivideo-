const {createInterface} = require('node:readline');
const fs = require('node:fs');
const path = require('node:path');

function driver() {
  try { return require('playwright-core'); } catch (error) {
    const root = path.join(process.env.LOCALAPPDATA || '', 'ms-playwright-go');
    if (!fs.existsSync(root)) throw error;
    const versions = fs.readdirSync(root).sort((a,b)=>b.localeCompare(a,undefined,{numeric:true}));
    return require(path.join(root, versions[0], 'package'));
  }
}

async function capture() {
  const input = createInterface({input:process.stdin})[Symbol.asyncIterator]();
  const config = JSON.parse((await input.next()).value);
  // Older saved plans shortened objective rows while retaining the full spoken line.
  const objectiveSteps = config.lesson.scenes.flatMap(beat => beat.s)
    .filter(step => step.hero?.c === 'intro-today');
  const lines = objectiveSteps.map(step => (step.say || '').trim()
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;').replace(/'/g, '&#x27;'));
  for (const step of objectiveSteps) {
    step.hero.h = step.hero.h.replace(/(<em>\d+<\/em><span>)([^<]*)…(<\/span>)/gu,
      (original, start, prefix, end) => {
        const line = lines.find(text => text.startsWith(prefix));
        return line ? start + line + end : original;
      });
  }
  const browser = await driver().chromium.launch({executablePath:config.browser});
  try {
    const page = await browser.newPage({viewport:{width:1280,height:720},deviceScaleFactor:1.5});
    await page.route(/^https?:/, route => route.abort());
    await page.clock.install({time:new Date('2025-01-01T00:00:00Z')});
    await page.goto(config.url);
    await page.clock.pauseAt(new Date('2025-01-01T00:01:00Z'));
    // Rehearse the player's own actions without waiting. This includes typing,
    // page changes and countdowns, whose lengths depend on the lesson data.
    const rehearsal = await browser.newPage({viewport:{width:1280,height:720}});
    await rehearsal.route(/^https?:/, route => route.abort());
    await rehearsal.goto(config.url);
    const budgets = await rehearsal.evaluate(async lesson => {
        ++run;
        setL(lesson);
        const durations=[];
        const firstStep = L.scenes[0] && L.scenes[0].s && L.scenes[0].s[0];
        if(firstStep&&firstStep.win){show(firstStep.win);}
        else if(firstStep&&firstStep.hero){var e=$('hero');e.innerHTML=firstStep.hero.h;e.className='on '+firstStep.hero.c;}
        for (const beat of L.scenes) {
            const h=mk(run);
            let ms=0;
            h.sl=async delay=>{ms+=delay;};
            for (const action of beat.s) await step(h,{...action,say:''});
            // Use the larger of: (a) the HTML animation time from h.sl,
            // (b) the sum of all w fields in the beat — which is what
            // render_motion_clip actually holds each beat for.
            // This ensures captureRate is not so high that the animation
            // completes before the first sample frame is taken.
            const wTotal = beat.s.reduce((sum,a)=>sum+(a.w||0),0);
            durations.push(Math.max(1, ms, wTotal));
        }
        return durations;
    },config.lesson);
    await rehearsal.close();
    await page.evaluate(([lesson,words]) => {
                ++run;
                setL(lesson);
                // Show first window (skip if first step is hero intro)
                var firstScene=L.scenes[0],firstStep=firstScene&&firstScene.s&&firstScene.s[0];
                if(firstStep&&firstStep.win){
                    show(firstStep.win);
                }else if(firstStep&&firstStep.hero){
                    // Hero scene: set the hero div visible directly
                    var e=$('hero');e.innerHTML=firstStep.hero.h;e.className='on '+firstStep.hero.c;
                    // Hide all windows so only the hero shows
                    ['vs','tm','br','lb','wb','dt','xw'].forEach(id=>$(id).classList.remove('on'));
                }
                for (const beat of L.scenes) for (const action of beat.s) action.say='';
                const helpers=mk;
                window.mk=id=>{
                    const h=helpers(id);
                    h.sl=ms=>new Promise((resolve,reject)=>setTimeout(
                        ()=>id===run?resolve():reject(0),ms*window.captureRate));
                    return h;
                };
                $('auto').checked=false;
                $('vo').checked=false;
                window.captureWords=words;
                const stage=$('screen'), cap=document.querySelector('.cap');
                const canvas=document.createElement('div');
                canvas.style.cssText='position:fixed;inset:0;background:#121b24;z-index:1000';
                document.body.append(canvas);
                canvas.append(stage,cap);
                stage.style.cssText='position:absolute;left:6%;top:0;transform:scale(.88);transform-origin:top left';
                cap.style.cssText='position:absolute;inset:88% 0 0;margin:0;padding:4px 5%;display:flex;align-items:center;justify-content:center;background:#121b24;color:white';
                $('n').style.display='none';
                const observer = new MutationObserver(() => {
                    const iframe = $('page').querySelector('iframe');
                    if (iframe && $('bti').textContent === 'Responsive preview') {
                        if (!iframe.dataset.measured) {
                            iframe.dataset.measured = 'yes';
                            iframe.style.boxSizing='content-box';
                            new ResizeObserver(([entry]) => {
                                if (iframe.isConnected) $('addr').textContent =
                                    'file:///index.html   ·   '+Math.round(entry.contentRect.width)+' CSS px';
                            }).observe(iframe);
                        }
                    }
                });
                observer.observe($('page'),{childList:true});
                const cards=$('cb');
                cards.style.overflowY='auto';
                cards.style.overflowWrap='anywhere';
                new MutationObserver(records=>{
                    for (const record of records) {
                        const row=record.target;
                        if (row.parentElement===cards && row.classList.contains('on')) {
                            const offset=row.getBoundingClientRect().bottom-cards.getBoundingClientRect().bottom;
                            if (offset>0) cards.scrollTop+=offset;
                        }
                    }
                }).observe(cards,{subtree:true,attributes:true,attributeFilter:['class']});
                cap.style.maxWidth='100%';
                cap.style.overflowWrap='anywhere';
                const editor=$('code');
                new MutationObserver(()=>{
                    const caret=editor.querySelector('.caret');
                    if (caret && $('vs').classList.contains('on')) caret.scrollIntoView({block:'nearest',inline:'nearest'});
                }).observe(editor,{childList:true});
            }, [config.lesson,config.words]);
    let index = -1, elapsed = 0, stopped=false, previousWord=null, previousFrame=null;
    const evidence=[];
    async function recordBeat() {
      if (index<0 || evidence[index]) return;
      const record=await page.evaluate(()=>{
        const active=WIN.filter(id=>$(id).classList.contains('on'))
          .sort((a,b)=>Number($(b).style.zIndex)-Number($(a).style.zIndex))[0];
        return {window:active, caption: document.getElementById('say').textContent};
      });
      if (record.window==='br') {
        const host=await page.$('#page iframe');
        const preview=host && await host.contentFrame();
        if (preview) Object.assign(record,await preview.evaluate(()=>{
          const main=document.querySelector('main');
          return {viewport:innerWidth,overflow:document.documentElement.scrollWidth>innerWidth,
                  padding:main?getComputedStyle(main).paddingLeft:null};
        }));
      }
      evidence[index]=record;
    }
    for (;;) {
      const line = await input.next();
      if (line.done) break;
      const message=JSON.parse(line.value);
      if (message==='finish') {
        await recordBeat();
        process.stdout.write(JSON.stringify(evidence)+'\n');
        break;
      }
      if (!Array.isArray(message)) {
        process.stderr.write('pack_capture: unexpected message type ' + typeof message + ': ' + JSON.stringify(message).slice(0,200) + '\n');
        process.exit(1);
      }
      const [next,time,word,span=budgets[next]] = message;
      if (next !== index) {
        await recordBeat();
        await page.evaluate(([i,rate,words]) => {
          if(words)window.captureWords=words;
          for(const a of window.heldAnimations||[]) a.play();
          window.heldAnimations=[];
          window.captureRate=rate;
          window.lastReadingWord=null;
          window.finishedBeat=null;
          play(i).then(()=>{window.finishedBeat=i;}).catch(error=>{
            if(error!==0) window.captureFailure=String(error);
          });
        }, [next, Math.max(1,span-80)/budgets[next], config.wordTracks?.[config.beatTracks?.[next]]]);
        index = next;
        elapsed = 0;
        stopped=false;
        previousFrame=null;
      }
      if (stopped && previousFrame && previousWord===word) {
        process.stdout.write(previousFrame);
        continue;
      }
      if (!stopped) await page.clock.runFor(Math.max(1,time-elapsed));
      elapsed = time;
      const finished=await page.evaluate(i=>{
          if(window.captureFailure) throw Error(window.captureFailure);
          return window.finishedBeat===i;
      },next);
      if (!stopped && (time>=span || finished)) {
        await page.evaluate(()=>{
            ++run;
            $('wbs').pauseAnimations();
            window.heldAnimations=$('screen').getAnimations({subtree:true});
            for(const a of window.heldAnimations) a.pause();
        });
        stopped=true;
      }
      await page.evaluate(word => {
            if(window.lastReadingWord!==word){if(typeof markReading==='function'){markReading(captureWords[word]);}window.lastReadingWord=word;}
            const line = document.getElementById('say');
            line.replaceChildren();
            if (word < 0) return;
            const start = Math.floor(word / 6) * 6;
            captureWords.slice(start,start+6).forEach((text,i) => {
                const span = document.createElement('span');
                span.className = i+start===word ? 'w now' : 'w';
                span.style.opacity = '1';
                span.textContent = (text==='\u2014'?'':text.replace(/\u2014/g,', '))+' ';
                line.append(span);
            });
        },word);
      const frame = await page.screenshot({type:'jpeg',quality:88});
      previousWord=word;
      previousFrame=frame.toString('base64')+'\n';
      process.stdout.write(previousFrame);
    }
  } finally { await browser.close(); }
}
capture().catch(error => { console.error(error); process.exit(1); });

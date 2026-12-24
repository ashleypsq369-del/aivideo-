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

async function loadRuntime(page, url) {
  const pageErrors = [];
  page.on('pageerror', error => pageErrors.push(String(error)));
  await page.goto(url, {waitUntil: 'load'});
  try {
    await page.waitForFunction(() => typeof window.setL === 'function', null,
      {timeout: 15000});
  } catch (error) {
    const details = pageErrors.length ? ` Page errors: ${pageErrors.join(' | ')}` : '';
    throw new Error(`Capture runtime did not expose setL at ${page.url()}.${details}`);
  }
}

async function capture() {
  const input = createInterface({input:process.stdin})[Symbol.asyncIterator]();
  const config = JSON.parse((await input.next()).value);
  // Older saved plans shortened objective rows while retaining the full spoken line.
  const objectiveSteps = config.lesson.scenes.flatMap(beat => beat.s || [])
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
    await loadRuntime(page, config.url);
    await page.clock.pauseAt(new Date('2025-01-01T00:01:00Z'));
    // Rehearse the player's own actions without waiting. This includes typing,
    // page changes and countdowns, whose lengths depend on the lesson data.
    const rehearsal = await browser.newPage({viewport:{width:1280,height:720}});
    await rehearsal.route(/^https?:/, route => route.abort());
    await loadRuntime(rehearsal, config.url);
    const timings = await rehearsal.evaluate(async ([lesson,wordTracks,beatTracks,fallbackWords]) => {
        ++run;
        setL(lesson);
        const durations=[];
    const speechMs = text => {
        const words = String(text || '').replace(/<[^>]+>/g, ' ')
          .trim().split(/\s+/).filter(Boolean).length;
        return words ? Math.max(1500, Math.ceil(words / 2.6 * 1000) + 300) : 0;
    };
        const tokens=value=>{
          const raw=typeof value==='string'?value:(value&&value.word)||'';
          return String(raw).replace(/<[^>]*>/g,' ')
            .replace(/&amp;/gi,' and ').replace(/&nbsp;/gi,' ')
            .replace(/&lt;/gi,' less ').replace(/&gt;/gi,' greater ')
            .replace(/(?:&#x27;|&#39;|&apos;)/gi,"'")
            .replace(/&quot;/gi,' ')
            .normalize('NFKD').toLocaleLowerCase().match(/[\p{L}\p{N}]+/gu)||[];
        };
        const locate=(track,phrase,from)=>{
          for(let size=Math.min(8,phrase.length);size>=Math.min(3,phrase.length);size--){
            for(let i=Math.max(0,from);i<=track.length-size;i++){
              let match=true;
              for(let j=0;j<size;j++)if(track[i+j]!==phrase[j]){match=false;break;}
              if(match)return i;
            }
          }
          return -1;
        };
        const firstStep = L.scenes[0] && L.scenes[0].s && L.scenes[0].s[0];
        if(firstStep&&firstStep.win){show(firstStep.win);}
        else if(firstStep&&firstStep.hero){var e=$('hero');e.innerHTML=firstStep.hero.h;e.className='on '+firstStep.hero.c;}
        for (let beatIndex=0;beatIndex<L.scenes.length;beatIndex++) {
            const beat=L.scenes[beatIndex];
            const h=mk(run);
            let ms=0;
            h.sl=async delay=>{ms+=delay;};
            const actions=[];
            let spokenMs=0;
            const trackIndex=beatTracks&&beatTracks[beatIndex];
            const sourceTrack=(wordTracks&&wordTracks[trackIndex])||fallbackWords||[];
        const trackEntries=sourceTrack.flatMap((entry,wordIndex)=>
          tokens(entry).map(token=>({token,wordIndex})));
        const trackWords=trackEntries.map(entry=>entry.token);
            const phraseTokens=beat.s.map(action=>tokens(action.say));
            const totalPhraseWords=phraseTokens.reduce((sum,list)=>sum+list.length,0);
            let cursor=0,cumulativeWords=0;
            for (let actionIndex=0;actionIndex<beat.s.length;actionIndex++) {
                const action=beat.s[actionIndex];
                const before = ms;
                await step(h,{...action,say:''});
                const visualMs=Math.max(1,ms-before);
                const voiceMs=speechMs(action.say);
                const targetMs=Math.max(visualMs,voiceMs);
                const phrase=phraseTokens[actionIndex];
                const estimated=trackWords.length&&totalPhraseWords
                  ? Math.round(cumulativeWords/totalPhraseWords*trackWords.length) : 0;
                const found=trackWords.length?locate(trackWords,phrase,cursor):-1;
                const startToken=trackWords.length
                  ? Math.max(cursor,Math.min(trackWords.length-1,found>=0?found:estimated)) : 0;
                const startWord=trackEntries[startToken]?.wordIndex??0;
                const endToken=trackWords.length
                  ? Math.min(trackWords.length-1,startToken+Math.max(0,phrase.length-1)) : startToken;
                const endWord=trackEntries[endToken]?.wordIndex??startWord;
                actions.push({visualMs,targetMs,startWord,endWord});
                spokenMs+=voiceMs;
                cumulativeWords+=phrase.length;
                if(phrase.length)cursor=Math.max(cursor,startToken+Math.min(6,phrase.length));
                // Reserve the longer of the visual work and its spoken line.
                // Keep a duration estimate for malformed or missing tracks.
                ms=before+targetMs;
            }
            durations.push({totalMs:Math.max(1,ms),spokenMs,actions});
        }
        return durations;
    }, [config.lesson,config.wordTracks,config.beatTracks,config.words]);
    await rehearsal.close();
    await page.evaluate(([lesson,words]) => {
                ++run;
                setL(lesson);
                const captureTheme=String(lesson.theme||'auto');
                document.documentElement.dataset.theme=captureTheme;
                if(captureTheme==='light' && !document.getElementById('capture-theme')){
                    const themeStyle=document.createElement('style');
                    themeStyle.id='capture-theme';
                    themeStyle.textContent=`
                        #screen{background:radial-gradient(circle at 12% 18%,#b9e6f6,transparent 38%),
                          radial-gradient(circle at 88% 85%,#c8def2,transparent 45%),
                          linear-gradient(135deg,#eaf5fb,#dbeaf6 55%,#cde4f1)!important}
                        .cap{background:rgba(255,255,255,.93)!important;color:#162235!important;
                          border-top:2px solid rgba(20,50,80,.15)!important}
                        #say{color:#162235!important}
                    `;
                    document.head.appendChild(themeStyle);
                }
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
                const helpers=mk;
                window.mk=id=>{
                    const h=helpers(id);
                    h.sl=ms=>new Promise((resolve,reject)=>setTimeout(
                        ()=>id===run?resolve():reject(0),ms*window.captureRate));
                    return h;
                };
                const originalStep=window.step;
                window.captureActionStartWords=[];
                window.captureActionEndWords=[];
                window.captureActionStartWord=-1;
                window.captureActionEndWord=-1;
                window.captureStepIndex=0;
                window.captureWord=-1;
                window.captureWordWaiters=[];
                window.captureTimeMs=0;
                window.captureBeatSpanMs=0;
                window.captureTimeWaiters=[];
                window.captureKeepLastVisual=false;
                window.captureLastVisual=null;
                window.setCaptureWord=function(word){
                    window.captureWord=Number(word);
                    const remaining=[];
                    for(const waiter of window.captureWordWaiters){
                        if(window.captureWord>=waiter.word)waiter.resolve();
                        else remaining.push(waiter);
                    }
                    window.captureWordWaiters=remaining;
                };
                window.waitForCaptureWord=function(word){
                    const target=Number(word);
                    if(!Number.isFinite(target)||target<=window.captureWord)return Promise.resolve();
                    return new Promise(resolve=>window.captureWordWaiters.push({word:target,resolve}));
                };
                window.setCaptureTime=function(ms){
                    window.captureTimeMs=Math.max(window.captureTimeMs,Number(ms)||0);
                    const remaining=[];
                    for(const waiter of window.captureTimeWaiters){
                        if(window.captureTimeMs>=waiter.ms)waiter.resolve();
                        else remaining.push(waiter);
                    }
                    window.captureTimeWaiters=remaining;
                };
                window.waitForCaptureTime=function(ms){
                    const target=Number(ms);
                    if(!Number.isFinite(target)||target<=window.captureTimeMs)return Promise.resolve();
                    return new Promise(resolve=>window.captureTimeWaiters.push({ms:target,resolve}));
                };
                window.step=async function(h,s){
                    const actionIndex=window.captureStepIndex++;
                    const startWord=window.captureActionStartWords[actionIndex];
                    const endWord=window.captureActionEndWords[actionIndex];
                    const nextStartWord=window.captureActionStartWords[actionIndex+1];
                    window.captureActionStartWord=Number.isFinite(Number(startWord))?Number(startWord):-1;
                    window.captureActionEndWord=Number.isFinite(Number(endWord))?Number(endWord):window.captureActionStartWord;
                    await window.waitForCaptureWord(startWord);
                    window.captureRate=1;
                    const boundary=(Number.isFinite(Number(nextStartWord))&&Number(nextStartWord)>=0&&
                        Array.isArray(window.captureWords)&&window.captureWords.length)
                        ?window.waitForCaptureWord(nextStartWord)
                        :window.waitForCaptureTime(window.captureBeatSpanMs);
                    const originalDelay=h.sl;
                    if(typeof originalDelay==='function'){
                        h.sl=ms=>Promise.race([originalDelay(ms),boundary]);
                    }
                    // Narration comes from the recorded voice track. Keep the
                    // authored words available for pacing, but do not speak
                    // them a second time in the browser capture.
                    let result;
                    try{
                        result=await originalStep(h,{...s,captureSay:s.say,say:'',w:300});
                    }finally{
                        if(typeof originalDelay==='function')h.sl=originalDelay;
                    }
                    // Keep this design on screen until the next design's first
                    // narrated word. The last design holds to the scene end.
                    await boundary;
                    for(const animation of $('screen').getAnimations({subtree:true})){
                        try{animation.pause()}catch(error){}
                    }
                    return result;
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
      const [next,time,word,span=timings[next]?.totalMs] = message;
      const keepVisual=Boolean(message[4]);
      if (next !== index) {
        await recordBeat();
        const timing=timings[next]||{};
        const actionStarts=(timing.actions||[]).map(action=>action.startWord);
        const actionEnds=(timing.actions||[]).map(action=>action.endWord);
        await page.evaluate(([i,starts,ends,words,spanMs,keep]) => {
          if(words)window.captureWords=words;
          window.captureKeepLastVisual=!!keep;
          if(!keep){
            window.captureLastVisual=null;
            const held=document.querySelector('[data-capture-held-visual]');
            if(held)held.remove();
          }
          // The previous beat is complete. Discard its paused animations;
          // resuming them here let an outgoing design run beneath the next one.
          window.heldAnimations=[];
          window.setCaptureWord(Number.MAX_SAFE_INTEGER);
          window.captureWord=-1;
          window.captureWordWaiters=[];
          window.captureTimeMs=0;
          // Set this design beat's actual audio window before play() starts.
          // The estimate from the authored words can differ from the audio
          // schedule; using the frame's span keeps the final design aligned
          // to its real narration handoff.
          window.captureBeatSpanMs=Math.max(0,Number(spanMs)||0);
          window.captureTimeWaiters=[];
          window.captureActionStartWords=starts;
          window.captureActionEndWords=ends;
          window.captureActionStartWord=-1;
          window.captureActionEndWord=-1;
          window.captureStepIndex=0;
          window.captureRate=1;
          window.lastReadingWord=null;
          window.finishedBeat=null;
          play(i).then(()=>{window.finishedBeat=i;}).catch(error=>{
            if(error!==0) window.captureFailure=String(error);
          });
        }, [next, actionStarts, actionEnds, config.wordTracks?.[config.beatTracks?.[next]], span, keepVisual]);
        index = next;
        elapsed = 0;
        stopped=false;
        previousFrame=null;
      }
      if (stopped && previousFrame && previousWord===word) {
        process.stdout.write(previousFrame);
        continue;
      }
      const beatSpan=Number.isFinite(Number(span))?Math.max(0,Number(span)):Number(timings[next]?.totalMs||0);
      const frameTime=beatSpan>0?Math.min(Number(time)||0,beatSpan):(Number(time)||0);
      if (!stopped) await page.clock.runFor(Math.max(1,frameTime-elapsed));
      elapsed = frameTime;
      // Some authored/template beats clear the outgoing window before their
      // first visible action has started. Hold the last rendered design over
      // that gap within this source scene; the sampler clears it at the next
      // source-scene boundary so visuals never bleed between lessons.
      await page.evaluate(([keep,now])=>{
        const screen=document.getElementById('screen');
        if(!screen)return;
        const held=screen.querySelector(':scope > [data-capture-held-visual]');
        const visible=node=>node&&node.isConnected&&getComputedStyle(node).display!=='none'
          &&getComputedStyle(node).visibility!=='hidden';
        const windows=(window.WIN||[]).map(id=>document.getElementById(id))
          .filter(node=>node&&node.classList.contains('on')&&visible(node))
          .sort((a,b)=>Number(b.style.zIndex||0)-Number(a.style.zIndex||0));
        const rootEntry=['lp','hero','intro','dz'].map(id=>({id,node:document.getElementById(id)}))
          .find(({id,node})=>node&&node.classList.contains('on')&&visible(node)&&
            (id!=='hero'||node.innerHTML.trim()));
        const root=rootEntry&&rootEntry.node;
        const active=root||windows[0]||null;
        if(active){
          if(held)held.remove();
          const previous=window.captureLastVisual;
          if(!previous||previous.sourceId!==active.id||now-previous.at>=450){
            const clone=active.cloneNode(true);
            const originals=[active,...active.querySelectorAll('*')];
            const copies=[clone,...clone.querySelectorAll('*')];
            originals.forEach((source,index)=>{
              const copy=copies[index];if(!copy)return;
              const style=getComputedStyle(source);
              copy.style.animation='none';copy.style.transition='none';
              copy.style.opacity=style.opacity;copy.style.visibility=style.visibility;
              if(style.transform!=='none')copy.style.transform=style.transform;
            });
            window.captureLastVisual={node:clone,sourceId:active.id,at:now};
          }
        }else if(keep&&window.captureLastVisual?.node&&!held){
          const overlay=document.createElement('div');
          overlay.dataset.captureHeldVisual='true';
          overlay.style.cssText='position:absolute;inset:0;z-index:2147483000;overflow:hidden;pointer-events:none';
          overlay.appendChild(window.captureLastVisual.node.cloneNode(true));
          screen.appendChild(overlay);
        }
      },[keepVisual,frameTime]);
      await page.evaluate(()=>{
          if(window.captureFailure) throw Error(window.captureFailure);
      });
      // The visual sequence may resolve before the recorded narration ends.
      // Only the audio beat boundary ends this scene's clock.
      if (!stopped && frameTime>=beatSpan) {
        await page.evaluate(()=>{
            ++run;
            window.heldAnimations=$('screen').getAnimations({subtree:true});
            for(const a of window.heldAnimations) a.pause();
        });
        stopped=true;
      }
      await page.evaluate(([word,time,span]) => {
            window.captureBeatSpanMs=Math.max(0,Number(span)||0);
            if(typeof window.setCaptureTime==='function') window.setCaptureTime(time);
            if(typeof window.setCaptureWord==='function') window.setCaptureWord(word);
            if(window.lastReadingWord!==word){
                // Older runtimes exposed markReading globally.  The active
                // modular runtime renders the caption itself, so treat that
                // helper as optional and let the capture overlay below be
                // the portable fallback.
                if(typeof window.markReading==='function' && window.captureWords){
                    window.markReading(window.captureWords[word]);
                }
                window.lastReadingWord=word;
            }
            const line = document.getElementById('say');
            line.replaceChildren();
            if (word < 0) return;
            const start = Math.floor(word / 6) * 6;
            (window.captureWords||[]).slice(start,start+6).forEach((entry,i) => {
                const text=typeof entry==='string'?entry:(entry&&entry.word)||'';
                const span = document.createElement('span');
                span.className = i+start===word ? 'w now' : 'w';
                span.style.opacity = '1';
                span.textContent = (text==='\u2014'?'':text.replace(/\u2014/g,', '))+' ';
                line.append(span);
            });
        },[word,frameTime,beatSpan]);
      // Keep the Chromium frame lossless. Text/code/SVG edges are otherwise
      // softened by JPEG before the final MP4 encoder sees them.
      const frame = await page.screenshot({type:'png'});
      previousWord=word;
      previousFrame=frame.toString('base64')+'\n';
      process.stdout.write(previousFrame);
    }
  } finally { await browser.close(); }
}
capture().catch(error => { console.error(error); process.exit(1); });

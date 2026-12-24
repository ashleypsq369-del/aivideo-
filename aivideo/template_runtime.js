// Deterministic playback for editable library scenes and video capture.
(() => {
  const screen = document.querySelector('#screen');
  const caption = document.querySelector('#engine-caption');
  let frame = 0, playing = false, position = 0, started = 0, playbackDuration = duration;
  const motions = new Map();
  for (const item of focusPlan) {
    if (!item.action || item.action === 'highlight') continue;
    for (const id of item.ids) {
      const el = document.getElementById(id);
      if (!el || motions.has(el)) continue;
      const css = getComputedStyle(el);
      motions.set(el, {style: el.style.cssText, opacity: Number(css.opacity),
        transform: css.transform === 'none' ? '' : css.transform,
        hidden: ['reveal','slide','fade','trace','transport'].includes(item.action)});
    }
  }
  function fit() {
    const scale = Math.min(innerWidth / 1280, Math.max(1, innerHeight - 110) / 720);
    screen.style.transform = `translate(-50%,-50%) scale(${scale})`;
  }
  function render(time) {
    position = Math.max(0, Math.min(playbackDuration, Number(time) || 0));
    const plannedTime = position * duration / playbackDuration;
    let current = null;
    for (const item of captionPlan) if (item.at <= plannedTime) current = item;
    caption.textContent = current ? current.text : '';
    document.querySelectorAll('.engine-focus').forEach(x => x.classList.remove('engine-focus'));
    for (const [el, base] of motions) {
      el.style.cssText = base.style;
      if (base.hidden) el.style.setProperty('visibility','hidden','important');
    }
    let focus = null;
    for (const item of focusPlan) {
      if (item.at > plannedTime) continue;
      if (!item.action || item.action === 'highlight') { focus = item; continue; }
      const progress = Math.min(1, (plannedTime-item.at)/Math.max(.001,Math.min(.55,duration-item.at)));
      for (const id of item.ids) {
        const el = document.getElementById(id);
        const base = motions.get(el);
        if (!base) continue;
        const set = (key,value) => el.style.setProperty(key,value,'important');
        if (item.action !== 'pulse') set('visibility',item.action === 'hide' ? 'hidden' : 'visible');
        if (item.action === 'contract' || item.action === 'transport') {
          const elapsed = position - item.at * playbackDuration / duration;
          const phase = (elapsed / 1.1 + (item.phase || 0)) % 1;
          if (item.action === 'contract') {
            const beat = Math.sin(Math.PI * Math.min(1,phase*2)) ** 2;
            set('transform-box','fill-box');
            set('transform-origin','center');
            set('transform','scale('+(1-.105*beat)+')');
          } else set('transform','translateX('+(492*phase)+'px)');
          continue;
        }
        if (progress >= 1) continue;
        if (item.action === 'fade') set('opacity',base.opacity*progress);
        if (item.action === 'slide') set('transform',`translateX(${32*(progress-1)}px) ${base.transform}`);
        if (item.action === 'pulse') set('filter',`brightness(${1+.6*Math.sin(Math.PI*progress)})`);
        if (item.action === 'trace' && el.getTotalLength) {
          const length = el.getTotalLength();
          set('stroke-dasharray',length);
          set('stroke-dashoffset',length*(1-progress));
        }
      }
    }
    if (focus) for (const id of focus.ids) document.getElementById(id)?.classList.add('engine-focus');
  }
  function pause() { playing = false; cancelAnimationFrame(frame); }
  function seek(seconds) { pause(); render(seconds); return position; }
  function tick(now) {
    if (!playing) return;
    render((now - started) / 1000);
    if (position < playbackDuration) frame = requestAnimationFrame(tick);
    else pause();
  }
  function play(actualDuration) {
    pause();
    playbackDuration = Math.max(.1, Number(actualDuration) || duration);
    render(0); playing = true; started = performance.now();
    frame = requestAnimationFrame(tick);
  }
  function load(id) {
    if (id && id !== sceneIdentity) return false;
    pause(); playbackDuration = duration; render(0); return true;
  }
  window.engine = {load, play, pause, seek, scenes: () => [{id: sceneIdentity}],
    getState: () => ({playing, position, duration: playbackDuration})};
  addEventListener('resize', fit);
  fit(); load();
  if (!window.__AIVIDEO_CAPTURE__) play();
})();

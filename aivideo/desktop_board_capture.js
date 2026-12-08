let captureSteps, captureWords, cardKind, activeStep = -1;
const stage = document.getElementById("screen");
const subtitle = document.createElement("div");
window.setup = (steps, words, role) => {
  captureSteps = steps;
  captureWords = words;
  cardKind = ({guided_practice:"task", misconception:"dbg", recap:"sum",
               worked_example:"how", hook:"ex"})[role] || "def";
  document.body.replaceChildren(stage);
  stage.style.transform = "scale(" + innerWidth / 1280 + ")";
  stage.append(subtitle);
  subtitle.style.cssText = "position:absolute;bottom:12px;left:50%;transform:translateX(-50%);z-index:99;background:#101820;color:white;padding:7px 18px;border-radius:8px;font:bold 24px Segoe UI, sans-serif;white-space:nowrap";
  $("cur").style.transition = "none";
  show("lb");
};
window.drawFrame = ([index, progress, word]) => {
  const step = captureSteps[index];
  if (index !== activeStep) {
    mk(run).card({k:cardKind,t:esc(step.heading),r:step.values.map(v=>esc(String(v)))});
    activeStep = index;
  }
  const rows = Array.from($("cb").children);
  const selected = Math.min(rows.length-1, Math.floor(progress * rows.length));
  rows.forEach((row,i) => {
    row.style.transition = "none";
    row.classList.toggle("on", i <= selected);
  });
  const target = rows[selected];
  if (target) {
    target.scrollIntoView({block:"nearest"});
    const rect = target.getBoundingClientRect(), zoom = innerWidth / 1280;
    const travel = Math.min(1,progress * rows.length * 4);
    $("cur").style.transform = "translate("+(rect.left/zoom+18)+"px,"+(rect.top/zoom+20+30*(1-travel))+"px)";
  }
  subtitle.replaceChildren();
  subtitle.hidden = word < 0;
  if (word >= 0) {
    const first = Math.floor(word/6)*6;
    captureWords.slice(first,first+6).forEach((token,i)=>{
      const span=document.createElement("span");
      span.textContent=token+" ";
      if (first+i===word) span.style.color="#ffda61";
      subtitle.append(span);
    });
  }
};

"""Match visual actions to spoken phrases and keep silence out of the action clock."""
from bisect import bisect_left, bisect_right
import re


def _step_op(step):
    """Return the logical operation name for a step, supporting both
    old op: format and new win:/card:/run: format from desktop_lesson.py."""
    if "op" in step:
        return step["op"]
    # Map new format to logical op names
    if step.get("run"):    return "terminal"
    if step.get("code"):   return "open"
    if step.get("bd"):     return "template"
    if step.get("xw"):     return "tool"
    if step.get("vw"):     return "viewport"
    if step.get("pr"):     return "question"
    if step.get("qz"):     return "question"
    if step.get("card", {}).get("k") == "q": return "question"
    return "board"


def action_schedule(steps, words, duration):
    # Handle empty steps (intro-only scenes)
    if not steps:
        return [], "none"
    
    tokens = []
    for word in words:
        for part in re.findall(r"\w+", word["word"].casefold()):
            tokens.append((part, word["start"]))
    names = [name for name,_ in tokens]
    speech_end = min(duration,words[-1]["end"]) if words else duration
    weights = [max(1,len((s.get("say") or "").split())) for s in steps]
    total = sum(weights)
    starts = [0.]
    cursor = 0
    anchored = bool(tokens)
    for i, step in enumerate(steps[1:],1):
        target = re.findall(r"\w+",(step.get("say") or "").casefold())
        expected = speech_end * sum(weights[:i]) / total
        matches = []
        for size in range(min(6,len(target)),0,-1):
            if size < 2 and len(target)>1:
                break
            matches = [j for j in range(cursor,len(names)-size+1)
                       if tokens[j][1]>starts[-1] and names[j:j+size]==target[:size]]
            if matches:
                break
        if matches:
            j=min(matches,key=lambda j:abs(tokens[j][1]-expected))
            starts.append(tokens[j][1])
            cursor=j+size
        else:
            anchored=False
            starts.append(max(starts[-1],expected))
    # A term card is a teacher-led introduction, not a flash between designs.
    # Keep it visible long enough for the learner to hear the full name and
    # explanation even when word matching lands the next cue too early.
    for i, step in enumerate(steps[:-1]):
        if not step.get("term_intro"):
            continue
        minimum_next = min(speech_end, starts[i] + 2.8)
        if starts[i + 1] < minimum_next:
            shift = minimum_next - starts[i + 1]
            for j in range(i + 1, len(starts)):
                starts[j] = min(speech_end, starts[j] + shift)
    marks = [w["start"] for w in words]
    schedule=[]
    for i,step in enumerate(steps):
        boundary = starts[i+1] if i+1<len(steps) else speech_end
        last_word = bisect_left(marks,boundary)-1
        stop = boundary
        if last_word>=0 and words[last_word]["end"]>=starts[i]:
            stop=min(stop,words[last_word]["end"])
        op = _step_op(step)
        if op in {"question","predict"}:
            stop=boundary
        schedule.append(dict(operation=op, narration=(step.get("say") or ""),
                             start=starts[i],stop=max(starts[i],stop)))
    return schedule, "speech" if anchored else "estimated"


class ActionClock:
    def __init__(self,schedule,words,reduced_motion=False):
        self.schedule=schedule
        self.starts=[item["start"] for item in schedule]
        self.words=words
        self.word_starts=[w["start"] for w in words]
        self.reduced_motion=reduced_motion

    def sample(self,seconds):
        # Handle empty schedule (intro-only scenes)
        try:
            has_schedule = len(self.schedule) > 0
        except (TypeError, IndexError):
            has_schedule = False
        
        if not has_schedule:
            word=bisect_right(self.word_starts,seconds)-1 if self.word_starts else -1
            if word>=0 and self.words and seconds>=self.words[word]["end"]:
                word=-1
            return [0,0,word,0]
        
        i=max(0,bisect_right(self.starts,seconds)-1)
        cue=self.schedule[i]
        span=max(1,round(1000*(cue["stop"]-cue["start"])))
        elapsed=span if self.reduced_motion else min(span,max(0,round(1000*(seconds-cue["start"]))))
        word=bisect_right(self.word_starts,seconds)-1
        if word>=0 and seconds>=self.words[word]["end"]:
            word=-1
        return [i,elapsed,word,span]

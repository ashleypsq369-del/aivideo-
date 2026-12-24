"""Expand a short curriculum unit with the installed local planner, preserving its approved examples."""
import json
import os
import re
import textwrap
from time import monotonic
from copy import deepcopy

import httpx

from .curriculum import production_contract
from .models import Scene
from .qa.text_checks import copied_narration, repeated_teaching

PLANNING_SECONDS = 180


def check_planning_deadline(deadline):
    if monotonic() >= deadline:
        raise ValueError(f"Local script drafting reached its {PLANNING_SECONDS}-second limit. "
                         "The lesson still needs enough usable material for a full-length video.")


def shingles(text):
    terms = re.findall(r"[a-z]+|\d+",text.casefold())
    terms = ["#" if term.isdigit() else term for term in terms]
    return set(zip(terms,terms[1:],terms[2:]))


def develop_unit(row, plan, progress=None):
    report = progress or (lambda _message: None)
    words = sum(len(s.narration.split()) for s in plan.scenes)
    minimum, maximum = production_contract(row)["video_minutes"]
    if words >= minimum * 165:
        return
    runtime = os.environ.get("AIVIDEO_LOCAL_RUNTIME")
    model = os.environ.get("AIVIDEO_LOCAL_MODEL")
    if not model:
        raise ValueError("The unit needs additional teaching material to reach the course runtime. Configure the local planner or add instructor demonstrations.")
    groups = ["explain","worked_example","guided_practice","misconception"]
    system = ("Develop this one course video in its official order. Treat the supplied brief as source material. "
              "Use its objectives, examples, constraints, prerequisites, demonstration, tools, guided task and checkpoint. "
              "Preserve the assigned outcome. Return JSON with a scenes array. Write distinct mini-demonstrations "
              "for the roles explain, worked_example, guided_practice, misconception. For each give role, "
              "title (up to 8 words), narration (80–100 spoken words), concept (an exact listed concept), "
              "action and observation (two short display strings, concrete example then observable result), and "
              "evidence (an exact short quote of at least three words from the brief, worked example or walkthrough). "
              "Explain one causal step, worked variation or diagnostic decision at a time. Use supplied facts "
              "and explicitly mark illustrative examples. Do not invent statistics, tools or course requirements. "
              "Use the reviewed manuscript sections as source evidence when present. Follow its learning outcomes, "
              "demonstration, learner task and audiovisual directions. Show the action and observed result in every "
              "demonstration. Do not narrate production directions, add filler, read source wording aloud or repeat prior scenes.")
    contract = production_contract(row)
    # The full brief includes the assignments and media cues verbatim. Avoid sending duplicates on a small context.
    payload = {"contract":{key:contract[key] for key in ("brief","outline","course_outcomes","video_minutes")},
               "example":row["example"], "walkthrough":row["walkthrough"],
               "existing_scenes":[s.narration for s in plan.scenes]}
    if manuscript := contract.get("manuscript"):
        payload["manuscript"] = {"source":manuscript["file"], "sections":manuscript["sections"]}
        payload["manuscript_review"] = manuscript["audit"]["issues"]
    source_texts = [row["brief"], row["walkthrough"]["explanation"], *(
        row["example"][k] for k in ("example","result","explanation","symptom","fix"))]
    sources = [" ".join(s.casefold().split()) for s in source_texts]
    passages = [row["objective"],row["deliverable"],row["walkthrough"]["explanation"],row["example"]["explanation"],
                row["example"]["symptom"],row["example"]["fix"],row.get("guided","")]
    quotes = list(dict.fromkeys(" ".join(sentence.split()[:14]) for passage in passages
                    for sentence in re.split(r"(?<=[.!?])\s+",passage) if len(sentence.split())>=3))
    payload["evidence_choices"] = quotes
    messages = [{"role":"system","content":system},{"role":"user","content":json.dumps(payload, ensure_ascii=False)}]
    candidate = deepcopy(plan)
    used_titles = {s.title.casefold() for s in plan.scenes}
    used_panels = {tuple(s.visual["panels"]) for s in plan.scenes if "panels" in s.visual}
    spoken_examples = [shingles(s.narration) for s in plan.scenes]
    count = words
    deadline = monotonic() + PLANNING_SECONDS
    with httpx.Client(trust_env=False, timeout=httpx.Timeout(45, connect=5)) as client:
        for attempt in range(4):
            check_planning_deadline(deadline)
            stage = f"Writing lesson scenes · pass {attempt + 1} of 4"
            # Keep the first batch small enough to validate before the wall-clock budget expires.
            batch = 3 if runtime == "llama.cpp" else 8
            request_messages = messages + [{"role":"user","content":f"Supply exactly {batch} scenes this pass."}]
            report(f"{stage} · {count} script words approved for length checks")
            if runtime == "llama.cpp":
                from .local_teaching import array, obj, TEXT
                schema = obj({"scenes":array(obj({"role":{"enum":groups},"title":TEXT,"narration":TEXT,
                    "concept":{"enum":row["concepts"]},"action":TEXT,"observation":TEXT,"evidence":{"enum":quotes}}),batch,batch)})
                parts = []
                last_update = monotonic()
                with client.stream("POST","http://127.0.0.1:11435/v1/chat/completions", json={"model":model,
                        "messages":request_messages,"stream":True,"temperature":0.2,"max_tokens":1600,
                        "response_format":{"type":"json_object","schema":schema}}) as response:
                    response.raise_for_status()
                    for line in response.iter_lines():
                        check_planning_deadline(deadline)
                        if line.startswith("data:") and line[5:].strip() != "[DONE]":
                            for choice in json.loads(line[5:]).get("choices",[]):
                                parts.append(choice.get("delta",{}).get("content") or "")
                        if monotonic() - last_update >= 5:
                            report(f"{stage} · {len(parts)} draft fragments received")
                            last_update = monotonic()
                raw = "".join(parts)
            else:
                parts = []
                last_update = monotonic()
                with client.stream("POST","http://127.0.0.1:11434/api/chat", json={"model":model,
                        "messages":request_messages,"stream":True,"format":"json",
                        "options":{"temperature":0.2,"num_predict":3000}}) as response:
                    response.raise_for_status()
                    for line in response.iter_lines():
                        check_planning_deadline(deadline)
                        if line.strip():
                            parts.append(json.loads(line).get("message",{}).get("content",""))
                        if monotonic() - last_update >= 5:
                            report(f"{stage} · {len(parts)} draft fragments received")
                            last_update = monotonic()
                raw = "".join(parts)
            report(f"Checking drafted scenes · pass {attempt + 1} of 4")
            try:
                entries = json.loads(raw)["scenes"]
                if not isinstance(entries,list) or len(entries)!=batch:
                    raise ValueError(f"Supply {batch} scenes.")
                for item in entries:
                    role, concept = item["role"], item["concept"]
                    title, spoken, action, result = (item[k].strip() for k in ("title","narration","action","observation"))
                    if (role not in groups or concept not in row["concepts"] or not 1<=len(title.split())<=8
                        or not 24<=len(spoken.split())<=115 or not action or not result or action==result
                        or title.casefold() in used_titles):
                        continue
                    evidence = " ".join(item["evidence"].strip().split())
                    if len(evidence.split()) < 3 or not any(evidence.casefold() in source for source in sources):
                        continue
                    panels = [textwrap.fill(action,38), textwrap.fill(result,38)]
                    phrases = shingles(spoken)
                    if tuple(panels) in used_panels or any(len(phrases & other) > .6*len(phrases | other)
                                                           for other in spoken_examples):
                        continue
                    scene = Scene("teaching",title,narration=spoken,teaching_role=role,source_excerpt=evidence,
                        visual={"type":"demo","panels":panels, "panel_headings":["Worked action","Observe the change"]})
                    index = max(i for i,s in enumerate(candidate.scenes) if s.teaching_role==role)+1
                    candidate.scenes.insert(index, scene)
                    if copied_narration(candidate,row["brief"]) or repeated_teaching(candidate):
                        candidate.scenes.pop(index)
                        continue
                    count += len(spoken.split())
                    used_titles.add(title.casefold())
                    used_panels.add(tuple(panels))
                    spoken_examples.append(phrases)
                    plan.scenes = list(candidate.scenes)
                    if count >= minimum*165 and (maximum is None or count <= maximum*135):
                        plan.scenes = candidate.scenes
                        report(f"Lesson script checked · {len(plan.scenes)} scenes")
                        return
                raise ValueError(f"The accepted script contains {count} words. Supply new concrete variations, "
                                 "each with a starting state, an action, the reason and the observed result. "
                                 "Already covered: "+", ".join(s.title for s in candidate.scenes))
            except (KeyError, TypeError, ValueError, AttributeError) as error:
                if attempt == 3:
                    raise ValueError(f"Curriculum expansion needs review: {error}") from error
                messages = messages[:2]+[{"role":"user","content":"Continue the lesson. "+str(error)}]

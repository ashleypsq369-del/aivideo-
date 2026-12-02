"""Audit each scene: show every sentence and what visual is currently shown."""
import re
from aivideo.manuscript_ingest import parse_manuscript
from aivideo.manuscript_scene_builder import build_full_scene_plan

pack = parse_manuscript(
    r"C:\Users\User\Downloads\boame"
    r"\Mayoba_CodeLaunch_130_Full_Lesson_Manuscripts_v1.0"
    r"\CL01_Web_Development_Foundations"
    r"\L001_How_the_Web_Works_VS_Code_Files_Terminal.docx"
)
plan = build_full_scene_plan(pack)

WPS = 2.6
print("SCENE-BY-SENTENCE AUDIT\n" + "="*80)
for i, s in enumerate(plan.scenes):
    sents = [x.strip() for x in re.split(r"(?<=[.!?])\s+", s.narration.strip()) if x.strip()]
    visual_type = s.visual.get("type", "?")
    frames = s.visual.get("_frames", [])
    frame_types = [f.get("type","?") for f in frames]
    
    print(f"\n[{i+1:2d}] {s.teaching_role:18s} | visual={visual_type} | frames={frame_types}")
    print(f"     Title: {s.title}")
    
    # For each sentence, what idea does it express?
    for j, sent in enumerate(sents):
        words = len(sent.split())
        # Detect the topic/idea in this sentence
        topics = []
        low = sent.lower()
        if any(w in low for w in ['browser','server','request','response','http','url']):
            topics.append('browser-server')
        if any(w in low for w in ['vs code','editor','sidebar','terminal panel','integrated']):
            topics.append('vscode')
        if any(w in low for w in ['folder','directory','mkdir','path','project folder']):
            topics.append('folders')
        if any(w in low for w in ['pwd','ls','working directory','list']):
            topics.append('pwd-ls')
        if any(w in low for w in ['touch','create','file','index.html','style.css','script.js']):
            topics.append('files')
        if any(w in low for w in ['predict','predict','what will','before you']):
            topics.append('predict')
        if any(w in low for w in ['debug','failure','symptom','fix','diagnose','error']):
            topics.append('debug')
        if any(w in low for w in ['deliverable','task','independent','attempt']):
            topics.append('task')
        if not topics:
            topics.append('general')
        
        # Is there a matching frame for this topic?
        matched = any(
            any(t in f.get("type","") or t in str(f.get("labels","")) 
                for t in topics)
            for f in frames
        )
        marker = "  " if matched else "??"
        print(f"  {marker} [{j+1}] ({words}w) [{','.join(topics)}] {sent[:85]}")
    
    # Find ideas with no matching visual
    all_topics = set()
    for sent in sents:
        low = sent.lower()
        if any(w in low for w in ['browser','server','request','response']):
            all_topics.add('browser-server')
        if any(w in low for w in ['vs code','editor','sidebar']):
            all_topics.add('vscode')
        if any(w in low for w in ['folder','directory','mkdir']):
            all_topics.add('folders')
        if any(w in low for w in ['pwd','ls','working directory']):
            all_topics.add('pwd-ls')
        if any(w in low for w in ['predict','what will']):
            all_topics.add('predict')
    
    if len(all_topics) > 1:
        print(f"  >>> MIXED IDEAS: {all_topics} — needs beat-matched visuals")

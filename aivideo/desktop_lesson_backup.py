"""Plan desktop actions from a lesson's worked example and observable result."""
import re

from .models import Scene, ScenePlan


def worked_desktop(row):
    case = row["example"]
    source = case["example"]
    walkthrough = row["walkthrough"]
    css = bool(re.search(r"@media\s*\(", source) and ".cards" in source)
    html = source.lstrip().startswith("<") and bool(re.search(r"<[a-z][^>]*>", source, re.I))
    filename = "style.css" if css else "index.html" if html else "Worked example.txt"
    title = row["title"]
    def step(op, say, **data):
        return dict(op=op, say=say, file=filename, **data)

    def scene(role, name, steps):
        narration = " ".join(item["say"] for item in steps)
        return Scene("teaching", name, narration=narration, teaching_role=role,
                     source_refs=[row["lesson_id"]], source_excerpt=case["explanation"],
                     visual={"type":"demo","panels":[source,case["result"]],
                             "layers":["desktop","project","teaching cues"],"desktop_steps":steps})

    def board(say, heading, values):
        return step("board", say, heading=heading, values=values)

    labels = walkthrough["labels"]
    intro = scene("hook",title,[step("open",walkthrough["scenario"]),
                board(walkthrough["explanation"], title, labels)])
    example = [step("type",case["explanation"],text=source),
               step("save","Save the example before checking the result.",initial=source)]
    if css:
        example.extend([step("viewport","Inspect the base layout on a narrow screen.",css=source,width=320),
                        step("viewport","Widen the preview. Watch where the second column appears.",css=source,width=960)])
    elif html:
        example.append(step("inspect", "Inspect the browser result. " + case["explanation"],
                            html=source, selector="body"))
    else:
        example.append(board("Compare the example with the expected result.", "Expected result",case["result"].splitlines()))
    defect = [board(case["symptom"], "Observe the symptom", [case["symptom"]])]
    verify = [board(case["fix"], "Verify the repair", [case["fix"],case["result"]])]
    if css:
        defect.append(step("viewport","The fixed width pushes content outside the phone viewport.",css=source+"\n.cards{width:800px}",width=320))
        boundary = re.search(r"min-width:\s*([\d.]+)(rem|px)",source)
        if boundary:
            px = round(float(boundary[1])*(16 if boundary[2]=="rem" else 1))
            verify.extend([step("viewport",f"Check one pixel below the breakpoint, at {px-1} pixels.",css=source,width=px-1),
                           step("viewport",f"Now check at {px} pixels. Compare the number of columns.",css=source,width=px)])
    return ScenePlan(title,[intro,scene("worked_example","Build the example",example),
            scene("misconception","Inspect the fault",defect),scene("guided_practice","Verify the change",verify),
            scene("recap","Try it in your project",[board(row["deliverable"],"Your project",[row["deliverable"]]),
                 board("Use the observed result to check your work.","Check your result",case["result"].splitlines())])],length="long")


def desktop_steps(scene):
    """Convert scene visual spec to desktop action steps for HTML engine.
    
    This function intelligently analyzes scene content and chooses the appropriate
    visual design based on:
    - Teaching role (hook, orientation, teaching, check, etc.)
    - Content type (command, code, definition, question, etc.)
    - Keywords and patterns in the text
    """
    
    # If already has desktop_steps, use them
    if scene.visual.get("desktop_steps"):
        return scene.visual["desktop_steps"]
    
    # SPECIAL: First scene with kind="title" should use intro design ONLY
    if scene.kind == "title":
        if not scene.visual.get("intro_slide"):
            # Add intro slide data for title scenes
            print(f"[desktop_steps] Adding intro slide for title scene: {scene.title}")
            scene.visual["intro_slide"] = {
                "type": "intro-course",
                "brand": "CODELAUNCH",
                "code": scene.visual.get("lesson_code", "L001"),
                "title": scene.title,
                "course": scene.visual.get("course_name", "Web Development"),
                "when": scene.visual.get("when", "Week 1 · Day 1"),
                "narration": scene.narration
            }
        # Return empty steps - intro will be prepended by pack_lesson
        print(f"[desktop_steps] Title scene using intro only, returning empty steps")
        return []
    
    visual = scene.visual
    concept_renderer = visual.get("concept_renderer", "")
    visual_type = visual.get("type", "")
    narration = scene.narration.lower()
    title_lower = scene.title.lower()
    
    # === INTELLIGENT DESIGN SELECTION === #
    
    # PRIORITY 0: Glossary / Definitions (must check FIRST before terminal!)
    if ("glossary:" in title_lower):
        
        print(f"[desktop_steps] Detected GLOSSARY TERM: {scene.title}")
        return [{
            "op": "board",
            "say": scene.narration,
            "heading": scene.title.replace("Glossary: ", ""),
            "values": _extract_definition_parts(scene.narration)
        }]
    
    # PRIORITY 1: Knowledge checks / Questions (before terminal!)
    if ("knowledge check:" in title_lower or 
        "check for understanding" in title_lower):
        
        print(f"[desktop_steps] Detected QUESTION/CHECK: {scene.title}")
        return [{
            "op": "board",
            "say": scene.narration,
            "heading": scene.title,
            "values": _extract_question_parts(scene.narration)
        }]
    
    # PRIORITY 2: Terminal commands (detect bash/cmd commands)
    if ("mkdir" in narration or "cd " in narration or "touch " in narration or 
        "pwd" in narration or "ls" in narration or "$ " in narration or
        "command:" in title_lower or visual_type == "terminal"):
        
        print(f"[desktop_steps] Detected TERMINAL COMMAND: {scene.title}")
        return _generate_terminal_steps(scene)
    
    # PRIORITY 3: Question patterns in narration
    if (scene.teaching_role == "misconception" or
        "what does" in narration[:50] or
        "what would" in narration[:50] or "why is" in narration[:50]):
        
        print(f"[desktop_steps] Detected QUESTION/CHECK: {scene.title}")
        return [{
            "op": "board",
            "say": scene.narration,
            "heading": scene.title,
            "values": _extract_question_parts(scene.narration)
        }]
    
    # PRIORITY 4: Diagrams/flows (browser-server, workflows, architecture)
    if (concept_renderer and ("flow" in concept_renderer or "diagram" in concept_renderer) or
        "browser" in narration and "server" in narration and "request" in narration or
        "cycle" in narration or "workflow" in title_lower):
        
        print(f"[desktop_steps] Detected DIAGRAM/FLOW: {scene.title}")
        diagram_type = detect_diagram_type(concept_renderer or "browser-server", scene)
        return [{
            "op": "diagram",
            "say": scene.narration,
            "heading": visual.get("concept_name", scene.title),
            "diagram": diagram_type
        }]
    
    # PRIORITY 5: VS Code / Code Editor
    if ("vs code" in narration or "code editor" in narration or 
        "edit" in narration and "file" in narration or
        visual_type == "editor"):
        
        print(f"[desktop_steps] Detected CODE EDITOR: {scene.title}")
        # For now, show a diagram about VS Code interface
        # In future, could show actual VS Code screenshot
        return [{
            "op": "board",
            "say": scene.narration,
            "heading": scene.title,
            "values": ["VS Code = Code editor + file sidebar + terminal", 
                      "Edit files and run commands side by side"]
        }]
    
    # PRIORITY 4: Knowledge checks / Questions
    if (scene.teaching_role == "misconception" or
        "knowledge check:" in title_lower or "what does" in narration[:50] or
        "what would" in narration[:50] or "why is" in narration[:50] or
        "check for understanding" in title_lower):
        
        print(f"[desktop_steps] Detected QUESTION/CHECK: {scene.title}")
        return [{
            "op": "board",
            "say": scene.narration,
            "heading": scene.title,
            "values": _extract_question_parts(scene.narration)
        }]
    
    # PRIORITY 5: Glossary / Definitions
    if ("glossary:" in title_lower or 
        ": " in scene.title and scene.narration.startswith(scene.title.split(":")[0])):
        
        print(f"[desktop_steps] Detected GLOSSARY TERM: {scene.title}")
        return [{
            "op": "board",
            "say": scene.narration,
            "heading": scene.title.replace("Glossary: ", ""),
            "values": _extract_definition_parts(scene.narration)
        }]
    
    # PRIORITY 6: Debugging steps
    if (scene.teaching_role == "misconception" or "debugging" in title_lower or
        "debug" in narration[:100] or "failure" in narration[:100] or
        "inspect evidence" in narration or "fix and verify" in narration):
        
        print(f"[desktop_steps] Detected DEBUGGING: {scene.title}")
        return [{
            "op": "board",
            "say": scene.narration,
            "heading": scene.title,
            "values": _extract_debug_steps(scene.narration)
        }]
    
    # PRIORITY 7: Guided practice / Tasks
    if (scene.teaching_role == "guided_practice" or
        "step " in title_lower or "task" in title_lower or
        "attempt" in narration[:100] or "practice" in title_lower):
        
        print(f"[desktop_steps] Detected TASK/PRACTICE: {scene.title}")
        return [{
            "op": "board",
            "say": scene.narration,
            "heading": scene.title,
            "values": _extract_task_steps(scene.narration)
        }]
    
    # PRIORITY 8: Learning outcomes / Orientation
    if (scene.teaching_role == "orientation" or "lesson overview" in title_lower or
        "learning outcomes" in narration or "by the end" in narration or
        "today we" in narration[:50]):
        
        print(f"[desktop_steps] Detected OUTCOMES/ORIENTATION: {scene.title}")
        return [{
            "op": "board",
            "say": scene.narration,
            "heading": scene.title,
            "values": _extract_outcomes(scene.narration)
        }]
    
    # DEFAULT: Lesson board with teaching content
    print(f"[desktop_steps] Default LESSON BOARD: {scene.title}")
    
    # Check if scene has multiple frames with beat_phrases
    frames = scene.visual.get("_frames", [])
    
    if len(frames) > 1:
        # Multi-frame scene: split narration by finding beat_phrase positions
        narration = scene.narration
        steps = []
        
        for i, frame in enumerate(frames):
            beat_phrases = frame.get("beat_phrases", [])
            labels = frame.get("labels", [])
            
            # Find this frame's narration segment
            if beat_phrases and beat_phrases[0]:
                # Try to find exact match first, then fallback to partial match
                phrase_start = beat_phrases[0].strip()
                start_pos = narration.find(phrase_start)
                
                # If exact phrase not found, try first 50 chars (increased from 25)
                if start_pos < 0 and len(phrase_start) > 50:
                    phrase_start = phrase_start[:50]
                    start_pos = narration.find(phrase_start)
                
                if start_pos >= 0:
                    # Find where next frame starts (or use end of narration)
                    end_pos = len(narration)
                    if i + 1 < len(frames):
                        next_beats = frames[i + 1].get("beat_phrases", [])
                        if next_beats and next_beats[0]:
                            next_phrase = next_beats[0].strip()
                            next_pos = narration.find(next_phrase, start_pos + 10)
                            # If exact not found, try first 50 chars
                            if next_pos < 0 and len(next_phrase) > 50:
                                next_phrase = next_phrase[:50]
                                next_pos = narration.find(next_phrase, start_pos + 10)
                            if next_pos > start_pos:
                                end_pos = next_pos
                    
                    # Extract this frame's narration
                    say_text = narration[start_pos:end_pos].strip()
                else:
                    # Fallback: use the full narration for this frame
                    say_text = narration.strip()
            else:
                # No beat phrases: use full narration
                say_text = narration.strip()
            
            # Use labels if available for this frame
            values = labels or scene.visual.get("labels", [])[:10]  # Increased from 5 to 10
            if not values:
                # Use full say_text, not truncated
                values = [say_text]
            
            steps.append(dict(
                op="board",
                say=say_text,
                heading=scene.title,
                values=values,
                file="Lesson notes.txt"
            ))
        return steps
    
    # Single-frame scene: show all content at once
    values = scene.visual.get("panels") or scene.visual.get("labels") or scene.bullets
    if not values:
        # Use full narration, not truncated
        values = [scene.narration]
    
    return [dict(op="board", say=scene.narration, heading=scene.title, values=values,
                 file="Lesson notes.txt")]


def detect_diagram_type(concept_renderer, scene):
    """Detect diagram type from concept_renderer string."""
    renderer_lower = concept_renderer.lower()
    visual = scene.visual
    
    # Browser/server flow
    if "browser" in renderer_lower and "server" in renderer_lower:
        return ["net", 150, ["Browser", "Server"], "#1F5FBF"]
    
    # Flowchart
    if "flow" in renderer_lower:
        steps = visual.get("beat_phrases", ["Step 1", "Step 2", "Step 3"])[:5]
        return ["f", 190, steps, "#1F5FBF"]
    
    # Tree/hierarchy
    if "tree" in renderer_lower or "hierarchy" in renderer_lower:
        return ["tr", 300, 40, {"n": "root", "c": [{"n": "child"}]}, "#0F766E"]
    
    # Box model
    if "box" in renderer_lower and "model" in renderer_lower:
        return ["bm", 195, 24, ["Margin", "Border", "Padding", "Content"]]
    
    # Default: simple flowchart
    return ["f", 190, ["Start", "Process", "End"], "#1F5FBF"]


def parse_terminal_commands(code_text, shell="bash"):
    """Parse terminal commands from code text."""
    commands = []
    lines = code_text.strip().split('\n')
    
    for line in lines:
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        
        # Simple command parsing
        commands.append({
            "cmd": line,
            "output": []
        })
    
    return commands


def get_editor_filename(language):
    """Get appropriate filename for language."""
    extensions = {
        "python": "main.py",
        "javascript": "script.js",
        "typescript": "app.ts",
        "html": "index.html",
        "css": "style.css",
        "bash": "script.sh",
        "json": "data.json"
    }
    return extensions.get(language, "file.txt")



# === HELPER FUNCTIONS FOR INTELLIGENT DESIGN SELECTION === #

def _generate_terminal_steps(scene):
    """Generate terminal command steps from scene narration."""
    narration = scene.narration
    steps = []
    
    # Try to extract command from title or narration
    command = None
    if "Command:" in scene.title:
        command = scene.title.split("Command:")[1].strip()
    elif "mkdir" in narration:
        # Extract mkdir command
        import re
        match = re.search(r'mkdir\s+[\w-]+', narration)
        if match:
            command = match.group(0)
    elif "cd " in narration:
        match = re.search(r'cd\s+[\w-]+', narration)
        if match:
            command = match.group(0)
    elif "touch" in narration:
        match = re.search(r'touch\s+[\w\s.-]+', narration)
        if match:
            command = match.group(0)
    elif "pwd" in narration:
        command = "pwd"
    elif "ls" in narration:
        command = "ls"
    
    if command:
        # Extract expected output
        output = []
        if "Expected output:" in narration:
            output_text = narration.split("Expected output:")[1].split(".")[0].strip()
            if "no output" in output_text.lower() or "success is silent" in narration:
                output = []
            else:
                output = [output_text]
        
        return [{
            "op": "terminal",
            "say": narration,
            "heading": scene.title,
            "shell": "bash",
            "command": command,
            "output": output
        }]
    
    # Fallback: board with command explanation
    return [{
        "op": "board",
        "say": narration,
        "heading": scene.title,
        "values": [narration[:200]]
    }]


def _extract_question_parts(narration):
    """Extract question and options from narration."""
    lines = narration.split(". ")
    # Keep question and first few sentences
    return lines[:3] if len(lines) > 3 else [narration[:300]]


def _extract_definition_parts(narration):
    """Extract term definition from narration."""
    # Split by common patterns
    if ": " in narration:
        parts = narration.split(": ", 1)
        if len(parts) == 2:
            # Split definition into chunks
            definition = parts[1]
            sentences = definition.split(". ")
            return sentences[:4]  # First 4 sentences
    
    return [narration[:200]]


def _extract_debug_steps(narration):
    """Extract debugging steps from narration."""
    steps = []
    
    # Look for step indicators
    if "1." in narration or "First" in narration:
        # Try to split by numbers or keywords
        for keyword in ["Show", "Inspect", "Make", "Fix", "Verify", "Re-test"]:
            if keyword in narration:
                start = narration.find(keyword)
                end = narration.find(".", start)
                if end > start:
                    steps.append(narration[start:end+1])
    
    if not steps:
        # Fallback: split by sentences
        sentences = narration.split(". ")
        steps = sentences[:5]
    
    return steps[:5]  # Max 5 steps


def _extract_task_steps(narration):
    """Extract task steps from narration."""
    steps = []
    
    # Look for step patterns
    if "Step " in narration:
        import re
        step_pattern = re.compile(r'Step \d+:([^.]+\.)')
        matches = step_pattern.findall(narration)
        if matches:
            return matches[:5]
    
    # Look for action verbs
    for verb in ["Open", "Implement", "Run", "Extend", "Explain", "Attempt", "Complete"]:
        if verb in narration:
            start = narration.find(verb)
            end = narration.find(".", start)
            if end > start and end - start < 200:
                steps.append(narration[start:end+1])
    
    if not steps:
        # Fallback
        sentences = narration.split(". ")
        steps = sentences[:4]
    
    return steps[:5]


def _extract_outcomes(narration):
    """Extract learning outcomes from narration."""
    outcomes = []
    
    # Look for outcome indicators
    keywords = ["Explain", "Use", "Connect", "Demonstrate", "Complete", "Diagnose"]
    
    for keyword in keywords:
        if keyword in narration:
            start = narration.find(keyword)
            end = narration.find(".", start)
            if end > start and end - start < 200:
                outcome = narration[start:end+1]
                if outcome not in outcomes:
                    outcomes.append(outcome)
    
    # If no outcomes found, split by periods
    if not outcomes:
        sentences = narration.split(". ")
        outcomes = [s + "." for s in sentences[:5] if len(s) > 20]
    
    return outcomes[:5]  # Max 5 outcomes

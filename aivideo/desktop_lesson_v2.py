"""Desktop step generator that respects the planned visual design.

This module translates scene visual plans into desktop UI animation steps.
It RESPECTS the visual type, concept_renderer, and assets that were already
planned by the lesson planner, rather than trying to detect and override.
"""
import re
from html import escape


def desktop_steps(scene):
    """Generate desktop UI steps by translating the visual plan.
    
    This function respects the visual design that was already planned:
    - Checks scene.visual.type for the intended design
    - Uses concept_renderer for diagrams
    - Extracts code/terminal commands from scene.visual.code
    - Builds appropriate UI steps for each visual type
    
    Args:
        scene: Scene object with title, narration, visual, kind, teaching_role
    
    Returns:
        list: Desktop animation steps (may be empty for intro-only scenes)
    """
    # If already has desktop_steps, use them
    if scene.visual.get("desktop_steps"):
        return scene.visual["desktop_steps"]
    
    # Title scenes (intro animations only)
    if scene.kind == "title":
        return _handle_title_scene(scene)
    
    # Get visual plan
    visual = scene.visual
    visual_type = visual.get("type", "board")
    concept_renderer = visual.get("concept_renderer", "")
    
    # Route to appropriate handler
    if concept_renderer:
        return _handle_diagram(scene, concept_renderer)
    elif visual_type == "terminal" and visual.get("code"):
        return _handle_terminal(scene)
    elif visual_type == "recall" or scene.teaching_role == "check":
        return _handle_question(scene)
    elif visual_type == "sequence" or "lesson overview" in scene.title.lower():
        return _handle_learning_outcomes(scene)
    elif visual_type in ("board", "card"):
        return _handle_lesson_board(scene)
    else:
        # Default: lesson board
        return _handle_lesson_board(scene)


def _handle_title_scene(scene):
    """Handle title scenes with intro animations."""
    if not scene.visual.get("intro_slide"):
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
    print(f"[desktop_steps] Title scene using intro only, returning empty steps")
    return []


def _handle_diagram(scene, concept_renderer):
    """Handle diagram/flowchart visualizations."""
    print(f"[desktop_steps] Using DIAGRAM: {concept_renderer}")
    
    # Extract diagram type from concept_renderer
    # e.g., "vr_flow_diagram_browser/server_mental_model" -> "browser-server"
    if "browser" in concept_renderer and "server" in concept_renderer:
        diagram_type = "browser-server"
        labels = [
            "Browser",
            "HTTP Request",
            "Server",
            "HTTP Response"
        ]
    elif "flow" in concept_renderer:
        diagram_type = "flowchart"
        labels = scene.visual.get("labels", [scene.title])
    else:
        diagram_type = "concept"
        labels = [scene.title]
    
    return [{
        "op": "diagram",
        "say": scene.narration,
        "heading": scene.visual.get("concept_name", scene.title),
        "diagram_type": diagram_type,
        "labels": labels[:6]  # Max 6 labels
    }]


def _handle_terminal(scene):
    """Handle terminal command demonstrations."""
    print(f"[desktop_steps] Using TERMINAL: {scene.title}")
    
    code = scene.visual.get("code", "")
    if not code:
        # Fallback: try to extract commands from narration
        code = _extract_commands_from_narration(scene.narration)
    
    if not code:
        # No commands found, use lesson board instead
        return _handle_lesson_board(scene)
    
    # Split commands into individual steps
    commands = [line.strip() for line in code.split("\n") if line.strip() and not line.strip().startswith("#")]
    
    if not commands:
        return _handle_lesson_board(scene)
    
    # Determine terminal type
    terminal_type = scene.visual.get("language", "bash")
    if terminal_type in ("sh", "bash", "shell"):
        term = "bash"
    elif terminal_type in ("powershell", "ps1"):
        term = "ps"
    elif terminal_type in ("cmd", "bat"):
        term = "cmd"
    elif terminal_type in ("python", "py"):
        term = "py"
    else:
        term = "bash"
    
    steps = []
    
    # Initial terminal setup
    words = scene.narration.split()
    words_per_command = max(5, len(words) // max(1, len(commands)))
    
    for i, cmd in enumerate(commands[:8]):  # Max 8 commands
        # Calculate narration for this command
        start_word = i * words_per_command
        end_word = min(start_word + words_per_command, len(words))
        cmd_narration = " ".join(words[start_word:end_word])
        
        if not cmd_narration:
            cmd_narration = f"Run {cmd}"
        
        # Predict output
        output = _predict_command_output(cmd, term)
        
        steps.append({
            "op": "run",
            "say": cmd_narration,
            "terminal": term,
            "command": cmd,
            "output": output
        })
    
    return steps


def _handle_question(scene):
    """Handle knowledge check/recall questions."""
    print(f"[desktop_steps] Using QUESTION CARD: {scene.title}")
    
    # Extract question and answer options
    question = scene.visual.get("question") or scene.title
    options = scene.visual.get("options", [])
    
    if not options:
        # Try to extract from narration
        parts = scene.narration.split(".")
        question = parts[0] if parts else scene.narration
        options = [p.strip() for p in parts[1:4] if p.strip()]
    
    return [{
        "op": "question",
        "say": scene.narration,
        "heading": question,
        "options": options[:4],  # Max 4 options
        "answer_index": scene.visual.get("answer_index", 0)
    }]


def _handle_learning_outcomes(scene):
    """Handle lesson overview / learning outcomes."""
    print(f"[desktop_steps] Using LEARNING OUTCOMES: {scene.title}")
    
    # Extract bullet points from narration
    sentences = [s.strip() for s in scene.narration.split(".") if s.strip()]
    outcomes = sentences[:5]  # Max 5 outcomes
    
    return [{
        "op": "board",
        "say": scene.narration,
        "heading": "By the end of this lesson",
        "values": outcomes
    }]


def _handle_lesson_board(scene):
    """Handle default lesson board with text content."""
    print(f"[desktop_steps] Using LESSON BOARD: {scene.title}")
    
    # Extract key points from narration
    sentences = [s.strip() + "." for s in scene.narration.split(".") if s.strip()]
    
    # Group into chunks (max 150 chars per row)
    rows = []
    current = ""
    for sent in sentences:
        if len(current) + len(sent) < 150:
            current += " " + sent if current else sent
        else:
            if current:
                rows.append(current.strip())
            current = sent
    
    if current:
        rows.append(current.strip())
    
    return [{
        "op": "board",
        "say": scene.narration,
        "heading": scene.title,
        "values": rows[:6]  # Max 6 rows
    }]


# === HELPER FUNCTIONS === #

def _extract_commands_from_narration(narration):
    """Try to extract terminal commands from narration text."""
    commands = []
    
    # Look for common command patterns
    patterns = [
        r'`([^`]+)`',  # Inline code
        r'run\s+(\w+\s+[^\s.]+)',  # "run mkdir site"
        r'type\s+([^\s.]+(?:\s+[^\s.]+)?)',  # "type pwd"
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, narration, re.IGNORECASE)
        commands.extend(matches)
    
    return "\n".join(commands) if commands else ""


def _predict_command_output(cmd, terminal_type):
    """Predict terminal output for common commands."""
    cmd_lower = cmd.lower().strip()
    
    if cmd_lower == "pwd":
        if terminal_type == "bash":
            return ["/home/learner/codelaunch-site"]
        elif terminal_type == "ps":
            return ["C:\\Users\\Learner\\codelaunch-site"]
        else:
            return ["C:\\Users\\Learner\\codelaunch-site"]
    
    elif cmd_lower == "ls" or cmd_lower == "dir":
        return ["index.html", "style.css", "script.js"]
    
    elif cmd_lower.startswith("mkdir"):
        return []  # No output for mkdir
    
    elif cmd_lower.startswith("cd"):
        return []  # No output for cd
    
    elif cmd_lower.startswith("touch"):
        return []  # No output for touch
    
    elif cmd_lower.startswith("echo"):
        # Extract the echo text
        match = re.search(r'echo\s+["\']?([^"\']+)["\']?', cmd, re.IGNORECASE)
        if match:
            return [match.group(1)]
        return []
    
    else:
        return []  # Unknown command, no output


def detect_diagram_type(concept_renderer, scene):
    """Determine which diagram template to use."""
    renderer_lower = concept_renderer.lower()
    
    if "browser" in renderer_lower and "server" in renderer_lower:
        return "browser-server"
    elif "flow" in renderer_lower:
        return "flowchart"
    elif "cycle" in renderer_lower:
        return "cycle"
    elif "tree" in renderer_lower:
        return "tree"
    elif "array" in renderer_lower:
        return "array"
    elif "graph" in renderer_lower:
        return "graph"
    else:
        return "concept"

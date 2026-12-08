"""Bridge between aivideo scene_plan and Remotion React components."""
import json
from pathlib import Path
from typing import Dict, List, Any

def scene_to_remotion_props(scene: Dict) -> Dict[str, Any]:
    """Convert aivideo scene to Remotion component props.
    
    Args:
        scene: Scene dict from scene_plan.json
        
    Returns:
        Dict with 'component', 'props', 'durationInFrames'
    """
    visual_type = scene.get('visual', {}).get('type', 'board')
    teaching_role = scene.get('teaching_role', '')
    narration = scene.get('narration', '')
    visual = scene.get('visual', {})
    concept_renderer = visual.get('concept_renderer', '')
    
    # Estimate duration from narration (2.6 words per second)
    duration_seconds = max(3, len(narration.split()) / 2.6)
    duration_frames = int(duration_seconds * 30)
    
    # PRIORITY 1: Check for concept_renderer (diagrams, flows)
    if concept_renderer and ('flow' in concept_renderer or 'diagram' in concept_renderer):
        concept_name = visual.get('concept_name', scene.get('title', ''))
        diagram_type = detect_diagram_type(concept_name, visual)
        
        return {
            'component': 'Whiteboard',
            'props': {
                'diagramType': diagram_type,
                'data': extract_diagram_data(visual),
                'title': concept_name
            },
            'durationInFrames': duration_frames
        }
    
    # PRIORITY 2: Map scene visual types to Remotion components
    if visual_type == 'terminal':
        return {
            'component': 'Terminal',
            'props': {
                'commands': parse_terminal_commands(visual),
                'shell': visual.get('language', 'bash')
            },
            'durationInFrames': duration_frames
        }
    
    elif visual_type == 'editor':
        return {
            'component': 'CodeEditor',
            'props': {
                'filename': get_filename(visual.get('language', 'javascript')),
                'code': visual.get('code', ''),
                'language': visual.get('language', 'javascript')
            },
            'durationInFrames': duration_frames
        }
    
    elif visual_type == 'browser' or visual.get('html_workshop'):
        return {
            'component': 'Browser',
            'props': {
                'url': 'file:///index.html',
                'title': scene.get('title', 'Web Page'),
                'htmlContent': visual.get('html', '')
            },
            'durationInFrames': duration_frames
        }
    
    elif visual_type == 'devtools':
        return {
            'component': 'DevTools',
            'props': {
                'tab': visual.get('tab', 'console'),
                'lines': visual.get('lines', [narration])
            },
            'durationInFrames': duration_frames
        }
    
    elif visual_type == 'whiteboard' or teaching_role == 'diagram':
        # Detect diagram type from visual or concept name
        concept_name = visual.get('concept_name', scene.get('title', ''))
        diagram_type = detect_diagram_type(concept_name, visual)
        
        return {
            'component': 'Whiteboard',
            'props': {
                'diagramType': diagram_type,
                'data': extract_diagram_data(visual),
                'title': scene.get('title', 'Diagram')
            },
            'durationInFrames': duration_frames
        }
    
    elif visual_type == 'recall':
        labels = visual.get('labels', [narration])
        return {
            'component': 'LessonBoard',
            'props': {
                'title': scene.get('title', 'Question'),
                'rows': labels if isinstance(labels, list) else [labels],
                'cardType': 'q',
                'pauseAt': visual.get('answer_fraction', 0.5)
            },
            'durationInFrames': duration_frames
        }
    
    elif teaching_role == 'explain':
        # Concept explanation - use definition card or diagram
        definition = visual.get('definition', '')
        concept_renderer = visual.get('concept_renderer', '')
        
        # If it's a flow/diagram concept, use Whiteboard
        if 'flow' in concept_renderer or 'diagram' in concept_renderer:
            return {
                'component': 'Whiteboard',
                'props': {
                    'diagramType': 'flowchart',
                    'data': {'steps': extract_steps_from_definition(definition)},
                    'title': scene.get('title', 'Concept')
                },
                'durationInFrames': duration_frames
            }
        
        rows = split_into_rows(definition or narration)
        return {
            'component': 'LessonBoard',
            'props': {
                'title': scene.get('title', 'Concept'),
                'rows': rows,
                'cardType': 'def'
            },
            'durationInFrames': duration_frames
        }
    
    elif teaching_role == 'recap':
        return {
            'component': 'LessonBoard',
            'props': {
                'title': scene.get('title', 'Summary'),
                'rows': split_into_rows(narration),
                'cardType': 'sum'
            },
            'durationInFrames': duration_frames
        }
    
    elif teaching_role in ('guided_practice', 'misconception'):
        return {
            'component': 'LessonBoard',
            'props': {
                'title': scene.get('title', 'Task'),
                'rows': split_into_rows(narration),
                'cardType': 'task'
            },
            'durationInFrames': duration_frames
        }
    
    else:
        # Default: lesson board with text
        return {
            'component': 'LessonBoard',
            'props': {
                'title': scene.get('title', 'Lesson'),
                'rows': split_into_rows(narration),
                'cardType': 'def'
            },
            'durationInFrames': duration_frames
        }

def detect_diagram_type(concept_name: str, visual: Dict) -> str:
    """Detect appropriate diagram type from concept name."""
    name_lower = concept_name.lower()
    
    if 'flow' in name_lower or 'process' in name_lower or 'step' in name_lower:
        return 'flowchart'
    elif 'tree' in name_lower or 'hierarchy' in name_lower or 'dom' in name_lower:
        return 'tree'
    elif 'array' in name_lower or 'list' in name_lower:
        return 'array'
    elif 'chart' in name_lower or 'graph' in name_lower:
        return 'barchart'
    elif 'box' in name_lower or 'model' in name_lower or 'margin' in name_lower:
        return 'boxmodel'
    else:
        return 'flowchart'  # default

def extract_diagram_data(visual: Dict) -> Dict:
    """Extract data for diagram from visual spec."""
    # Use definition text split into logical steps
    definition = visual.get('definition', '')
    beat_phrases = visual.get('beat_phrases', [])
    labels = visual.get('labels', [])
    
    # For browser/server: extract key steps from definition
    if definition:
        # Split sentences as steps
        steps = [s.strip() for s in definition.split('. ') if s.strip()][:5]
        return {'steps': steps}
    
    # Fallback to beat_phrases or labels
    if beat_phrases:
        return {'steps': beat_phrases[:5]}
    
    if labels:
        return {'steps': labels[:5]}
    
    # Last resort
    return {'steps': ['Step 1', 'Step 2', 'Step 3']}

def extract_steps_from_definition(definition: str) -> List[str]:
    """Extract sequential steps from definition text."""
    import re
    # Look for numbered steps or sentences
    steps = re.split(r'(?:\d+\.\s+|\.\s+)', definition)
    steps = [s.strip() for s in steps if s.strip()]
    return steps[:5]  # Max 5 steps

def parse_terminal_commands(visual: Dict) -> List[Dict]:
    """Extract terminal commands from visual.code field."""
    code = visual.get('code', '')
    if not code:
        return []
    
    lines = code.strip().split('\n')
    commands = []
    
    for line in lines:
        line = line.strip()
        if line and not line.startswith('#'):
            commands.append({
                'cmd': line,
                'output': []  # TODO: Extract expected output if available
            })
    
    return commands

def get_filename(language: str) -> str:
    """Get appropriate filename for language."""
    return {
        'javascript': 'script.js',
        'python': 'main.py',
        'html': 'index.html',
        'css': 'style.css',
        'bash': 'terminal.sh',
        'typescript': 'index.ts'
    }.get(language.lower(), 'code.txt')

def split_into_rows(text: str, max_chars: int = 80) -> List[str]:
    """Split text into rows suitable for card display."""
    if not text:
        return ['']
    
    # Split by sentences
    import re
    sentences = re.split(r'(?<=[.!?])\s+', text)
    
    rows = []
    for sentence in sentences:
        if len(sentence) <= max_chars:
            rows.append(sentence)
        else:
            # Split long sentences into chunks
            words = sentence.split()
            current = []
            current_len = 0
            
            for word in words:
                if current_len + len(word) + 1 <= max_chars:
                    current.append(word)
                    current_len += len(word) + 1
                else:
                    if current:
                        rows.append(' '.join(current))
                    current = [word]
                    current_len = len(word)
            
            if current:
                rows.append(' '.join(current))
    
    return rows[:5]  # Max 5 rows per card

def build_remotion_input(scene_plan_path: str, output_path: str) -> Dict:
    """Convert scene_plan.json to Remotion input format.
    
    Args:
        scene_plan_path: Path to scene_plan.json
        output_path: Path to write Remotion props JSON
        
    Returns:
        Dict of Remotion composition props
    """
    with open(scene_plan_path, 'r', encoding='utf-8') as f:
        plan = json.load(f)
    
    remotion_scenes = []
    
    for i, scene in enumerate(plan['scenes']):
        scene_data = scene_to_remotion_props(scene)
        
        remotion_scenes.append({
            'id': f'scene_{i:02d}',
            'component': scene_data['component'],
            'durationInFrames': scene_data['durationInFrames'],
            'props': scene_data['props']
        })
    
    # Calculate total duration
    total_frames = sum(s['durationInFrames'] for s in remotion_scenes)
    
    output_data = {
        'fps': 30,
        'width': 1280,
        'height': 720,
        'durationInFrames': total_frames,
        'scenes': remotion_scenes
    }
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2)
    
    print(f"✓ Generated Remotion props: {len(remotion_scenes)} scenes, {total_frames} frames ({total_frames/30:.1f}s)")
    
    return output_data

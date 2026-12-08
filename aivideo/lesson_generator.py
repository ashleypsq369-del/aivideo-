"""
Lesson Generator for lesson_studio.html
Generates JSON scenes that animate in the template
"""

from typing import List, Dict, Any, Optional


class LessonGenerator:
    """Generate animated lesson scenes"""
    
    # Card types with colors
    CARD_TYPES = {
        'def': 'DEFINITION',
        'ex': 'EXAMPLE', 
        'demo': 'DEMO',
        'how': 'INSTRUCTIONS',
        'sum': 'SUMMARY',
        'fm': 'FORMULA',
        'tb': 'TABLE',
        'cmp': 'COMPARE',
        'q': 'CHECK',
        'dbg': 'DEBUG RECORD',
        'task': 'TASK',
        'hook': 'HOOK',
        'out': 'LEARNING OUTCOMES',
        'dw': 'DEBUG WORKFLOW',
        'gp': 'GUIDED PRACTICE',
        'rec': 'RECAP'
    }
    
    def card_scene(self, card_type: str, title: str, rows: List[str], 
                   narration: str, show: Any = 'all') -> Dict:
        """Create a card scene"""
        return {
            'n': title[:50],
            's': [{
                'win': 'lb',
                'card': {'k': card_type, 't': title, 'r': rows},
                'say': narration,
                'show': show
            }]
        }
    
    def terminal_scene(self, term_type: str, commands: List[tuple], 
                      narration: str) -> Dict:
        """Create terminal scene
        term_type: cmd, ps, bash, py
        commands: [(command, [output_lines]), ...]
        """
        return {
            'n': f'Terminal: {term_type}',
            's': [{
                'win': 'tm',
                'tm': term_type,
                'say': narration,
                'run': commands
            }]
        }
    
    def code_scene(self, filename: str, code_lines: List[str], 
                   narration: str) -> Dict:
        """Create code editor scene"""
        return {
            'n': f'Code: {filename}',
            's': [{
                'win': 'vs',
                'code': {'f': filename, 'l': code_lines},
                'say': narration
            }]
        }
    
    def whiteboard_scene(self, title: str, diagrams: List[List], 
                        narration: str) -> Dict:
        """Create whiteboard scene with diagrams
        diagrams: [['net', 150, ['Browser','Server'], '#1F5FBF'], ...]
        """
        return {
            'n': title,
            's': [{
                'win': 'wb',
                'clr': title,
                'say': narration,
                'bd': diagrams
            }]
        }
    
    def browser_scene(self, url: str, page_title: str, html: str, 
                     narration: str) -> Dict:
        """Create browser scene"""
        return {
            'n': f'Browser: {page_title}',
            's': [{
                'win': 'br',
                'br': {'u': url, 'ti': page_title, 'h': html},
                'say': narration
            }]
        }
    
    def build_lesson(self, lesson_id: str, title: str, 
                    scenes: List[Dict]) -> Dict:
        """Build complete lesson JSON"""
        return {
            'k': f'{lesson_id.upper()} · {len(scenes)} SCENES',
            'title': title,
            'scenes': scenes
        }


def generate_l001():
    """Generate L001: How the Web Works"""
    gen = LessonGenerator()
    scenes = []
    
    # Scene 1: Overview
    scenes.append(gen.card_scene(
        'hook', 
        'Week 1, day 1: How the Web Works',
        [
            'Every website starts as a folder of files.',
            '**Deliverable:** a project folder with index.html and style.css',
            '```my-site/\n  index.html\n  style.css'
        ],
        'Week 1, day 1. How the Web Works. By the end you will have your first project folder with HTML and CSS files.'
    ))
    
    # Scene 2: Learning outcomes
    scenes.append(gen.card_scene(
        'out',
        'By the end you can',
        [
            'Explain how a browser gets a page',
            'Create files from the terminal',
            'Use pwd and ls to check where you are'
        ],
        'By the end you can explain how a browser gets a page, create files from the terminal, and use pwd and ls to check where you are.'
    ))
    
    # Scene 3: Browser-Server diagram
    scenes.append(gen.whiteboard_scene(
        'How the web works',
        [['net', 150, ['Browser', 'DNS', 'Server'], '#1F5FBF']],
        'The browser sends a request to the server. The server sends back HTML, CSS and JavaScript. The browser renders the page.'
    ))
    
    # Scene 4: Terminal intro
    scenes.append(gen.card_scene(
        'def',
        'Terminal',
        [
            '**Definition:** a text interface for computer commands',
            '**In plain words:** type a command, press Enter, computer responds',
            '**Example:** pwd shows your current folder'
        ],
        'The terminal is a text interface. You type a command, press Enter, and the computer responds. P W D shows your current folder.'
    ))
    
    # Scene 5: pwd command
    scenes.append(gen.terminal_scene(
        'bash',
        [('pwd', ['/home/learner'])],
        'P W D stands for print working directory. It shows where you are right now.'
    ))
    
    # Scene 6: mkdir command
    scenes.append(gen.terminal_scene(
        'bash',
        [('mkdir my-project', []), ('ls', ['Desktop', 'Documents', 'my-project'])],
        'M K D I R makes a directory. Create a folder called my-project, then list it with L S.'
    ))
    
    # Scene 7: cd command
    scenes.append(gen.terminal_scene(
        'bash',
        [('cd my-project', []), ('pwd', ['/home/learner/my-project'])],
        'C D changes directory. Move into my-project, then confirm with P W D.'
    ))
    
    # Scene 8: touch command
    scenes.append(gen.terminal_scene(
        'bash',
        [
            ('touch index.html', []),
            ('touch style.css', []),
            ('ls', ['index.html', 'style.css'])
        ],
        'Touch creates files. Make index dot html and style dot css, then list them.'
    ))
    
    # Scene 9: Guided practice
    scenes.append(gen.card_scene(
        'gp',
        'Guided practice',
        [
            'Create a folder called practice',
            'Move into it with cd',
            'Create notes.txt with touch',
            'List files with ls'
        ],
        'Guided practice. Create a folder called practice. Move into it with C D. Create notes dot txt with touch. List files with L S.'
    ))
    
    # Scene 10: Code - HTML
    scenes.append(gen.code_scene(
        'index.html',
        [
            '<!DOCTYPE html>',
            '<html>',
            '<head>',
            '  <title>My Site</title>',
            '</head>',
            '<body>',
            '  <h1>Hello World</h1>',
            '</body>',
            '</html>'
        ],
        'Every HTML document starts with DOCTYPE, then html, head and body tags.'
    ))
    
    # Scene 11: Browser preview
    scenes.append(gen.browser_scene(
        'file:///C:/Users/Learner/my-project/index.html',
        'My Site',
        '<h1>Hello World</h1><p>This is my first page.</p>',
        'Open the HTML file in a browser to see it rendered as a web page.'
    ))
    
    # Scene 12: Debug workflow
    scenes.append(gen.card_scene(
        'dw',
        'Debug workflow',
        [
            'Failure|Terminal says command not found',
            'Evidence|The command was typed lss',
            'Fix|Type ls instead',
            'Retest|Run it again',
            '```!lss',
            '```+ls'
        ],
        'When you see command not found, check your spelling. The command was typed L S S. Fix it to L S, then run it again.'
    ))
    
    # Scene 13: Common mistakes
    scenes.append(gen.card_scene(
        'ex',
        'Common mistakes',
        [
            '**Mistake 1:** typing M K space D I R instead of mkdir',
            '**Mistake 2:** forgetting to cd into the folder first',
            '**Mistake 3:** misspelling filenames',
            '**Solution:** Read error messages carefully'
        ],
        'Common mistakes. Do not put spaces in command names. Remember to change directory first. Check your spelling. Read error messages.'
    ))
    
    # Scene 14: Check question
    scenes.append(gen.card_scene(
        'q',
        'What does pwd stand for?',
        [
            'Print word document',
            '*Print working directory',
            'Public web domain',
            'Python web directory'
        ],
        'Check your understanding. What does P W D stand for? Choose your answer.'
    ))
    
    # Scene 15: Recap
    scenes.append(gen.card_scene(
        'rec',
        'Recap',
        [
            'The browser asks, the server answers',
            '**mkdir** makes folders, **touch** makes files',
            '**pwd** shows location, **ls** lists files',
            '```+index.html  style.css'
        ],
        'Recap. The browser asks, the server answers. M K D I R makes folders, touch makes files. P W D shows location, L S lists files.'
    ))
    
    # Scene 16: Summary
    scenes.append(gen.card_scene(
        'sum',
        'What you learned today',
        [
            'The browser requests pages from a server',
            'The terminal runs text commands',
            'mkdir creates folders, cd changes directory',
            'touch creates files, ls lists contents',
            'Read error messages to debug'
        ],
        'What you learned today. The browser requests pages from a server. The terminal runs text commands. M K D I R creates folders, C D changes directory. Touch creates files, L S lists contents. Read error messages to debug.'
    ))
    
    # Scene 17: Task
    scenes.append(gen.card_scene(
        'task',
        'Your turn',
        [
            'Create a folder called portfolio',
            'Create index.html inside it',
            'Add a heading with your name',
            'Open it in a browser',
            'Take a screenshot'
        ],
        'Your turn. Create a folder called portfolio. Create index dot html inside it. Add a heading with your name. Open it in a browser. Take a screenshot.'
    ))
    
    return gen.build_lesson('L001', 'How the Web Works, VS Code, Files & Terminal', scenes)


if __name__ == '__main__':
    import json
    lesson = generate_l001()
    print(json.dumps(lesson, indent=2))

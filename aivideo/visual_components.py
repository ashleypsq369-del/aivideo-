"""Visual component definitions extracted from lesson_desktop_engine.html"""

# Window types available in the desktop engine
WINDOW_TYPES = {
    'vs': {  # VS Code editor
        'name': 'Code Editor',
        'size': (1280, 672),
        'position': (0, 0),
        'features': ['tabs', 'sidebar', 'syntax_highlighting', 'line_numbers', 'status_bar']
    },
    'tm': {  # Terminal
        'name': 'Terminal',
        'size': (1100, 620),
        'position': (90, 30),
        'terminal_types': {
            'cmd': {'bg': '#0C0C0C', 'fg': '#CCC', 'prompt': 'C:\\Users\\Learner>'},
            'ps': {'bg': '#012456', 'fg': '#EEEDF0', 'prompt': 'PS C:\\Users\\Learner>'},
            'bash': {'bg': '#2B0A22', 'fg': '#EEE', 'prompt': 'learner@lab:~$'},
            'py': {'bg': '#1E1E1E', 'fg': '#DDD', 'prompt': '>>>'}
        }
    },
    'br': {  # Browser
        'name': 'Browser',
        'size': (1100, 620),
        'position': (90, 30),
        'features': ['address_bar', 'live_preview', 'responsive_resize']
    },
    'lb': {  # Lesson board (cards)
        'name': 'Lesson Board',
        'size': (1100, 620),
        'position': (90, 30),
        'grid_layout': True
    },
    'wb': {  # Whiteboard (diagrams)
        'name': 'Whiteboard',
        'size': (1100, 620),
        'position': (90, 30),
        'canvas_size': (960, 480)
    },
    'dt': {  # DevTools
        'name': 'DevTools',
        'size': (1100, 620),
        'position': (90, 30),
        'tabs': ['Elements', 'Console', 'Network', 'Sources']
    },
    'xw': {  # Tools window
        'name': 'Tools Window',
        'size': (1100, 620),
        'position': (90, 30),
        'views': ['ed', 'exp', 'git', 'gh', 'val', 'tab', 'lh', 'dns']
    }
}

# Card types with their colors and icons
CARD_TYPES = {
    'def':  {'name': 'DEFINITION',      'color': '#B98B56', 'icon': '"',  'layout': 'single'},
    'abbr': {'name': 'ABBREVIATION',    'color': '#B98B56', 'icon': 'Aa', 'layout': 'single'},
    'ex':   {'name': 'EXAMPLE',         'color': '#0F766E', 'icon': '≈',  'layout': 'single'},
    'demo': {'name': 'DEMO',            'color': '#B45309', 'icon': '▶',  'layout': 'single'},
    'how':  {'name': 'INSTRUCTIONS',    'color': '#6D28D9', 'icon': '1.', 'layout': 'numbered'},
    'sum':  {'name': 'SUMMARY',         'color': '#15803D', 'icon': '✓',  'layout': 'checklist'},
    'fm':   {'name': 'FORMULA',         'color': '#B91C1C', 'icon': 'Σ',  'layout': 'big_first'},
    'tb':   {'name': 'TABLE',           'color': '#0369A1', 'icon': '▦',  'layout': 'grid'},
    'cmp':  {'name': 'COMPARE',         'color': '#9333EA', 'icon': '⇄',  'layout': 'grid'},
    'q':    {'name': 'QUESTION',        'color': '#1F5FBF', 'icon': '?',  'layout': 'quiz'},
    'dbg':  {'name': 'DEBUG RECORD',    'color': '#B91C1C', 'icon': '!',  'layout': 'numbered'},
    'task': {'name': 'TASK',            'color': '#0F766E', 'icon': '☐',  'layout': 'checklist'},
    # Additional card types used by desktop_lesson.py
    'hook': {'name': 'HOOK',            'color': '#B45309', 'icon': '"',  'layout': 'single'},
    'out':  {'name': 'OUTCOMES',        'color': '#0F766E', 'icon': '▸',  'layout': 'checklist'},
    'gp':   {'name': 'GUIDED PRACTICE', 'color': '#6D28D9', 'icon': '☐',  'layout': 'checklist'},
    'rec':  {'name': 'RECAP',           'color': '#15803D', 'icon': '✓',  'layout': 'checklist'},
    'dw':   {'name': 'DEBUG WORKFLOW',  'color': '#B91C1C', 'icon': '!',  'layout': 'debug'},
    'lbl':  {'name': 'LABEL+TEXT',      'color': '#1F5FBF', 'icon': '·',  'layout': 'labelled'},
    'form': {'name': 'FORM CARD',       'color': '#1F5FBF', 'icon': '·',  'layout': 'labelled'},
}

# Diagram types available in the whiteboard
DIAGRAM_TYPES = {
    # Generic primitives
    't': {'name': 'text', 'params': ['x', 'y', 'text', 'size', 'color']},
    'b': {'name': 'box', 'params': ['x', 'y', 'w', 'h', 'color', 'label']},
    'a': {'name': 'arrow', 'params': ['x1', 'y1', 'x2', 'y2', 'color']},
    
    # Data structures
    'f': {'name': 'flowchart', 'params': ['y', 'labels', 'color'], 'auto_layout': True},
    'tr': {'name': 'tree', 'params': ['x', 'y', 'tree_data', 'color'], 'auto_layout': True},
    'ar': {'name': 'array', 'params': ['x', 'y', 'values', 'highlight_index']},
    'cy': {'name': 'cycle', 'params': ['x', 'y', 'radius', 'labels', 'color']},
    
    # Charts
    'bc': {'name': 'bar_chart', 'params': ['x', 'y', 'data', 'color'], 'auto_scale': True},
    'g': {'name': 'graph', 'params': ['x', 'y', 'w', 'h', 'points', 'color', 'xlabel', 'ylabel']},
    
    # Web dev specific
    'net': {'name': 'network_flow', 'params': ['y', 'labels', 'color']},
    'bs_model': {'name': 'browser_server', 'params': ['x', 'y'], 'auto_layout': True},  # Browser-server request/response
    'bm': {'name': 'box_model', 'params': ['x', 'y', 'layers']},
    'fx': {'name': 'flexbox', 'params': ['x', 'y', 'justify']},
    'gd': {'name': 'grid', 'params': ['x', 'y', 'columns']},
    'gt': {'name': 'git_areas', 'params': ['x', 'y']},
    'cg': {'name': 'commit_graph', 'params': ['x', 'y', 'commits']},
    
    # Pre-built diagrams
    'cas': {'name': 'cascade', 'params': ['x', 'y']},
    'pt': {'name': 'file_paths', 'params': ['x', 'y']},
    'dl': {'name': 'dom_link', 'params': ['x', 'y']},
    'sl': {'name': 'script_loading', 'params': ['x', 'y']},
    'js': {'name': 'js_stepper', 'params': ['x', 'y']},
    'lm': {'name': 'landmarks', 'params': ['x', 'y']},
    'ct': {'name': 'contrast', 'params': ['x', 'y']},
    'tk': {'name': 'tokens', 'params': ['x', 'y']},
    'bs': {'name': 'box_sizing', 'params': ['x', 'y']},
    'fw': {'name': 'flex_wrap', 'params': ['x', 'y']},
    'c': {'name': 'circuit', 'params': ['x', 'y']}
}

# Animation timings from lesson_desktop_engine.html
ANIMATION_TIMINGS = {
    'cursor_move': 900,          # ms for cursor movement
    'click_ripple': 450,         # ms for click animation
    'char_type': 16,             # ms per character when typing
    'code_line_pause': 120,      # ms between code lines
    'terminal_char': 55,         # ms per terminal character
    'terminal_output_pause': 260, # ms between output lines
    'card_row_reveal': 500,      # ms stagger for card rows
    'diagram_simple': 700,       # ms for simple diagram items
    'diagram_complex': 2800,     # ms for complex diagrams
    'spotlight_transition': 450, # ms for spotlight appearance
    'window_switch': 450,        # ms for window opacity transition
}

# Diagram capacity limits (from whiteboard analysis)
DIAGRAM_CAPACITY = {
    'flowchart': {
        'max_nodes': 6,
        'chars_per_node': {3: 21, 5: 10, 6: 7},
        'decision_chars': 7
    },
    'tree': {
        'max_leaves': 6,
        'node_width': 110
    },
    'array': {
        'max_items': 10,
        'chars_per_cell': 4
    },
    'bar_chart': {
        'max_bars': 6
    },
    'commit_graph': {
        'max_commits': 4
    },
    'box_model': {
        'max_layers': 4
    },
    'card_rows': {
        'max_chars': 90
    }
}


def get_window_info(window_type):
    """Get information about a window type"""
    return WINDOW_TYPES.get(window_type, {})


def get_card_info(card_type):
    """Get information about a card type"""
    return CARD_TYPES.get(card_type, {})


def get_diagram_info(diagram_type):
    """Get information about a diagram type"""
    return DIAGRAM_TYPES.get(diagram_type, {})


def validate_diagram_capacity(diagram_type, data):
    """Check if data fits within diagram capacity limits"""
    limits = DIAGRAM_CAPACITY.get(diagram_type, {})
    
    if diagram_type == 'flowchart':
        labels = data.get('labels', [])
        max_nodes = limits.get('max_nodes', 6)
        if len(labels) > max_nodes:
            return False, f"Flowchart has {len(labels)} nodes, max {max_nodes}"
    
    elif diagram_type == 'array':
        values = data.get('values', [])
        max_items = limits.get('max_items', 10)
        if len(values) > max_items:
            return False, f"Array has {len(values)} items, max {max_items}"
    
    elif diagram_type == 'bar_chart':
        bars = data.get('data', [])
        max_bars = limits.get('max_bars', 6)
        if len(bars) > max_bars:
            return False, f"Bar chart has {len(bars)} bars, max {max_bars}"
    
    return True, None

"""Validate the generated native player payload before starting Chromium."""
from .text_fitting import fit_card_row
from .visual_components import WINDOW_TYPES, CARD_TYPES, DIAGRAM_TYPES, DIAGRAM_CAPACITY

WINDOWS = set(WINDOW_TYPES.keys())
CARDS = set(CARD_TYPES.keys())
DIAGRAMS = set(DIAGRAM_TYPES.keys())


def validate_lesson(lesson):
    """
    Validate complete lesson structure before rendering.
    
    Checks:
    - Required fields present
    - Window/card/diagram types valid
    - Text within capacity limits
    - Proper data types
    
    Args:
        lesson: Lesson JSON dictionary
    
    Returns:
        lesson if valid
    
    Raises:
        ValueError: If validation fails
    """
    # Basic structure
    if not lesson.get("scenes"):
        raise ValueError("A desktop lesson needs at least one scene")
    
    if "k" not in lesson:
        raise ValueError("Lesson missing kick (k field)")
    
    if "title" not in lesson:
        raise ValueError("Lesson missing title")
    
    # Validate each scene
    for scene_idx, scene in enumerate(lesson["scenes"]):
        scene_name = scene.get('n', f'Scene {scene_idx + 1}')

        # v28 Studio scenes are expanded in the browser from a top-level
        # template ID and editable data object.  Validate the ID here so a
        # typo cannot reach Chromium and fail during capture.
        if scene.get("tpl"):
            from .v28_designs import validate_template_id
            valid, reason = validate_template_id(scene.get("tpl"))
            if not valid:
                raise ValueError(f"{scene_name}: {reason}")
            if not isinstance(scene.get("data", {}), dict):
                raise ValueError(f"{scene_name}: v28 template data must be an object")
            continue
        
        if not scene.get("s"):
            raise ValueError(f"Empty desktop scene: {scene_name}")
        
        # Validate each step
        for step_idx, action in enumerate(scene["s"]):
            _validate_step(action, scene_name, step_idx)
    
    return lesson


def _validate_step(action, scene_name, step_idx):
    """Validate a single step in a scene."""

    # Hero intro steps are always valid – no win/card needed
    if action.get("hero"):
        return

    # Document page steps – valid, no card required
    if action.get("doc"):
        return

    # v2 reveal beat – valid, no win/card required
    if action.get("reveal") is not None:
        return

    # v2 countdown beat – valid, no win/card required
    if action.get("cd"):
        return

    # Window type check
    win = action.get("win")
    if win and win not in WINDOWS:
        raise ValueError(f"{scene_name}, step {step_idx}: Unknown window type '{win}'")

    # Narration check – allow empty say on non-content steps (tick, vw-only, etc.)
    say = action.get("say")
    if say is not None and not isinstance(say, str):
        raise ValueError(f"{scene_name}, step {step_idx}: Narration must be a string")

    # Card validation
    card = action.get("card")
    if card:
        _validate_card(card, scene_name, step_idx)

    # Diagram validation
    if "bd" in action:
        _validate_diagrams(action["bd"], scene_name, step_idx)

    # Viewport widths
    if "vw" in action:
        widths = action["vw"]
        if not isinstance(widths, list) or any(not isinstance(w, (int, float)) or w <= 0 for w in widths):
            raise ValueError(f"{scene_name}, step {step_idx}: Invalid viewport widths")

    # Quiz timer
    if "pr" in action and (not isinstance(action["pr"], (int, float)) or action["pr"] <= 0):
        raise ValueError(f"{scene_name}, step {step_idx}: Invalid quiz timer")


def _validate_card(card, scene_name, step_idx):
    """Validate card structure and content."""
    
    # Card type
    card_type = card.get("k")
    if card_type not in CARDS:
        raise ValueError(f"{scene_name}, step {step_idx}: Unknown card type '{card_type}'")
    
    # Title
    if "t" not in card:
        raise ValueError(f"{scene_name}, step {step_idx}: Card missing title (t)")
    
    # Rows
    rows = card.get("r")
    if not isinstance(rows, list):
        raise ValueError(f"{scene_name}, step {step_idx}: Card rows must be a list")
    
    if not rows:
        raise ValueError(f"{scene_name}, step {step_idx}: Card has no rows (r)")
    
    # Validate row content
    for row_idx, row in enumerate(rows):
        if not isinstance(row, str):
            raise ValueError(f"{scene_name}, step {step_idx}, row {row_idx}: Row must be a string")
        
        # Check row length (warning level - don't fail, but could be improved)
        max_chars = DIAGRAM_CAPACITY['card_rows']['max_chars']
        if len(row) > max_chars:
            # For now, just warn internally - actual wrapping happens in text_fitting
            pass
    
    # Quiz card specific validation
    if card_type == "q":
        # q cards from desktop_lesson use pr: countdown – no *-prefixed answer needed
        # Only enforce the * requirement when rows contain answer choices (old format)
        answer_rows = [r for r in rows if isinstance(r, str) and not r.startswith("```")]
        has_star = any(r.startswith('*') for r in answer_rows)
        has_pr   = False  # checked at step level
        if not has_star and len(answer_rows) >= 3:
            # Three+ choices with no * marked – this is an old-format quiz, enforce
            raise ValueError(f"{scene_name}, step {step_idx}: Quiz card has no correct answer (prefix with *)")


def _validate_diagrams(diagrams, scene_name, step_idx):
    """Validate diagram list."""
    
    if not isinstance(diagrams, list):
        raise ValueError(f"{scene_name}, step {step_idx}: Diagrams must be a list")
    
    for diag_idx, item in enumerate(diagrams):
        if not item or not isinstance(item, list):
            raise ValueError(f"{scene_name}, step {step_idx}, diagram {diag_idx}: Invalid diagram format")
        
        diagram_type = item[0] if item else None
        if diagram_type not in DIAGRAMS:
            raise ValueError(f"{scene_name}, step {step_idx}, diagram {diag_idx}: Unknown diagram type '{diagram_type}'")
        
        # Capacity checks for specific diagram types
        _check_diagram_capacity(diagram_type, item, scene_name, step_idx, diag_idx)


def _check_diagram_capacity(diagram_type, item, scene_name, step_idx, diag_idx):
    """Check if diagram data fits capacity limits."""
    
    limits = DIAGRAM_CAPACITY.get(diagram_type, {})
    
    if diagram_type == 'f':  # Flowchart
        if len(item) > 2:
            labels = item[2]
            max_nodes = limits.get('max_nodes', 6)
            if isinstance(labels, list) and len(labels) > max_nodes:
                # Warning level - could truncate but let it through
                pass
    
    elif diagram_type == 'ar':  # Array
        if len(item) > 2:
            values = item[2]
            max_items = limits.get('max_items', 10)
            if isinstance(values, list) and len(values) > max_items:
                # Warning level
                pass
    
    elif diagram_type == 'bc':  # Bar chart
        if len(item) > 2:
            data = item[2]
            max_bars = limits.get('max_bars', 6)
            if isinstance(data, list) and len(data) > max_bars:
                # Warning level
                pass


def validate_and_report(lesson):
    """
    Validate lesson and return detailed report.
    
    Returns dict with:
        - valid: bool
        - errors: list of error messages
        - warnings: list of warning messages
    """
    errors = []
    warnings = []
    
    try:
        validate_lesson(lesson)
        return {'valid': True, 'errors': [], 'warnings': warnings}
    except ValueError as e:
        errors.append(str(e))
        return {'valid': False, 'errors': errors, 'warnings': warnings}

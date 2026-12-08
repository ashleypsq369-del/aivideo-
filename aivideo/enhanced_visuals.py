"""Enhanced visual rendering system with professional design quality.

This module provides upgraded rendering functions with:
- Better typography and hierarchy
- Sharper, cleaner code blocks with real syntax highlighting
- Professional color palettes
- Crisp diagram rendering
- Smooth animations
"""
import re
import os
from pathlib import Path
from typing import Optional, Tuple
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

W, H = 1920, 1080

# ── PROFESSIONAL COLOR SYSTEM ─────────────────────────────────────────────────

class ColorScheme:
    """Professional, accessible color palette for educational content."""
    
    # Dark theme (primary)
    BG_DARK = (15, 23, 42)          # slate-950
    BG_DARK_ELEVATED = (30, 41, 59) # slate-800
    BG_DARK_SURFACE = (51, 65, 85)  # slate-700
    
    # Text colors
    TEXT_PRIMARY = (248, 250, 252)   # slate-50
    TEXT_SECONDARY = (226, 232, 240) # slate-200
    TEXT_MUTED = (148, 163, 184)     # slate-400
    TEXT_INVERSE = (15, 23, 42)      # slate-950
    
    # Accent colors (vibrant, accessible)
    ACCENT_CYAN = (34, 211, 238)     # cyan-400
    ACCENT_BLUE = (96, 165, 250)     # blue-400
    ACCENT_PURPLE = (192, 132, 252)  # purple-400
    ACCENT_PINK = (244, 114, 182)    # pink-400
    ACCENT_ORANGE = (251, 146, 60)   # orange-400
    ACCENT_AMBER = (251, 191, 36)    # amber-400
    ACCENT_GREEN = (74, 222, 128)    # green-400
    ACCENT_TEAL = (45, 212, 191)     # teal-400
    
    # Semantic colors
    SUCCESS = (74, 222, 128)         # green-400
    WARNING = (251, 191, 36)         # amber-400
    ERROR = (248, 113, 113)          # red-400
    INFO = (96, 165, 250)            # blue-400
    
    # Syntax highlighting (GitHub Dark theme inspired)
    SYNTAX_KEYWORD = (255, 123, 114)   # Bright coral
    SYNTAX_STRING = (165, 230, 167)    # Bright mint
    SYNTAX_NUMBER = (121, 192, 255)    # Bright sky
    SYNTAX_COMMENT = (140, 150, 160)   # Light gray
    SYNTAX_FUNCTION = (220, 180, 255)  # Bright lavender
    SYNTAX_VARIABLE = (255, 200, 120)  # Bright peach
    SYNTAX_TAG = (100, 240, 220)       # Bright aqua/cyan
    SYNTAX_ATTRIBUTE = (140, 200, 255) # Bright sky blue
    SYNTAX_PUNCTUATION = (230, 235, 240) # Almost white

# ── PROFESSIONAL TYPOGRAPHY ───────────────────────────────────────────────────

FONT_DIRS = [
    "C:/Windows/Fonts",
    "/usr/share/fonts/truetype",
    "/System/Library/Fonts",
    "/Library/Fonts",
]

FONT_FAMILIES = {
    "sans": ["Segoe UI", "Inter", "SF Pro Display", "Helvetica Neue", "Arial"],
    "sans_bold": ["Segoe UI Bold", "Inter Bold", "SF Pro Display Bold", "Helvetica Neue Bold", "Arial Bold"],
    "mono": ["JetBrains Mono", "Cascadia Code", "SF Mono", "Consolas", "Menlo", "Monaco", "DejaVu Sans Mono"],
    "mono_bold": ["JetBrains Mono Bold", "Cascadia Code Bold", "SF Mono Bold", "Consolas Bold"],
}

def _find_font(family_key: str, size: int) -> ImageFont.FreeTypeFont:
    """Find the best available font from the family list."""
    families = FONT_FAMILIES.get(family_key, FONT_FAMILIES["sans"])
    
    # Try Windows fonts first
    for font_name in families:
        # Try with .ttf extension
        for ext in [".ttf", ".otf", ".ttc"]:
            for font_dir in FONT_DIRS:
                font_path = Path(font_dir) / (font_name.replace(" ", "") + ext)
                if font_path.exists():
                    try:
                        return ImageFont.truetype(str(font_path), size)
                    except:
                        pass
    
    # Fallback to PIL default
    return ImageFont.load_default()

class Typography:
    """Professional typography system with consistent sizing and spacing."""
    
    @staticmethod
    def title(size: int = 72) -> ImageFont.FreeTypeFont:
        return _find_font("sans_bold", size)
    
    @staticmethod
    def heading(size: int = 48) -> ImageFont.FreeTypeFont:
        return _find_font("sans_bold", size)
    
    @staticmethod
    def body(size: int = 36) -> ImageFont.FreeTypeFont:
        return _find_font("sans", size)
    
    @staticmethod
    def body_bold(size: int = 36) -> ImageFont.FreeTypeFont:
        return _find_font("sans_bold", size)
    
    @staticmethod
    def caption(size: int = 28) -> ImageFont.FreeTypeFont:
        return _find_font("sans", size)
    
    @staticmethod
    def code(size: int = 32) -> ImageFont.FreeTypeFont:
        return _find_font("mono", size)
    
    @staticmethod
    def code_bold(size: int = 32) -> ImageFont.FreeTypeFont:
        return _find_font("mono_bold", size)

# ── ENHANCED DRAWING PRIMITIVES ───────────────────────────────────────────────

def draw_rounded_rect_advanced(
    draw: ImageDraw.Draw,
    xy: Tuple[int, int, int, int],
    radius: int,
    fill: Optional[Tuple[int, int, int]] = None,
    outline: Optional[Tuple[int, int, int]] = None,
    width: int = 1,
    shadow: bool = False
):
    """Draw a rounded rectangle with optional shadow and outline."""
    x1, y1, x2, y2 = xy
    
    # Draw shadow first if requested
    if shadow:
        shadow_offset = 8
        shadow_color = (0, 0, 0, 40)  # Semi-transparent black
        # Create shadow layer (simplified)
        draw.rounded_rectangle(
            (x1 + shadow_offset, y1 + shadow_offset, x2 + shadow_offset, y2 + shadow_offset),
            radius=radius,
            fill=(0, 0, 0, 20)
        )
    
    # Draw the main rectangle
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)

def draw_code_block(
    draw: ImageDraw.Draw,
    x: int,
    y: int,
    width: int,
    height: int,
    code_lines: list[str],
    language: str = "html",
    title: str = "",
    highlight_line: Optional[int] = None,
    visible_lines: Optional[int] = None
):
    """Draw a professional code block with syntax highlighting."""
    colors = ColorScheme
    
    # Background panel with shadow
    draw_rounded_rect_advanced(
        draw,
        (x, y, x + width, y + height),
        radius=20,
        fill=colors.BG_DARK_ELEVATED,
        shadow=True
    )
    
    # Title bar - BIGGER
    if title:
        draw.rectangle((x, y, x + width, y + 60), fill=colors.BG_DARK_SURFACE)
        draw.text(
            (x + 24, y + 18),
            title,
            font=Typography.caption(28),
            fill=colors.ACCENT_CYAN
        )
        code_start_y = y + 76
    else:
        code_start_y = y + 24
    
    # Code lines - BIGGER FONT
    line_height = 48
    font = Typography.code(36)
    
    # Determine which lines to show
    if visible_lines is not None:
        code_lines = code_lines[:visible_lines]
    
    for idx, line in enumerate(code_lines):
        line_y = code_start_y + idx * line_height
        
        # Highlight current line - STRONGER HIGHLIGHT
        if highlight_line is not None and idx == highlight_line:
            draw.rounded_rectangle(
                (x + 16, line_y - 6, x + width - 16, line_y + line_height - 10),
                radius=8,
                fill=(40, 60, 90)  # Brighter blue highlight
            )
        
        # Syntax-highlighted code
        colored_line = syntax_highlight(line, language)
        draw_colored_code_line(draw, x + 32, line_y, colored_line, font)

def syntax_highlight(line: str, language: str = "html") -> list[Tuple[str, Tuple[int, int, int]]]:
    """
    Simple syntax highlighting. Returns list of (text, color) tuples.
    For production, consider using Pygments library.
    """
    colors = ColorScheme
    result = []
    
    if language == "html":
        # Very simple HTML highlighting
        # Matches: <tag attr="value">content</tag>
        parts = re.split(r'(<[^>]+>)', line)
        for part in parts:
            if part.startswith('<'):
                # It's a tag
                if '</' in part:
                    # Closing tag
                    result.append((part, colors.SYNTAX_TAG))
                else:
                    # Opening tag with possible attributes
                    # Split tag name and attributes
                    tag_match = re.match(r'(<\w+)(\s+[^>]*)?(>)', part)
                    if tag_match:
                        result.append((tag_match.group(1), colors.SYNTAX_TAG))  # <tag
                        if tag_match.group(2):  # attributes
                            attr_text = tag_match.group(2)
                            # Highlight attribute names and values
                            attr_parts = re.split(r'(="[^"]*")', attr_text)
                            for ap in attr_parts:
                                if '="' in ap:
                                    result.append((ap, colors.SYNTAX_STRING))
                                else:
                                    result.append((ap, colors.SYNTAX_ATTRIBUTE))
                        result.append((tag_match.group(3), colors.SYNTAX_TAG))  # >
                    else:
                        result.append((part, colors.SYNTAX_TAG))
            else:
                # Regular content
                result.append((part, colors.TEXT_PRIMARY))
    
    elif language == "css":
        # Simple CSS highlighting
        if '{' in line or '}' in line:
            result.append((line, colors.SYNTAX_KEYWORD))
        elif ':' in line:
            parts = line.split(':', 1)
            result.append((parts[0] + ':', colors.SYNTAX_ATTRIBUTE))
            if len(parts) > 1:
                result.append((parts[1], colors.SYNTAX_STRING))
        else:
            result.append((line, colors.TEXT_PRIMARY))
    
    elif language == "javascript":
        # Simple JS highlighting
        keywords = r'\b(const|let|var|function|return|if|else|for|while|class|import|export|from|async|await)\b'
        parts = re.split(f'({keywords})', line)
        for part in parts:
            if re.match(keywords, part):
                result.append((part, colors.SYNTAX_KEYWORD))
            elif '"' in part or "'" in part:
                result.append((part, colors.SYNTAX_STRING))
            elif re.match(r'\d+', part):
                result.append((part, colors.SYNTAX_NUMBER))
            else:
                result.append((part, colors.TEXT_PRIMARY))
    
    else:
        # No highlighting, plain text
        result.append((line, colors.TEXT_PRIMARY))
    
    return result if result else [(line, colors.TEXT_PRIMARY)]

def draw_colored_code_line(
    draw: ImageDraw.Draw,
    x: int,
    y: int,
    colored_parts: list[Tuple[str, Tuple[int, int, int]]],
    font: ImageFont.FreeTypeFont
):
    """Draw a code line with multiple colors."""
    current_x = x
    for text, color in colored_parts:
        draw.text((current_x, y), text, font=font, fill=color)
        # Approximate width calculation
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        current_x += text_width

def draw_tree_diagram(
    draw: ImageDraw.Draw,
    x: int,
    y: int,
    nodes: list[dict],
    orientation: str = "vertical"
):
    """
    Draw a tree diagram showing hierarchical relationships.
    
    nodes format: [
        {"label": "html", "children": [1, 2]},
        {"label": "head", "children": []},
        {"label": "body", "children": [3, 4]},
        ...
    ]
    """
    colors = ColorScheme
    
    # Simple tree layout (top-down)
    node_width = 160
    node_height = 70
    h_spacing = 60
    v_spacing = 120
    
    # Calculate positions (simplified - single level for now)
    positions = {}
    
    # Root at top center
    positions[0] = (x, y)
    
    # Layout children
    if len(nodes) > 1:
        children = [i for i in range(1, len(nodes))]
        total_width = len(children) * (node_width + h_spacing) - h_spacing
        start_x = x - total_width // 2
        
        for i, child_idx in enumerate(children):
            child_x = start_x + i * (node_width + h_spacing)
            child_y = y + v_spacing
            positions[child_idx] = (child_x, child_y)
    
    # Draw connections first
    for idx, node in enumerate(nodes):
        if idx == 0:
            continue  # Root has no parent
        px, py = positions[0]
        cx, cy = positions[idx]
        # Draw line from parent center to child center
        draw.line(
            [(px + node_width // 2, py + node_height),
             (cx + node_width // 2, cy)],
            fill=colors.ACCENT_CYAN,
            width=4
        )
    
    # Draw nodes
    for idx, node in enumerate(nodes):
        if idx not in positions:
            continue
        nx, ny = positions[idx]
        
        # Node box
        draw_rounded_rect_advanced(
            draw,
            (nx, ny, nx + node_width, ny + node_height),
            radius=12,
            fill=colors.BG_DARK_SURFACE,
            outline=colors.ACCENT_CYAN,
            width=3
        )
        
        # Node label
        label = node.get("label", "")
        label_font = Typography.body_bold(28)
        bbox = draw.textbbox((0, 0), label, font=label_font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        draw.text(
            (nx + (node_width - text_width) // 2, ny + (node_height - text_height) // 2),
            label,
            font=label_font,
            fill=colors.TEXT_PRIMARY
        )

def draw_file_tree(
    draw: ImageDraw.Draw,
    x: int,
    y: int,
    structure: dict,
    expanded: bool = True
):
    """
    Draw a file/folder tree structure.
    
    structure format: {
        "name": "project/",
        "type": "folder",
        "children": [
            {"name": "index.html", "type": "file"},
            {"name": "style.css", "type": "file"},
            ...
        ]
    }
    """
    colors = ColorScheme
    indent = 40
    line_height = 50
    
    def draw_item(item, depth, current_y):
        item_x = x + depth * indent
        is_folder = item.get("type") == "folder"
        
        # Icon (simple circle for now - in production, use actual icons)
        icon_color = colors.ACCENT_AMBER if is_folder else colors.ACCENT_BLUE
        draw.ellipse(
            (item_x, current_y + 10, item_x + 24, current_y + 34),
            fill=icon_color
        )
        
        # Name
        draw.text(
            (item_x + 36, current_y + 8),
            item["name"],
            font=Typography.body(32),
            fill=colors.TEXT_PRIMARY
        )
        
        current_y += line_height
        
        # Children
        if is_folder and expanded and "children" in item:
            for child in item["children"]:
                current_y = draw_item(child, depth + 1, current_y)
        
        return current_y
    
    draw_item(structure, 0, y)

# ── ENHANCED SCENE RENDERERS ──────────────────────────────────────────────────

def render_code_explanation_scene(
    title: str,
    code_lines: list[str],
    explanation: str,
    language: str = "html",
    progress: float = 0.0,
    highlight_line: Optional[int] = None
) -> Image.Image:
    """Render a scene showing code with an explanation."""
    colors = ColorScheme
    
    # Create image
    img = Image.new("RGB", (W, H), colors.BG_DARK)
    draw = ImageDraw.Draw(img)
    
    # Title - MUCH LARGER AND BOLDER
    title_font = Typography.title(84)
    draw.text(
        (W // 2, 50),
        title,
        font=title_font,
        fill=colors.TEXT_PRIMARY,
        anchor="mt"
    )
    
    # Title underline - THICKER
    title_bbox = draw.textbbox((0, 0), title, font=title_font)
    title_width = title_bbox[2] - title_bbox[0]
    draw.line(
        [(W // 2 - title_width // 2, 160),
         (W // 2 + title_width // 2, 160)],
        fill=colors.ACCENT_CYAN,
        width=6
    )
    
    # Code block (left side) - LARGER
    visible_lines = max(1, int(progress * len(code_lines)))
    draw_code_block(
        draw,
        x=60,
        y=200,
        width=920,
        height=760,
        code_lines=code_lines,
        language=language,
        title=language.upper(),
        highlight_line=highlight_line,
        visible_lines=visible_lines
    )
    
    # Explanation panel (right side) - LARGER TEXT
    draw_rounded_rect_advanced(
        draw,
        (1020, 200, 1860, 960),
        radius=20,
        fill=colors.BG_DARK_ELEVATED,
        shadow=True
    )
    
    # Icon at top of explanation
    icon_size = 64
    draw.ellipse(
        (W // 2 + 460 - icon_size, 240, W // 2 + 460 + icon_size, 240 + icon_size * 2),
        fill=colors.ACCENT_CYAN
    )
    
    # Explanation text - BIGGER FONT
    explanation_font = Typography.body(42)
    wrapped_explanation = wrap_text(draw, explanation, explanation_font, 760)
    
    for i, line in enumerate(wrapped_explanation[:12]):  # Max 12 lines
        draw.text(
            (1060, 380 + i * 52),
            line,
            font=explanation_font,
            fill=colors.TEXT_PRIMARY
        )
    
    # Progress bar - THICKER
    draw.rounded_rectangle(
        (60, 1000, 1860, 1030),
        radius=15,
        fill=colors.BG_DARK_SURFACE
    )
    progress_width = int(1800 * progress)
    if progress_width > 0:
        draw.rounded_rectangle(
            (60, 1000, 60 + progress_width, 1030),
            radius=15,
            fill=colors.ACCENT_CYAN
        )
    
    return img

def wrap_text(draw: ImageDraw.Draw, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    """Wrap text to fit within max_width."""
    words = text.split()
    lines = []
    current_line = ""
    
    for word in words:
        test_line = current_line + " " + word if current_line else word
        bbox = draw.textbbox((0, 0), test_line, font=font)
        if bbox[2] - bbox[0] <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = word
    
    if current_line:
        lines.append(current_line)
    
    return lines

def render_html_tree_scene(
    title: str,
    html_code: str,
    progress: float = 0.0
) -> Image.Image:
    """Render a scene showing HTML code and its tree structure."""
    colors = ColorScheme
    
    # Create image
    img = Image.new("RGB", (W, H), colors.BG_DARK)
    draw = ImageDraw.Draw(img)
    
    # Title
    title_font = Typography.title(68)
    draw.text(
        (W // 2, 70),
        title,
        font=title_font,
        fill=colors.TEXT_PRIMARY,
        anchor="mt"
    )
    
    # Title underline
    title_bbox = draw.textbbox((0, 0), title, font=title_font)
    title_width = title_bbox[2] - title_bbox[0]
    draw.line(
        [(W // 2 - title_width // 2, 150),
         (W // 2 + title_width // 2, 150)],
        fill=colors.ACCENT_CYAN,
        width=4
    )
    
    # Parse HTML into tree (simplified)
    # For production, use proper HTML parser
    tree_nodes = [
        {"label": "<html>"},
        {"label": "<head>"},
        {"label": "<body>"},
    ]
    
    # Draw tree diagram
    draw_tree_diagram(draw, 960, 350, tree_nodes)
    
    # Progress bar
    draw.rounded_rectangle(
        (80, 1000, 1840, 1020),
        radius=10,
        fill=colors.BG_DARK_SURFACE
    )
    progress_width = int(1760 * progress)
    if progress_width > 0:
        draw.rounded_rectangle(
            (80, 1000, 80 + progress_width, 1020),
            radius=10,
            fill=colors.ACCENT_CYAN
        )
    
    return img

# ── INTEGRATION HELPERS ───────────────────────────────────────────────────────

def enhance_existing_visual(scene_data: dict, progress: float = 0.0) -> Optional[Image.Image]:
    """
    Upgrade an existing scene visual to use enhanced rendering.
    
    Returns None if the scene type isn't supported yet (fallback to original renderer).
    """
    visual_type = scene_data.get("type")
    title = scene_data.get("title", "")
    panels = scene_data.get("panels", [])
    
    print(f"[ENHANCED] type={visual_type}, title={title}, has_panels={bool(panels)}")
    
    # Detect DOCTYPE scene
    is_doctype = ("DOCTYPE" in title.upper() or 
                  (panels and "<!DOCTYPE" in str(panels[0])))
    
    # Detect Elements/Tags scene
    is_elements = ("elements" in title.lower() and "tags" in title.lower()) or \
                  (panels and "<p>" in str(panels[0]) and len(str(panels[0])) < 200)
    
    print(f"[ENHANCED] is_doctype={is_doctype}, is_elements={is_elements}")
    
    if is_doctype and visual_type == "demo":
        # Generate BIG animated DOCTYPE explanation
        return _render_doctype_animation(title, panels[0] if panels else "", progress)
    
    elif is_elements and visual_type == "demo":
        # Generate BIG animated element anatomy
        return _render_elements_animation(title, panels[0] if panels else "", progress)
    
    elif visual_type == "demo" and panels:
        # Fallback: improved code display
        code = panels[0]
        code_lines = code.split("\n")
        language = "html"  # Detect from content
        
        return render_code_explanation_scene(
            title=title,
            code_lines=code_lines,
            explanation=scene_data.get("narration", "")[:200],
            language=language,
            progress=progress
        )
    
    # Return None to signal fallback to original renderer
    return None


def _render_doctype_animation(title: str, code: str, progress: float) -> Image.Image:
    """Render DOCTYPE with BIG animated diagram showing browser behavior."""
    colors = ColorScheme
    img = Image.new("RGB", (W, H), colors.BG_DARK)
    draw = ImageDraw.Draw(img)
    
    # Title
    title_font = Typography.title(84)
    draw.text((W // 2, 60), title, font=title_font, fill=colors.TEXT_PRIMARY, anchor="mt")
    
    # Small code reference in corner
    lines = code.split("\n")
    code_x, code_y = 60, 180
    draw.rounded_rectangle((code_x, code_y, code_x + 400, code_y + min(len(lines) * 50 + 60, 500)),
                          16, fill=colors.BG_DARK_ELEVATED)
    draw.text((code_x + 20, code_y + 20), "HTML Code", font=Typography.caption(28), fill=colors.ACCENT_CYAN)
    
    for i, line in enumerate(lines[:8]):
        y = code_y + 60 + i * 50
        color = colors.ACCENT_AMBER if i == 0 else colors.TEXT_SECONDARY
        draw.text((code_x + 20, y), line[:30], font=Typography.code(26), fill=color)
    
    # === BIG CENTRAL ANIMATION ===
    center_x, center_y = 1100, 500
    
    # 1. DOCTYPE declaration (animated entry)
    if progress >= 0.1:
        doctype_x = center_x - 400
        doctype_y = center_y - 180
        draw.rounded_rectangle((doctype_x, doctype_y, doctype_x + 300, doctype_y + 90),
                              15, fill=colors.BG_DARK_SURFACE, outline=colors.ACCENT_CYAN, width=5)
        draw.text((doctype_x + 150, doctype_y + 25), "<!DOCTYPE html>", 
                 font=Typography.body_bold(32), fill=colors.ACCENT_CYAN, anchor="mt")
        
        # Animated arrow
        if progress >= 0.3:
            arrow_prog = min(1.0, (progress - 0.3) * 2.5)
            start = (doctype_x + 300, doctype_y + 45)
            end = (center_x - 160, center_y - 40)
            dx = (end[0] - start[0]) * arrow_prog
            dy = (end[1] - start[1]) * arrow_prog
            draw.line([start, (start[0] + dx, start[1] + dy)], fill=colors.ACCENT_AMBER, width=6)
    
    # 2. BIG Browser icon
    if progress >= 0.2:
        browser_size = 140
        draw.rounded_rectangle((center_x - browser_size, center_y - browser_size,
                               center_x + browser_size, center_y + browser_size),
                              20, fill=colors.BG_DARK_SURFACE, outline=colors.ACCENT_CYAN, width=6)
        # Browser chrome
        draw.rectangle((center_x - browser_size + 10, center_y - browser_size + 10,
                       center_x + browser_size - 10, center_y - browser_size + 50),
                      fill=colors.BG_DARK)
        draw.text((center_x, center_y - 50), "BROWSER", font=Typography.heading(48), 
                 fill=colors.ACCENT_CYAN, anchor="mt")
    
    # 3. Standards Mode activated (animated)
    if progress >= 0.6:
        mode_prog = min(1.0, (progress - 0.6) * 2.5)
        mode_y = center_y + 200
        mode_color = colors.SUCCESS if mode_prog > 0.5 else colors.BG_DARK_SURFACE
        
        draw.rounded_rectangle((center_x - 200, mode_y, center_x + 200, mode_y + 100),
                              15, fill=mode_color, outline=colors.ACCENT_CYAN, width=5)
        draw.text((center_x, mode_y + 25), "✓ Standards Mode", 
                 font=Typography.heading(44), fill=colors.TEXT_PRIMARY, anchor="mt")
        draw.text((center_x, mode_y + 65), "Modern HTML5", 
                 font=Typography.body(32), fill=colors.TEXT_SECONDARY, anchor="mt")
        
        # Arrow showing activation
        if mode_prog > 0.3:
            start = (center_x, center_y + browser_size)
            end = (center_x, mode_y - 10)
            draw.line([start, end], fill=colors.SUCCESS, width=6)
            # Arrowhead
            draw.polygon([(end[0], end[1]), (end[0] - 15, end[1] + 20), (end[0] + 15, end[1] + 20)],
                        fill=colors.SUCCESS)
    
    # Progress bar
    draw.rounded_rectangle((60, 1000, 1860, 1030), radius=15, fill=colors.BG_DARK_SURFACE)
    if progress > 0:
        draw.rounded_rectangle((60, 1000, 60 + int(1800 * progress), 1030), 
                              radius=15, fill=colors.ACCENT_CYAN)
    
    return img


def _render_elements_animation(title: str, code: str, progress: float) -> Image.Image:
    """Render Elements/Tags with BIG animated exploded view."""
    colors = ColorScheme
    img = Image.new("RGB", (W, H), colors.BG_DARK)
    draw = ImageDraw.Draw(img)
    
    # Title
    title_font = Typography.title(84)
    draw.text((W // 2, 60), title, font=title_font, fill=colors.TEXT_PRIMARY, anchor="mt")
    
    # Small examples in corner
    examples = ["<p>Hello</p>", "<h1>Title</h1>", "<a href='#'>link</a>"]
    ex_x, ex_y = 60, 180
    draw.rounded_rectangle((ex_x, ex_y, ex_x + 350, ex_y + 240), 16, fill=colors.BG_DARK_ELEVATED)
    draw.text((ex_x + 20, ex_y + 20), "Examples", font=Typography.caption(28), fill=colors.ACCENT_CYAN)
    for i, ex in enumerate(examples):
        draw.text((ex_x + 20, ex_y + 70 + i * 50), ex, 
                 font=Typography.code(28), fill=colors.TEXT_SECONDARY)
    
    # === BIG CENTRAL ANIMATION: Element anatomy ===
    center_x, center_y = 1100, 500
    spacing = 280 * min(1.0, max(0, progress - 0.2) * 2)
    
    # 1. Opening tag
    if progress >= 0.2:
        tag_x = center_x - spacing
        draw.rounded_rectangle((tag_x - 130, center_y - 70, tag_x + 130, center_y + 70),
                              15, fill=colors.BG_DARK_SURFACE, outline=colors.ACCENT_CYAN, width=5)
        draw.text((tag_x, center_y - 15), "<p>", font=Typography.heading(60), 
                 fill=colors.ACCENT_CYAN, anchor="mt")
        draw.text((tag_x, center_y + 90), "Opening Tag", font=Typography.body(36), 
                 fill=colors.ACCENT_AMBER, anchor="mt")
    
    # 2. Content
    if progress >= 0.4:
        draw.rounded_rectangle((center_x - 150, center_y - 70, center_x + 150, center_y + 70),
                              15, fill=colors.BG_DARK_SURFACE, outline=colors.SUCCESS, width=5)
        draw.text((center_x, center_y - 15), "Hello world", font=Typography.heading(50), 
                 fill=colors.SUCCESS, anchor="mt")
        draw.text((center_x, center_y + 90), "Content", font=Typography.body(36), 
                 fill=colors.SUCCESS, anchor="mt")
    
    # 3. Closing tag
    if progress >= 0.6:
        tag_x = center_x + spacing
        draw.rounded_rectangle((tag_x - 130, center_y - 70, tag_x + 130, center_y + 70),
                              15, fill=colors.BG_DARK_SURFACE, outline=colors.ERROR, width=5)
        draw.text((tag_x, center_y - 15), "</p>", font=Typography.heading(60), 
                 fill=colors.ERROR, anchor="mt")
        draw.text((tag_x, center_y + 90), "Closing Tag", font=Typography.body(36), 
                 fill=colors.ACCENT_AMBER, anchor="mt")
    
    # 4. Connect them together
    if progress >= 0.8:
        # Lines showing they form one element
        draw.line((center_x - spacing + 130, center_y, center_x - 150, center_y), 
                 fill=colors.TEXT_MUTED, width=4)
        draw.line((center_x + 150, center_y, center_x + spacing - 130, center_y), 
                 fill=colors.TEXT_MUTED, width=4)
        
        # Big label
        draw.rounded_rectangle((center_x - 280, center_y + 200, center_x + 280, center_y + 290),
                              15, fill=colors.INFO)
        draw.text((center_x, center_y + 225), "Together = One Element", 
                 font=Typography.heading(48), fill=colors.TEXT_INVERSE, anchor="mt")
    
    # Progress bar
    draw.rounded_rectangle((60, 1000, 1860, 1030), radius=15, fill=colors.BG_DARK_SURFACE)
    if progress > 0:
        draw.rounded_rectangle((60, 1000, 60 + int(1800 * progress), 1030), 
                              radius=15, fill=colors.ACCENT_CYAN)
    
    return img

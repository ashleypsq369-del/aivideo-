"""Split long prose at word boundaries for native teaching-board rows."""
from textwrap import wrap
from html import escape as html_escape


def board_rows(values, limit=200):
    """
    Split text into rows that fit the lesson board card constraints.
    
    Args:
        values: List of text values to process
        limit: Maximum characters per row (default 120 to fill card width)
    
    Returns:
        List of wrapped text rows
    """
    rows = []
    for value in values:
        text = str(value).strip()
        if not text:
            continue
        for paragraph in text.splitlines():
            if len(paragraph) <= limit:
                rows.append(paragraph)
            else:
                # Wrap long paragraphs
                wrapped = wrap(paragraph, width=limit, break_long_words=False,
                              break_on_hyphens=False)
                rows.extend(wrapped)
    return rows if rows else [""]


def fit_text(text, max_chars=90, truncate_suffix='...'):
    """
    Fit text to maximum character limit.
    
    If text exceeds limit, wraps or truncates as needed.
    
    Args:
        text: Text to fit
        max_chars: Maximum characters allowed
        truncate_suffix: Suffix to add when truncating
    
    Returns:
        Fitted text (single line or truncated)
    """
    if len(text) <= max_chars:
        return text
    
    # Try wrapping first
    words = text.split()
    if len(words) > 1:
        # Can wrap - return as is, board_rows will handle it
        return text
    
    # A long token is still lesson content (for example a URL, selector, or
    # command).  Let the renderer wrap/break it instead of silently changing
    # what the learner hears.
    return text


def escape_svg(text):
    """
    Escape text for safe use in SVG elements.
    
    Converts <, >, & to HTML entities.
    """
    return html_escape(text)


def fit_flowchart_labels(labels, node_count=None):
    """
    Fit flowchart labels to capacity limits.
    
    Args:
        labels: List of node labels
        node_count: Number of nodes (if None, uses len(labels))
    
    Returns:
        Tuple of (fitted_labels, warning)
    """
    if node_count is None:
        node_count = len(labels)
    
    # Capacity limits from whiteboard analysis
    limits = {3: 21, 5: 10, 6: 7}
    max_chars = limits.get(node_count, 10)
    
    fitted = []
    warnings = []
    
    for label in labels[:6]:  # Max 6 nodes
        if len(label) > max_chars:
            fitted_label = label[:max_chars-3] + '...'
            fitted.append(fitted_label)
            warnings.append(f"Label '{label}' truncated to {max_chars} chars")
        else:
            fitted.append(label)
    
    if len(labels) > 6:
        warnings.append(f"Flowchart has {len(labels)} nodes, showing first 6")
    
    return fitted, warnings


def fit_array_values(values, max_items=10, max_chars=4):
    """
    Fit array values to capacity limits.
    
    Args:
        values: List of array values
        max_items: Maximum items to show (default 10)
        max_chars: Maximum characters per value (default 4)
    
    Returns:
        Tuple of (fitted_values, warning)
    """
    fitted = []
    warnings = []
    
    for value in values[:max_items]:
        str_val = str(value)
        if len(str_val) > max_chars:
            fitted_val = str_val[:max_chars]
            fitted.append(fitted_val)
            warnings.append(f"Value '{value}' truncated to {max_chars} chars")
        else:
            fitted.append(str_val)
    
    if len(values) > max_items:
        warnings.append(f"Array has {len(values)} items, showing first {max_items}")
    
    return fitted, warnings


def fit_card_row(text, max_chars=90):
    """
    Fit a card row to the maximum character limit.
    
    Uses board_rows for wrapping if needed.
    
    Args:
        text: Row text
        max_chars: Maximum characters (default 90)
    
    Returns:
        Fitted text (may be wrapped into multiple rows)
    """
    if len(text) <= max_chars:
        return text
    
    # Keep the complete row.  Native v18 cards wrap and paginate it; returning
    # only the first wrapped line used to cut document explanations mid-sentence.
    return text

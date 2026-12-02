"""Build a token strip, syntax tree and stack-machine trace from arithmetic syntax."""
import ast
import operator
import re

from PIL import ImageDraw

from .composition import composition_surface
from .models import Scene
from .teaching_visuals import fitting_label


OPS = {ast.Add: ("+", "ADD", operator.add), ast.Sub: ("−", "SUB", operator.sub),
       ast.Mult: ("×", "MUL", operator.mul)}


def expression_spec(expression):
    if not re.fullmatch(r"[\d+*() -]{3,35}", expression):
        return None
    try:
        root = ast.parse(expression.strip(), mode="eval").body
    except SyntaxError:
        return None
    nodes, instructions, stack, states, calculations = [], [], [], [], []

    def visit(node, parent, depth):
        if depth > 2:
            raise ValueError
        index = len(nodes)
        if isinstance(node, ast.Constant) and type(node.value) is int and 0 <= node.value <= 999:
            nodes.append([str(node.value), parent, depth])
            instructions.append(f"PUSH {node.value}")
            stack.append(node.value)
        elif isinstance(node, ast.BinOp) and type(node.op) in OPS:
            symbol, op, compute = OPS[type(node.op)]
            nodes.append([symbol, parent, depth])
            visit(node.left, index, depth + 1)
            visit(node.right, index, depth + 1)
            instructions.append(op)
            right, left = stack.pop(), stack.pop()
            result = compute(left, right)
            stack.append(result)
            calculations.append([left, op, right, result])
        else:
            raise ValueError
        states.append(stack.copy())

    try:
        visit(root, -1, 0)
    except ValueError:
        return None
    if len(nodes) < 3:
        return None
    return {"type": "expression_trace", "expression": expression, "nodes": nodes,
            "instructions": instructions, "tokens": re.findall(r"\d+|[^\s]", expression),
            "stack_after": states, "calculations": calculations}


def add_expression_example(plan, source):
    evidence = re.search(r"(?:abstract syntax tree|parse tree|syntax tree)", source, re.I)
    if (not evidence or not re.search(r"\btokens?\b", source, re.I)
            or not re.search(r"\bcompil(?:er|ers|ation)\b", source, re.I)
            or plan.format != "deep_dive" or plan.length == "short" or plan.focus):
        return
    if any(scene.visual.get("type") == "expression_trace" for scene in plan.scenes):
        return
    examples = re.findall(r"\x60([^\x60\n]+)\x60", source)
    spec = next((s for example in examples if (s := expression_spec(example))), None)
    if spec is None:
        spec = expression_spec("2 + 3 * 4")
    title = "Trace an expression through a compiler"
    spoken = spec["expression"].translate(str.maketrans({"+": " plus ", "-": " minus ", "*": " times ",
                                                         "(": " open parenthesis ", ")": " close parenthesis "}))
    spoken = " ".join(spoken.split())
    root = spec["instructions"][-1]
    action = {"ADD": "addition", "SUB": "subtraction", "MUL": "multiplication"}[root]
    left, op, right, result = spec["calculations"][-1]
    sign = {"ADD": "plus", "SUB": "minus", "MUL": "times"}[op]
    narration = (f"For example, consider {spoken}. First, split the characters into tokens. "
                 f"The tree shows which operands belong to each operation. Its root represents {action}, "
                 "so that operation comes last. Follow the example instructions from top to bottom. "
                 "A push adds a number to the stack. An operation replaces its two inputs with their result. "
                 f"The last step gives {left} {sign} {right}, or {result}.")
    spec["beat_phrases"] = ["First", "The tree shows", "Follow the example instructions"]
    where = next((i for i, scene in enumerate(plan.scenes)
                  if scene.teaching_role in ("practice", "recap") or scene.kind in ("summary", "quiz", "flashcard")),
                 len(plan.scenes))
    plan.scenes.insert(where, Scene("teaching", title, narration=narration, visual=spec,
                                    source_excerpt=evidence[0], teaching_role="worked_example"))


def visible_counts(spec, progress):
    tokens_at, tree_at, instructions_at = spec.get("reveal_fractions") or [0, .25, .59]
    counts = []
    for start, end, items in ((tokens_at, tree_at, spec["tokens"]),
                              (tree_at, instructions_at, spec["nodes"]),
                              (instructions_at, 1., spec["instructions"])):
        count = len(items)
        counts.append(sum(progress >= start + (end-start)*i/count for i in range(count)))
    return tuple(counts)


def draw_expression(scene, progress, style):
    spec = scene.visual
    frame, ink = composition_surface(spec, style)
    draw = ImageDraw.Draw(frame)
    fitting_label(draw, scene.title, 960, 90, 1700, ink, 69)
    for x, name in ((325, "Tokens"), (950, "Syntax tree"), (1560, "Example instructions")):
        fitting_label(draw, name, x, 280, 540, ink, 42)
    tokens = spec["tokens"]
    token_count, node_count, instruction_count = visible_counts(spec, progress)
    columns = min(5, len(tokens))
    for i, token in enumerate(tokens[:token_count]):
        row, column = divmod(i, columns)
        fitting_label(draw, token, int(85+(column+.5)*480/columns),
                      425+row*74, 460//columns, ink, 46)
    positions = []
    for i, (name, parent, depth) in enumerate(spec["nodes"][:node_count]):
        if parent < 0:
            x, y = 950, 410
        else:
            px, py = positions[parent]
            first_child = parent == i-1
            x, y = px + (-1 if first_child else 1)*260//(2**depth), py + 150
            draw.line((px, py+29, x, y-29), fill=ink, width=4)
        positions.append((x, y))
        draw.ellipse((x-41, y-41, x+41, y+41), fill="#195369")
        fitting_label(draw, name, x, y-23, 70, "#ffffff", 35)
    for i, instruction in enumerate(spec["instructions"][:instruction_count]):
        states = spec.get("stack_after")
        if states:
            y = 390 + i * 67
            fitting_label(draw, instruction, 1400, y, 220, ink, 37)
            fitting_label(draw, ", ".join(str(n) for n in states[i]), 1710, y, 300, ink, 37)
        else:
            fitting_label(draw, instruction, 1560, 385+i*67, 440, ink, 38)
    if spec.get("stack_after") and instruction_count:
        fitting_label(draw, "Stack after each step", 1710, 340, 355, ink, 28)
    return frame

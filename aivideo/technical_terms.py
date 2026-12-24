"""Pair selected technical terms with consistent beginner definitions."""
import re

DEFINITIONS = {
    "DNS resolver":"A service that looks up answers to domain name queries.",
    "IP address":"A network address devices use to send and receive data.",
    "lexical analysis":"The compiler step that groups characters into tokens.",
    "abstract syntax tree":"A tree that shows how the parts of the code fit together.",
    "cache miss":"The requested data is absent from the cache being checked.",
    "DOCTYPE":"The declaration that asks a browser to use standards mode.",
    "DevTools":"The browser tools for inspecting a page, its files and errors.",
    "working directory":"The folder a terminal command starts from.",
    "href":"For a link, the address it opens when clicked.",
    "src":"The address of a file the page loads, such as an image.",
    "alt text":"A text alternative that conveys what an image contributes.",
    "relative path":"An address interpreted from the document's location.",
}

# Spoken expansions for abbreviations that appear throughout the CodeLaunch
# curriculum.  The first occurrence in a lesson is expanded; later uses stay
# short so the narration remains natural rather than repetitive.
ACRONYM_EXPANSIONS = {
    "HTML": "HyperText Markup Language",
    "CSS": "Cascading Style Sheets",
    "JS": "JavaScript",
    "JSX": "JavaScript XML",
    "TS": "TypeScript",
    "TSX": "TypeScript XML",
    "API": "application programming interface",
    "HTTP": "Hypertext Transfer Protocol",
    "HTTPS": "Hypertext Transfer Protocol Secure",
    "URL": "Uniform Resource Locator",
    "URI": "Uniform Resource Identifier",
    "DNS": "Domain Name System",
    "DOM": "Document Object Model",
    "JSON": "JavaScript Object Notation",
    "SQL": "Structured Query Language",
    "CSV": "comma-separated values",
    "CLI": "command-line interface",
    "UI": "user interface",
    "UX": "user experience",
    "IDE": "integrated development environment",
    "VS Code": "Visual Studio Code",
    "SPA": "single-page application",
    "PWA": "progressive web application",
    "SSR": "server-side rendering",
    "CSR": "client-side rendering",
    "CDN": "content delivery network",
    "DBMS": "database management system",
    "DB": "database",
    "CRUD": "create, read, update, and delete",
    "CORS": "Cross-Origin Resource Sharing",
    "JWT": "JSON Web Token",
    "REST": "Representational State Transfer",
    "SDK": "software development kit",
    "CI/CD": "continuous integration and continuous delivery",
    "TCP/IP": "Transmission Control Protocol and Internet Protocol",
    "SSH": "Secure Shell",
    "ORM": "object-relational mapper",
    "OOP": "object-oriented programming",
    "TDD": "test-driven development",
    "BDD": "behavior-driven development",
    "DRY": "don't repeat yourself",
    "NPM": "Node Package Manager",
    "MVP": "minimum viable product",
    # Treat this familiar HTML declaration like an abbreviation for beginners.
    # L002 has a richer authored explanation, while other lessons still get
    # the full name when they introduce the line.
    "DOCTYPE": "Document Type Declaration",
    "AI": "Artificial Intelligence",
    "YAML": "YAML Ain't Markup Language",
    "ARIA": "Accessible Rich Internet Applications",
    "ASCII": "American Standard Code for Information Interchange",
    "UTF-8": "Unicode Transformation Format, 8-bit",
    "CNAME": "Canonical Name",
    "GUI": "Graphical User Interface",
    "RBAC": "Role-Based Access Control",
    "PNG": "Portable Network Graphics",
    "JPEG": "Joint Photographic Experts Group",
    "AVIF": "AV1 Image File Format",
    "WCAG": "Web Content Accessibility Guidelines",
    "XSS": "Cross-Site Scripting",
    "CSRF": "Cross-Site Request Forgery",
    "TLS": "Transport Layer Security",
    "OWASP": "Open Worldwide Application Security Project",
    "TLD": "Top-Level Domain",
    "ID": "Identifier",
    "href": "hypertext reference",
    "src": "source",
    "alt": "alternative text",
    "npm": "Node Package Manager",
}

# Short, concrete examples for the visual term card. Leave unfamiliar terms
# without an example instead of filling the card with generic placeholder text.
ACRONYM_CARD_CONTEXT = {
    "HTML": "In this project, index.html is the page file.",
    "CSS": "CSS rules control how page elements look, such as a heading's colour.",
    "JS": "JavaScript can add behaviour to a page, such as responding to a click.",
    "API": "An API lets one program request data or an action from another program.",
    "HTTP": "A browser uses HTTP to request a page from a web server.",
    "HTTPS": "HTTPS protects browser-to-server communication with encryption.",
    "URL": "A URL is the web address the browser uses to locate a page.",
    "URI": "A URI identifies a resource; a URL also gives its location.",
    "VS Code": "The workspace shown here has Explorer, an editor, and a terminal.",
    "DOCTYPE": "The `<!doctype html>` declaration asks the browser to use standards mode.",
    "DOM": "The browser represents the page as objects that scripts can inspect or change.",
    "DNS": "DNS helps find the network address for a domain name.",
    "JSON": "An API often sends JSON so programs can exchange structured data.",
    "SQL": "SQL queries can read or change rows in a database.",
    "CLI": "A command-line interface accepts commands typed into a terminal.",
    "UI": "Buttons, menus, and text fields are parts of a user interface.",
    "UX": "UX describes how easy or difficult the product is to use.",
}

COMMAND_EXPANSIONS = {
    "cd": ("change directory", "stands for"),
    # `ls` is a command name, not a reliable initialism expansion. Teach what
    # it does instead of claiming it officially "stands for" a phrase.
    "ls": ("lists visible files and subfolders in the current folder", "does"),
    "pwd": ("print working directory", "stands for"),
    "mkdir": ("make directory", "stands for"),
    "cp": ("copy", "means"),
    "mv": ("move or rename", "means"),
    "rm": ("remove", "means"),
    "touch": ("create a file if it does not already exist", "means"),
    "grep": ("search text using a pattern", "means"),
    "echo": ("display text in the terminal", "means"),
    "pip": ("the Python package installer", "means"),
}

_AUTHORED_COMMAND_EXPLANATIONS = {
    "cd": r"(?:stands? for|means?)\s+change directory|(?:moves?|changes?)\s+(?:into|to)\s+(?:the\s+)?(?:current\s+)?folder|changes? the working directory",
    "ls": r"(?:stands? for|means?)\s+list directory contents|lists?\s+(?:(?:the|every|all)\s+)?(?:visible\s+)?(?:files?|contents|folders?|sub[- ]folders?|directory contents)|lists?\s+(?:the\s+)?(?:names|entries)\s+(?:of|in)\s+(?:the\s+)?(?:current\s+)?(?:directory|folder)|shows?\s+(?:the\s+)?(?:files|folder contents)",
    "pwd": r"(?:stands? for|means?)\s+print working directory|prints?\s+(?:the\s+)?(?:current|working)\s+(?:folder|directory|path)|shows?\s+(?:the\s+)?(?:current|working)\s+(?:folder|directory|path)",
    "mkdir": r"(?:stands? for|means?|is\s+short for)\s+make directory|creates?\s+(?:a\s+)?(?:new\s+)?(?:folder|directory)",
    "touch": r"(?:means?)\s+(?:to\s+)?create a file|creates?\s+(?:(?:a|an)\s+)?(?:new\s+)?(?:empty\s+)?file",
}

_OPENING_COMMAND_WORDS = {
    "pwd": "check the current folder",
    "ls": "list the files",
    "cd": "move into another folder",
    "mkdir": "create a folder",
    "touch": "create a file",
    "cp": "copy a file",
    "mv": "move or rename a file",
    "rm": "remove a file",
    "grep": "search the text",
    "echo": "display text",
    "pip": "the Python package installer",
}

_CODE_FIELDS = {"code", "source", "source_code", "html", "html_workshop", "run", "file", "filename"}


def _replace_opening_terms(value, replacements, *, key=""):
    """Use plain language in opening slides while preserving literal code."""
    if isinstance(value, dict):
        operation = str(value.get("op", "")).casefold()
        code_text_fields = {"text", "old", "initial"} if operation in {"type", "edit"} else set()
        return {
            name: item if str(name).casefold() in (_CODE_FIELDS | code_text_fields) else
            _replace_opening_terms(item, replacements, key=str(name))
            for name, item in value.items()
        }
    if isinstance(value, list):
        return [_replace_opening_terms(item, replacements, key=key) for item in value]
    if not isinstance(value, str) or key.casefold() in _CODE_FIELDS:
        return value

    text = value
    # Keep opening narration conversational while postponing the shorthand
    # itself until its teaching beat. Context-specific phrases avoid awkward
    # literal expansions such as "HyperText Markup Language element".
    text = re.sub(r"\bHTML\s+structure\b", "page structure", text, flags=re.I)
    text = re.sub(r"\bHTML\s+element\b", "page element", text, flags=re.I)
    text = re.sub(r"\bHTML\s+document\b", "web document", text, flags=re.I)
    for term, replacement in sorted(replacements.items(), key=lambda pair: -len(pair[0])):
        flags = 0 if term.isupper() else re.I
        pattern = r"(?<![A-Za-z0-9_.])" + re.escape(term) + r"(?![A-Za-z0-9_])"
        text = re.sub(pattern, replacement, text, flags=flags)
    text = re.sub(r"\bhtml\s*/\s*head\s*/\s*body\b", "the document's main parts", text, flags=re.I)
    return text


def _sanitize_opening(scene, replacements):
    if getattr(scene, "kind", "") != "title" and getattr(scene, "teaching_role", "") != "orientation":
        return
    scene.title = _replace_opening_terms(scene.title or "", replacements)
    scene.narration = _replace_opening_terms(scene.narration or "", replacements)
    visual = scene.visual if isinstance(scene.visual, dict) else {}
    scene.visual = _replace_opening_terms(visual, replacements)


def _strip_repeated_abbreviation_intro(text, term, meaning):
    """Keep an acronym's first teaching moment; remove later stock definitions."""
    escaped = re.escape(term)
    full = re.escape(meaning)
    patterns = (
        rf"Before we use the abbreviation\s+{escaped},?\s+let's name it clearly\.\s*",
        rf"(?:{escaped}\s+)?stands for\s+{full}\.\s*(?:Watch for it in the example\.\s*)?",
        rf"It stands for\s+{full}\.\s*",
        r"We'll use the short form after this\.\s*",
    )
    for pattern in patterns:
        text = re.sub(pattern, "", text, flags=re.I)
    if term.casefold() == "vs code":
        text = re.sub(r"Visual Studio Code,?\s+or\s+VS Code", "VS Code", text, flags=re.I)
    text = re.sub(r"[ \t]+([,;:.!?])", r"\1", text)
    text = re.sub(r"([.!?])\s*([.!?])", r"\1", text)
    return re.sub(r"\s{2,}", " ", text).strip()


def _normalize_first_abbreviation_intro(text, term, meaning):
    """Turn a stock two-sentence acronym preface into one clear first-use line."""
    preface = rf"Before we use the abbreviation\s+{re.escape(term)},?\s+let's name it clearly\.\s*"
    definition = rf"It stands for\s+{re.escape(meaning)}\.\s*"
    if re.search(preface, text, re.I) and re.search(definition, text, re.I):
        text = re.sub(preface, f"{term} stands for {meaning}. ", text, count=1, flags=re.I)
        text = re.sub(definition, "", text, count=1, flags=re.I)
        text = re.sub(r"We'll use the short form after this\.\s*", "", text, count=1, flags=re.I)
    return re.sub(r"\s{2,}", " ", text).strip()


def _strip_repeated_command_gloss(text, command, meaning):
    """Remove a command's repeated expansion while keeping the command action."""
    escaped = re.escape(command)
    full = re.escape(meaning)
    patterns = (
        rf"Before we run\s+{escaped},?\s+let's pause and name what it does\.\s*",
        rf"{escaped}\s+(?:stands for|means)\s+{full}\.\s*",
        rf"The next command is\s+{escaped}\.\s*",
        rf"{escaped}\s+\({full}\)\s*",
    )
    for pattern in patterns:
        text = re.sub(pattern, "", text, flags=re.I)
    text = re.sub(r"[ \t]+([,;:.!?])", r"\1", text)
    text = re.sub(r"([.!?])\s*([.!?])", r"\1", text)
    return re.sub(r"\s{2,}", " ", text).strip()


def expand_acronyms(plan, extra_expansions=None):
    """Explain each curriculum acronym once in the learner-facing narration.

    The change is made before storyboard export and TTS, so the spoken audio,
    transcript, captions, and storyboard all contain the same expansion.
    Existing authored explanations are respected and never duplicated.
    """
    expansions = {**ACRONYM_EXPANSIONS, **(extra_expansions or {})}
    opening_replacements = dict(expansions)
    opening_replacements.update(_OPENING_COMMAND_WORDS)
    opening_replacements.update({
        "HTML": "web page language",
        "DOCTYPE": "page declaration",
        "VS Code": "the code editor",
    })
    preferred_scene = {}
    for acronym, _full_term in expansions.items():
        pattern = r"(?<![A-Za-z0-9_.])" + re.escape(acronym) + r"(?![A-Za-z0-9_])"
        candidates = []
        for index, candidate in enumerate(plan.scenes):
            candidate_visual = candidate.visual if isinstance(candidate.visual, dict) else {}
            if (getattr(candidate, "kind", "") == "title" or
                    getattr(candidate, "teaching_role", "") == "orientation" or
                    candidate_visual.get("closing_statement") or
                    candidate_visual.get("closing_kind") in {"summary", "next_lesson", "preview"}):
                continue
            searchable = " ".join((candidate.title or "",
                                   str(candidate_visual.get("concept_name", ""))))
            if re.search(pattern, searchable, re.I):
                title = candidate.title or ""
                is_concept = bool(re.search(r"\b(concept|definition|term|what is)\b", title, re.I))
                starts_with_term = bool(re.match(r"\s*(?:concept\s*:\s*)?" + pattern, title, re.I))
                candidates.append((0 if is_concept else 1 if starts_with_term else 2, index))
        if candidates:
            preferred_scene[acronym] = min(candidates)[1]
    covered = set()

    def learner_intro(term, meaning):
        # HTML attribute names are short names, not initialisms. Explain the
        # name and its job without calling it an "abbreviation" or "full name".
        if term.casefold() == "src":
            return ("Here, src is short for source. The src attribute tells the browser "
                    "which image file to load.")
        if term.casefold() == "href":
            return ("Here, href is short for hypertext reference. The href attribute "
                    "gives a link its destination.")
        if term.casefold() == "alt":
            return ("Here, alt is short for alternative text. The alt attribute gives "
                    "the image a text description for people who cannot see it.")
        contextual = {
            "html": "HTML stands for HyperText Markup Language, the language used to organize the content of a web page.",
            "css": "CSS stands for Cascading Style Sheets. Its rules control how web page elements look.",
            "http": "HTTP stands for Hypertext Transfer Protocol, the rules a browser uses to request a page from a web server.",
            "https": "HTTPS stands for Hypertext Transfer Protocol Secure. It protects browser-to-server communication with encryption.",
            "url": "URL stands for Uniform Resource Locator. It is the web address the browser uses to locate a page.",
            "uri": "URI stands for Uniform Resource Identifier. It identifies a resource; a URL also gives its location.",
            "vs code": "VS Code is short for Visual Studio Code, the code editor shown here.",
            "doctype": "DOCTYPE means Document Type Declaration. At the start of an HTML document, it asks the browser to use standards mode.",
        }
        return contextual.get(term.casefold(), f"{term} stands for {meaning}.")
    for scene_index, scene in enumerate(plan.scenes):
        visual = scene.visual if isinstance(scene.visual, dict) else {}
        # A next-lesson preview is closing content, even though it uses the
        # orientation role. Keep its spoken title, visible copy, and sourced
        # preview goals unchanged; do not run the opening abbreviation
        # sanitizer on only the narration/JSON half of the card.
        if visual.get("closing_statement") or visual.get("closing_kind") in {
            "summary", "next_lesson", "preview",
        }:
            steps = visual.get("desktop_steps")
            if isinstance(steps, list):
                visual["desktop_steps"] = [
                    step for step in steps
                    if not (isinstance(step, dict) and step.get("term_intro"))
                ]
            visual["acronym_cards"] = []
            visual["term_cards_materialized"] = True
            scene.visual = visual
            continue
        # Name technical ideas plainly in the opening. Their abbreviations
        # belong on the first teaching board where the learner can see them.
        is_opening = (getattr(scene, "kind", "") == "title" or
                      getattr(scene, "teaching_role", "") == "orientation")
        if is_opening:
            _sanitize_opening(scene, opening_replacements)
            continue
        # Summary / next-lesson boards may mention later vocabulary. That is
        # a preview, not a first-use teaching moment for this lesson, so do
        # not create term cards there.
        if visual.get("closing_statement") or visual.get("closing_kind") in {
            "summary", "next_lesson", "preview",
        }:
            # Older plans may already contain cards materialized before the
            # closing-scene guard was added. Remove those too, so rebuilding
            # a cached plan cannot put next-lesson terms into the recap.
            steps = visual.get("desktop_steps")
            if isinstance(steps, list):
                visual["desktop_steps"] = [
                    step for step in steps
                    if not (isinstance(step, dict) and step.get("term_intro"))
                ]
            visual["acronym_cards"] = []
            visual["term_cards_materialized"] = True
            scene.visual = visual
            continue
        text = scene.narration or ""
        if not text:
            continue
        original_text = text
        cards = []
        introductions = []
        for acronym, full_term in expansions.items():
            # Uppercase abbreviations stay case-sensitive, so a word such as
            # "I'd" cannot be mistaken for the HTML attribute abbreviation ID.
            flags = 0 if acronym.isupper() else re.I
            # A dot is also a boundary in ordinary prose, but not in a file
            # name. Do not turn ``index.html`` into a spoken expansion.
            acronym_pattern = r"(?<![A-Za-z0-9_.])" + re.escape(acronym) + r"(?![A-Za-z0-9_])"
            target_index = preferred_scene.get(acronym)
            if target_index is not None and scene_index < target_index and re.search(acronym_pattern, text, re.I):
                # A term may appear incidentally before the lesson actually
                # teaches it. Say the idea in plain language until its named
                # concept scene, where the abbreviation gets its own board.
                plain = {acronym.casefold(): {
                    "HTML": "web page language",
                    "DOCTYPE": "page declaration",
                    "VS Code": "the code editor",
                }.get(acronym, full_term)}
                scene.narration = _replace_opening_terms(scene.narration or "", plain)
                scene.title = _replace_opening_terms(scene.title or "", plain)
                scene.visual = _replace_opening_terms(visual, plain)
                visual = scene.visual
                text = scene.narration
                continue
            text = _normalize_first_abbreviation_intro(text, acronym, full_term)
            match = next((candidate for candidate in re.finditer(acronym_pattern, text, flags)
                          if not re.search(r"\bdot\s*$", text[:candidate.start()], re.I)), None)
            if not match and target_index == scene_index:
                spoken = learner_intro(acronym, full_term)
                cards.append({"term": acronym, "full_term": full_term, "spoken": spoken,
                              "_position": 0})
                introductions.append((0, spoken))
                covered.add(acronym)
                continue
            if not match:
                continue
            if acronym in covered:
                text = _strip_repeated_abbreviation_intro(text, acronym, full_term)
                continue
            authored_definition = next((sentence.strip() for sentence in
                re.split(r"(?<=[.!?])\s+", text)
                if re.search(acronym_pattern, sentence, flags) and
                re.search(re.escape(full_term), sentence, flags)), None)
            if authored_definition:
                cards.append({"term": acronym, "full_term": full_term,
                              "spoken": authored_definition, "authored": True,
                              "_position": match.start()})
                covered.add(acronym)
                continue
            # Keep the authored acronym and make the relationship explicit in
            # the same sentence: “Document Object Model (DOM)”.
            spoken = learner_intro(acronym, full_term)
            source_match = re.search(acronym_pattern, original_text, flags)
            position = source_match.start() if source_match else match.start()
            cards.append({"term": acronym, "full_term": full_term, "spoken": spoken,
                          "_position": position})
            introductions.append((position, spoken))
            covered.add(acronym)
        if introductions:
            text = " ".join(spoken for _position, spoken in sorted(introductions)) + " " + text
        scene.narration = text
        if cards:
            visual = scene.visual if isinstance(scene.visual, dict) else {}
            visual.setdefault("acronym_cards", []).extend(
                {key: value for key, value in card.items() if not key.startswith("_")}
                for card in sorted(cards, key=lambda item: item.get("_position", 0))
            )
            scene.visual = visual


def expand_command_terms(plan, extra_terms=None):
    """Explain common terminal commands on their first spoken use."""
    terms = {**COMMAND_EXPANSIONS, **(extra_terms or {})}
    covered = set()
    for scene in plan.scenes:
        visual = scene.visual if isinstance(scene.visual, dict) else {}
        if visual.get("closing_statement") or visual.get("closing_kind") in {
            "summary", "next_lesson", "preview",
        }:
            continue
        is_opening = (getattr(scene, "kind", "") == "title" or
                      getattr(scene, "teaching_role", "") == "orientation")
        if is_opening:
            _sanitize_opening(scene, _OPENING_COMMAND_WORDS)
            continue
        if visual.get("closing_statement") or visual.get("closing_kind") in {
            "summary", "next_lesson", "preview",
        }:
            continue
        text = scene.narration or ""
        if not text:
            continue
        cards = []
        introductions = []
        for command, (meaning, relation) in terms.items():
            pattern = r"(?<![A-Za-z0-9])" + re.escape(command) + r"(?![A-Za-z0-9])"
            if command in covered:
                text = _strip_repeated_command_gloss(text, command, meaning)
                continue
            match = re.search(pattern, text, re.I)
            if not match or not _is_command_reference(text, command, match):
                continue
            authored_explanation = _AUTHORED_COMMAND_EXPLANATIONS.get(command)
            if authored_explanation and re.search(authored_explanation, text, re.I):
                # The manuscript already teaches what this command does.
                # Repeating a stock "before we run..." definition made the
                # narration sound scripted and duplicated the visible demo.
                covered.add(command)
                continue
            # Collect introductions first, then add them once in command order.
            # This prevents several commands in one scene from being prepended
            # in reverse order and keeps the teacher's explanation natural.
            if relation == "stands for":
                spoken = f"{command} stands for {meaning}."
            elif relation == "does":
                spoken = f"`{command}` {meaning}."
            else:
                spoken = f"{command} means {meaning}."
            # Do not prepend the same teaching sentence if a caller invokes
            # this normalizer more than once while rebuilding a plan.
            if re.search(re.escape(spoken), text, re.I):
                covered.add(command)
                continue
            introductions.append(spoken)
            cards.append({"term": command, "meaning": meaning, "spoken": spoken})
            covered.add(command)
        if introductions:
            text = " ".join(introductions) + " " + text
        scene.narration = text
        if cards:
            visual = scene.visual if isinstance(scene.visual, dict) else {}
            visual.setdefault("command_cards", []).extend(cards)
            scene.visual = visual


def _is_command_reference(text, command, match=None):
    """Reject ordinary prose that happens to contain a shell command name.

    Some command names are common English verbs (``touch``, ``copy``, ``move``).
    Only teach a command when the narration gives it an action or definition in
    the current sentence. A code-formatted mention of a later step is not enough;
    this prevents command cards from appearing before the command is shown.
    """
    text = str(text or "")
    match = match or re.search(
        r"(?<![A-Za-z0-9])" + re.escape(command) + r"(?![A-Za-z0-9])",
        text, re.I,
    )
    if not match:
        return False
    start, end = match.span()
    before = text[max(0, start - 96):start].rstrip(" `")
    after = text[end:min(len(text), end + 128)].lstrip(" `,;:–-\t")

    # Do not introduce a command card for a promise to use the command later.
    # Otherwise `pwd` can be taught during the preceding `cd` scene, before
    # either the command or its output is on screen.
    if re.match(r"(?:will\b|next\b|later\b|in (?:the )?next\b|in a later\b)", after, re.I):
        return False

    # A code-formatted name alone is not enough: it may only be a reference to
    # a later step. Require an action cue or a definition in the same sentence.
    if re.search(r"\b(?:run|type|enter|execute|use|using|command|terminal)\b[^.!?;:]{0,64}$",
                 before, re.I):
        return True
    if re.match(r"(?:command|in the terminal|at the prompt)\b", after, re.I):
        return True
    if re.match(
        r"(?:stands? for|means?|(?:is|are)\s+(?:short for|the\s+list\s+command)|"
        r"short for|lists?|prints?|creates?|makes?|changes?|moves?|copies?|"
        r"removes?|searches?|displays?|confirms?)\b",
        after, re.I,
    ):
        return True
    return False


def _terminal_command_is_visible(scene, command):
    """Return true only when a rendered terminal action executes the command."""
    visual = getattr(scene, "visual", None)
    if not isinstance(visual, dict):
        return False
    values = []

    def collect(value):
        if isinstance(value, str):
            values.append(value)
        elif isinstance(value, dict):
            for key, child in value.items():
                if str(key).casefold() in {
                    "run", "command", "commands", "terminal_run", "terminal_commands",
                }:
                    collect(child)
        elif isinstance(value, (list, tuple)):
            for child in value:
                collect(child)

    collect(visual.get("desktop_steps") or [])
    collect(visual.get("terminal_run") or visual.get("terminal_commands") or [])
    command_pattern = re.compile(
        r"(?<![A-Za-z0-9_])" + re.escape(command) + r"(?=\s|$)", re.I
    )
    return any(command_pattern.search(value.strip()) for value in values)


def sanitize_command_term_artifacts(scene):
    """Remove generated command glosses that have no matching terminal demo.

    This also cleans older cached Lesson 2 plans where the word "touch" was
    mistaken for the shell command and materialized as a definition card.
    """
    visual = getattr(scene, "visual", None)
    if not isinstance(visual, dict):
        return
    steps = visual.get("desktop_steps")
    if not isinstance(steps, list):
        return
    cards = visual.get("command_cards", []) or []
    invalid = {
        str(card.get("term", "")).strip(): str(card.get("spoken", "")).strip()
        for card in cards
        if isinstance(card, dict)
        and card.get("term")
        and not _terminal_command_is_visible(scene, str(card["term"]))
    }
    if not invalid:
        return

    visual["command_cards"] = [
        card for card in cards
        if not isinstance(card, dict)
        or _terminal_command_is_visible(scene, str(card.get("term", "")))
    ]
    cleaned_steps = []
    removed_speech = []
    for step in steps:
        if not isinstance(step, dict):
            cleaned_steps.append(step)
            continue
        speech = str(step.get("say", "")).strip()
        title = str((step.get("card") or {}).get("t", ""))
        stale_term = next((term for term in invalid
                           if step.get("term_intro") and
                           (term.casefold() in title.casefold()
                            or speech.casefold().startswith(term.casefold() + " means ")
                            or speech.casefold().startswith(term.casefold() + " stands for "))), None)
        if stale_term:
            if speech:
                removed_speech.append(speech)
            continue
        cleaned_steps.append(step)
    visual["desktop_steps"] = cleaned_steps

    narration = str(getattr(scene, "narration", "") or "")
    for term, spoken in invalid.items():
        if spoken:
            narration = re.sub(re.escape(spoken) + r"\s*", "", narration,
                               flags=re.I)
    for spoken in removed_speech:
        if spoken and spoken not in invalid.values():
            narration = re.sub(re.escape(spoken) + r"\s*", "", narration,
                               flags=re.I)
    scene.narration = re.sub(r"\s+", " ", narration).strip()
    scene.visual = visual


def materialize_term_cards(plan):
    """Put first-use term explanations into the same animated step timeline.

    ``expand_acronyms`` and ``expand_command_terms`` operate on the learner
    narration.  Authored desktop steps are usually built a little earlier,
    so changing narration alone can make the voice explain a term while the
    screen has already moved to the editor or terminal.  This function turns
    those collected cards into a real lesson-studio beat immediately before
    the existing steps.

    Both the legacy ``op`` step format and the current ``win``/``card`` format
    are supported.  The function is intentionally idempotent so rebuilding a
    storyboard cannot add the same visual card repeatedly.
    """
    icon_glyphs = {
        "HTML": "🌐", "CSS": "🎨", "JS": "⌘", "JSX": "⌘", "TS": "⌘",
        "TSX": "⌘", "API": "🔌", "HTTP": "🌐", "HTTPS": "🔒",
        "URL": "🔗", "URI": "🔗", "DNS": "🌍", "DOM": "🌳",
        "JSON": "📄", "SQL": "🗃️", "CSV": "📊", "CLI": "⌨️",
        "UI": "🖥️", "UX": "👤", "IDE": "💻", "VS Code": "💻",
        "DOCTYPE": "📄", "href": "🔗", "src": "📎", "alt text": "🖼️",
        "pwd": "📍", "ls": "📁", "cd": "➡️", "mkdir": "📁",
        "touch": "📄", "cp": "📄", "mv": "📦", "rm": "🗑️",
        "cat": "📖", "grep": "🔎", "echo": "📣", "pip": "📦",
        "AI": "✨", "YAML": "⚙️", "ARIA": "♿", "ASCII": "🔤",
        "CNAME": "🌍", "GUI": "🖥️", "RBAC": "🔒", "PNG": "🖼️",
        "JPEG": "🖼️", "AVIF": "🖼️", "WCAG": "♿", "XSS": "🛡️",
        "CSRF": "🛡️", "TLS": "🔒", "OWASP": "🛡️", "TLD": "🌍",
        "ID": "🏷️", "CI/CD": "⚙️", "CORS": "🔒", "JWT": "🔒",
        "REST": "🔌", "SDK": "🧰", "SSH": "🔒", "DB": "🗃️",
        "DBMS": "🗃️", "CRUD": "🗃️", "ORM": "🗃️", "OOP": "🧩",
        "TDD": "🧪", "BDD": "🧪", "DRY": "♻️", "NPM": "📦",
        "MVP": "🚀", "SPA": "🌐", "PWA": "📱", "SSR": "🖥️",
        "CSR": "🌐", "CDN": "🌍", "TCP/IP": "🌐", "href": "🔗",
        "src": "📎", "working directory": "📁",
    }

    # Keep the most visible L002 abbreviation icons as real Unicode symbols.
    icon_glyphs.update({
        "HTML": "\U0001F310",
        "DOCTYPE": "\U0001F4C4",
        "UTF-8": "\U0001F524",
    })

    cp1252_bytes = {}
    for byte in range(256):
        try:
            character = bytes([byte]).decode("cp1252")
        except UnicodeDecodeError:
            character = chr(byte)
        cp1252_bytes.setdefault(character, byte)
        cp1252_bytes.setdefault(chr(byte), byte)

    def icon_for(term):
        value = icon_glyphs.get(str(term).strip(), "🔹")
        raw = bytearray()
        try:
            for character in value:
                if character in cp1252_bytes:
                    raw.append(cp1252_bytes[character])
                else:
                    raw.extend(character.encode("utf-8"))
            repaired = raw.decode("utf-8")
            return repaired if any(ord(character) > 127 for character in repaired) else value
        except (UnicodeDecodeError, UnicodeEncodeError):
            return value

    def visible_strings(value):
        """Collect on-screen copy without mixing in narration or audio metadata."""
        if isinstance(value, dict):
            return " ".join(
                visible_strings(child)
                for key, child in value.items()
                if str(key).casefold() not in {
                    "say", "spoken", "narration", "voice", "transcript",
                    "term_cards", "acronym_cards", "command_cards",
                }
            )
        if isinstance(value, (list, tuple)):
            return " ".join(visible_strings(child) for child in value)
        return value if isinstance(value, str) else ""

    def shown_in_current_design(scene, steps, term, full_term):
        visual = scene.visual if isinstance(scene.visual, dict) else {}
        payload = {
            "visual": {key: value for key, value in visual.items()
                       if key not in {"desktop_steps", "term_cards", "acronym_cards", "command_cards"}},
            "steps": [{key: value for key, value in step.items()
                       if key not in {"say", "spoken"}}
                      for step in steps if isinstance(step, dict)],
        }
        visible = visible_strings(payload)
        term_pattern = r"(?<![A-Za-z0-9_])" + re.escape(str(term)) + r"(?![A-Za-z0-9_])"
        term_flags = 0 if str(term).isupper() else re.I
        return bool(
            re.search(term_pattern, visible, term_flags)
            and re.search(re.escape(str(full_term)), visible, re.I)
        )

    def remove_spoken_phrase(source, phrase):
        source = str(source or "")
        phrase = re.sub(r"\s+", " ", str(phrase or "")).strip()
        if not source or not phrase:
            return source
        pattern = re.escape(phrase).replace(r"\ ", r"\s+")
        result = re.sub(pattern, " ", source, count=1, flags=re.I)
        result = re.sub(r"\s+([,;:.!?])", r"\1", result)
        result = re.sub(r"([.!?])\s*([.!?])", r"\1", result)
        return re.sub(r"\s{2,}", " ", result).strip()

    for scene in plan.scenes:
        visual = scene.visual if isinstance(scene.visual, dict) else {}
        if visual.get("closing_statement") or visual.get("closing_kind") in {
            "summary", "next_lesson", "preview",
        }:
            steps = visual.get("desktop_steps")
            if isinstance(steps, list):
                visual["desktop_steps"] = [
                    step for step in steps
                    if not (isinstance(step, dict) and step.get("term_intro"))
                ]
            visual["acronym_cards"] = []
            visual["term_cards_materialized"] = True
            scene.visual = visual
            continue
        if visual.get("term_cards_materialized"):
            continue
        cards = []
        for card in visual.get("acronym_cards", []) or []:
            term = str(card.get("term", "")).strip()
            full_term = str(card.get("full_term", "")).strip()
            if not term or not full_term:
                continue
            values = [f"{icon_for(term)}  {term} = {full_term}"]
            context = ACRONYM_CARD_CONTEXT.get(term)
            if context:
                values.append(context)
            cards.append({
                "heading": f"{icon_for(term)} {full_term} ({term})",
                "values": values,
                "spoken": card.get("spoken") or (
                    f"{term} stands for {full_term}."
                ),
                "term": term,
                "full_term": full_term,
                "card_kind": "abbr",
                "authored": bool(card.get("authored")),
            })
        for card in visual.get("command_cards", []) or []:
            term = str(card.get("term", "")).strip()
            meaning = str(card.get("meaning", "")).strip()
            if not term or not meaning:
                continue
            relation = COMMAND_EXPANSIONS.get(term, (meaning, "means"))[1]
            spoken = card.get("spoken") or (
                f"{term} stands for {meaning}."
                if relation == "stands for" else
                f"`{term}` {meaning}."
                if relation == "does" else
                f"{term} means {meaning}."
            )
            cards.append({
                "heading": f"{icon_for(term)} Command: {term}",
                "values": [f"{icon_for(term)}  {term} = {meaning}"],
                "spoken": spoken,
            })
        if not cards:
            continue

        steps = visual.get("desktop_steps")
        if not isinstance(steps, list):
            # Non-manuscript scenes do not always materialize their role-based
            # steps until the render loop. Resolve them here so the term card
            # cannot be lost between storyboard export and capture.
            try:
                from .desktop_lesson import desktop_steps
                steps = desktop_steps(scene)
            except Exception:
                steps = []
            if not steps:
                continue
            visual["desktop_steps"] = steps

        # The browser/server template already places URL on the address bar
        # beat and HTTP on the moving request arrow.  Don't insert separate
        # acronym cards before that visual sequence; doing so makes the voice
        # define HTTP long before the learner sees the request.
        browser_server_speech = "\n".join(
            str((step.get("data") or {}).get("say") or step.get("say") or "")
            for step in steps if step.get("tpl") == "browser-server"
        )
        if browser_server_speech:
            cards = [
                card for card in cards
                if not (
                    card.get("card_kind") == "abbr"
                    and re.search(
                        r"(?<![A-Za-z0-9_.])" + re.escape(str(card.get("term") or ""))
                        + r"(?![A-Za-z0-9_])",
                        browser_server_speech,
                        0 if str(card.get("term") or "").isupper() else re.I,
                    )
                    and re.search(re.escape(str(card.get("full_term") or "")),
                                  browser_server_speech, re.I)
                )
            ]
        if not cards:
            visual["term_cards_materialized"] = True
            scene.visual = visual
            continue

        # A short label alone is not a definition. Keep the term card unless
        # the current design visibly shows both the abbreviation and its full
        # meaning together (for example, an authored "HTML = ..." board).
        cards = [
            card for card in cards
            if card.get("card_kind") != "abbr" or card.get("authored")
            or not card.get("full_term") or not shown_in_current_design(
                scene, steps, card.get("term", ""), card.get("full_term", "")
            )
        ]

        # Keep related acronym definitions together on one readable board.
        # This avoids a succession of isolated definition cards interrupting
        # the concept being taught. Two terms fit comfortably with their uses.
        acronym_cards = [card for card in cards
                         if card.get("card_kind") == "abbr" and not card.get("authored")]
        if len(acronym_cards) > 1:
            grouped = []
            for start in range(0, len(acronym_cards), 2):
                group = acronym_cards[start:start + 2]
                if len(group) == 1:
                    grouped.extend(group)
                    continue
                terms = [card["term"] for card in group]
                title = "Browser and server" if set(terms) == {"URL", "HTTP"} else "Key terms: " + " and ".join(terms)
                grouped.append({
                    "heading": title,
                    "values": [value for card in group for value in card["values"]],
                    "spoken": " ".join(card["spoken"] for card in group),
                    "card_kind": "abbr",
                    "authored": any(card.get("authored") for card in group),
                })
            cards = (
                [card for card in cards if card.get("card_kind") == "abbr" and card.get("authored")]
                + grouped
                + [card for card in cards if card.get("card_kind") != "abbr"]
            )

        if not cards:
            visual["term_cards_materialized"] = True
            scene.visual = visual
            continue

        is_new_format = bool(steps) and not steps[0].get("op") and any(
            key in steps[0] for key in ("win", "hero", "card", "run", "tpl", "xw")
        )
        intro_steps = []
        inserted_speech = []
        for card in cards:
            if card.get("authored"):
                # Keep a manuscript's authored explanation in its original
                # narration beat, but turn the matching visual board into the
                # same full-name term card used for generated explanations.
                matched = False
                for step in steps:
                    cue = str(step.get("say", ""))
                    if (not re.search(r"(?<![A-Za-z0-9_.])" + re.escape(card["term"]) + r"(?![A-Za-z0-9_])", cue,
                                      0 if card["term"].isupper() else re.I) or
                            not re.search(re.escape(card["full_term"]), cue, re.I)):
                        continue
                    if step.get("op") == "board":
                        # A manuscript-authored board may already contain a
                        # richer explanation and a subject-specific example.
                        # Keep that content; the generated term card is only a
                        # fallback when the authored board has no visible copy.
                        if not step.get("heading"):
                            step["heading"] = card["heading"]
                        if not step.get("values"):
                            step["values"] = card["values"]
                        step["card_kind"] = "abbr"
                        step["term_intro"] = True
                        matched = True
                        break
                    existing_card = step.get("card")
                    if isinstance(existing_card, dict):
                        # Retain the authored example, full name, and learner
                        # explanation already designed for this concept.
                        existing_card["k"] = "abbr"
                        existing_card.setdefault("t", card["heading"])
                        existing_card.setdefault("r", card["values"])
                        step["term_intro"] = True
                        matched = True
                        break
                if matched:
                    continue
            if is_new_format:
                intro_steps.append({
                    "win": "lb",
                    "card": {"k": "abbr", "t": card["heading"], "r": card["values"]},
                    "show": "all",
                    "say": card["spoken"],
                    "term_intro": True,
                })
                inserted_speech.append(card["spoken"])
            else:
                intro_steps.append({
                    "op": "board",
                    "heading": card["heading"],
                    "values": card["values"],
                    "card_kind": card.get("card_kind", "def"),
                    "say": card["spoken"],
                    "term_intro": True,
                })
                inserted_speech.append(card["spoken"])
        if inserted_speech:
            # Put each standalone term card on the exact spoken beat, then
            # remove that same sentence from the example actions that follow.
            # This prevents an abbreviation card from playing over unrelated
            # code and avoids repeating its definition after the transition.
            remaining_narration = str(scene.narration or "")
            card_beats = []
            for spoken in inserted_speech:
                card_beats.append(spoken)
                remaining_narration = remove_spoken_phrase(remaining_narration, spoken)
            scene.narration = " ".join([*card_beats, remaining_narration]).strip()
            for step in steps:
                if not isinstance(step, dict) or not step.get("say"):
                    continue
                for spoken in inserted_speech:
                    step["say"] = remove_spoken_phrase(step.get("say"), spoken)
        visual["desktop_steps"] = intro_steps + steps
        visual["term_cards_materialized"] = True
        scene.visual = visual

    # Some authored planners emit semantic operations instead of final
    # renderer actions. Compile any remaining operations only after term cards
    # have been placed, so definitions can update the matching visible card.
    from .lesson_action_compiler import compile_authored_operations
    for scene in plan.scenes:
        visual = scene.visual or {}
        steps = visual.get("desktop_steps") or []
        if (steps and not visual.get("operation_actions_compiled")
                and any(isinstance(step, dict) and "op" in step for step in steps)):
            visual["desktop_steps"] = compile_authored_operations(scene, steps)
            visual["desktop_steps_authoritative"] = True
            visual["operation_actions_compiled"] = True
            scene.visual = visual


def glossary_definitions(lines):
    """Read concise reviewed glossary entries from a lesson manuscript."""
    entries = {}
    boilerplate = (
        "is treated as a practical design or implementation concept",
        "the emphasis is on observable behaviour, correct terminology",
        "this concept concerns",
    )
    for line in lines:
        if isinstance(line, dict):
            term = str(line.get("term", "")).strip()
            definition = str(line.get("definition", "")).strip()
            separator = ":" if term and definition else ""
        else:
            term, separator, definition = str(line).partition(":")
        if (separator and 1 <= len(term.split()) <= 4 and 4 <= len(definition.split()) <= 35
                and not any(phrase in definition.casefold() for phrase in boilerplate)):
            meaning = definition.strip()
            meaning = re.sub(r"^" + re.escape(term.strip()) + r"\s+", "", meaning, flags=re.I)
            if meaning:
                entries[term.strip()] = meaning[:1].upper() + meaning[1:]
    return entries


def attach_terms(plan, extra_definitions=None):
    """Explain each selected term once, then give the renderer its label and cue."""
    covered = {entry["term"] for scene in plan.scenes for entry in scene.visual.get("term_cards", [])}
    for scene in plan.scenes:
        if scene.kind!="teaching" or scene.teaching_role not in ("explain","worked_example","orientation","misconception"):
            continue
        if scene.title == "What you will learn":
            continue
        text=scene.narration
        matches=[]
        for term,definition in {**DEFINITIONS, **(extra_definitions or {})}.items():
            if term in covered:
                continue
            ending = r"s?(?!\w)" if term=="relative path" else r"(?!\w)"
            match=re.search(r"(?<!\w)"+re.escape(term)+ending,text,re.I)
            if match:
                matches.append((match.start(),term,definition))
        if not matches:
            continue
        chosen=sorted(matches)[:2]
        # Keep the original sentence intact so authored browser cues still match.
        for start,term,definition in reversed(chosen):
            if scene.visual.get("desktop_steps") or scene.visual.get("actions"):
                continue  # Authored speech is timed to the actions.
            if definition.rstrip(".").casefold() in text.casefold():
                continue
            end=re.search(r"[.!?](?=\s|$)",text[start:])
            offset = start + end.end() if end else len(text)
            sentence = text[start:offset]
            if re.match(re.escape(term) + r"\s+(?:is|means|refers to|stands for)\b", sentence, re.I):
                continue
            explanation = definition[0].lower() + definition[1:]
            punctuation = "" if end else "."
            text = text[:offset] + f"{punctuation} {term} means {explanation}" + text[offset:]
        scene.narration=text
        scene.visual["term_cards"]=[{"term":term,"definition":definition} for _,term,definition in chosen]
        covered.update(term for _,term,_ in chosen)

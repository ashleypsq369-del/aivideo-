"""Build narrated manuscript examples when a stock board is too generic."""
import re
from html import escape

# These drawings have a precise meaning. A mention elsewhere in the script
# (for example, "index" in a database lesson) cannot establish that meaning.
SPECIALIZED = {
    "bm": r"box model|^(content|padding|border|margin)$",
    "cas": r"selector|properties and values|inheritance|cascade|specificity",
    "gd": r"grid|tracks|fr units|minmax|auto.fit",
    "fw": r"flex|main/cross axis|alignment|wrapping",
    "dl": r"DOM tree|document object model",
    "lm": r"landmark|header/nav/main/footer|document outline",
    "pt": r"file paths?|relative paths?", "bs": r"box.sizing",
    "ct": r"contrast", "sl": r"script loading",
    "bs_model": r"browser/server|client/server",
}
GENERIC = {"f", "net", "cy", "ar", "tr", "gt", "cg", "bc"}
STOP = {"and", "the", "with", "use", "using", "for", "this", "that", "are", "can"}


def words(text):
    return set(re.findall(r"[a-z0-9]+", text.casefold())) - STOP


def example_steps(scene, pack, actions):
    """Return a replacement only for a scene whose selected board needs one."""
    diagrams = [d for a in actions for d in
                (a.get("bd") or ([a["diagram"]] if a.get("diagram") else []))]
    topic = scene.title.removeprefix("Concept: ").strip()
    cards = [a["card"] for a in actions if a.get("card")]
    plain_definition = (scene.teaching_role == "explain" and cards
                        and all(c.get("k") == "def" and not c.get("figure") for c in cards)
                        and not any(a.get(k) for a in actions for k in ("code", "svg", "tool", "run", "br")))
    if not plain_definition and not any(d[0] in GENERIC or
               (d[0] in SPECIALIZED and not re.search(SPECIALIZED[d[0]], topic, re.I))
               for d in diagrams):
        return []
    script = pack.get("teaching_script", {})
    concept = next((c for c in script.get("part_b_concepts", [])
                    if c["name"].casefold() == topic.casefold()), {})
    meaning = concept.get("definition") or scene.narration
    # Keep complete sentences on screen. The voice reads the same words.
    phases = []
    def add(label, text, sample=None):
        for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z])", text.strip()):
            if not sentence:
                continue
            card = {"k": "ex" if sample else "def", "t": escape(topic),
                    "r": [escape(sentence)]}
            if sample:
                card["figure"] = {"file": label, "lines": sample}
            phases.append({"win": "lb", "card": card, "show": "all", "say": sentence})
    add(topic, meaning)
    demo = script.get("part_c_demo") or {}
    for label, sample, explanation in worked_phases(topic, demo.get("language") or ""):
        add(label, explanation, sample)
    code = (demo.get("code") or "").splitlines()
    keys = words(topic)
    detail = words(meaning) - {"project","lesson","example","code","data"}
    hits = [(5 * len(keys & words(line)) + len(detail & words(line)), i) for i, line in enumerate(code)]
    score, index = max(hits, default=(0, 0))
    if score >= 3 and code and len(code[index]) <= 130:
        excerpt = code[max(0,index-1):index+2]
        excerpt = [line for line in excerpt if line.strip() and len(line)<=130]
        add(demo.get("language") or "Lesson example",
            f"Look at this part of the lesson example.", excerpt)
    if not any("figure" in step["card"] for step in phases):
        # Keep the lesson context explicit when the sample doesn't name the
        # concept. Never present the first line as evidence that proves it.
        import textwrap
        excerpt = [line for line in code if line.strip()][:3]
        if excerpt:
            sample = [part for line in excerpt for part in textwrap.wrap(line, 62)]
            for start in range(0, len(sample), 5):
                add("Project example", f"Here is the example from {pack['title']}."
                    if not start else "Follow the next part of the same example.", sample[start:start+5])
    # Use the manuscript's own diagnostic evidence and correction when relevant.
    pairs = [(e.get("error",""), e.get("response","")) for e in pack.get("common_errors", [])]
    matches = [(len(keys & words(err)), err, fix) for err, fix in pairs if err and fix]
    count, err, fix = max(matches, default=(0,"",""))
    if count:
        add(topic, err)
        add(topic, fix)
    return phases
def worked_phases(topic, language):
    """Small observable examples selected by concept, independent of lesson number."""
    t = topic.casefold()
    python = language.casefold() in {"py", "python"}
    if t in {"while", "iteration", "loop control", "range"}:
        src = ["n = 0", "while n < 2:", "    n += 1"] if python else ["let n = 0;", "while (n < 2) {", "  n += 1;", "}"]
        if t == "range":
            src = ["for n in range(2):", "    print(n)"]
            return [("Python", src, "range starts at zero and stops before two."),
                    ("Console", ["> 0", "> 1"], "The loop prints zero, then one. Two is the stopping point.")]
        return [("Loop", src, "Start with zero. The condition is true, so the body runs."),
                ("Variable trace", ["n     condition", "0     true", "1     true", "2     false"], "Each pass adds one. When the value reaches two, the condition becomes false and the loop stops.")]
    if t in {"functions","function declarations","def","parameters","return","pure functions"}:
        src = ["def double(n):", "    return n * 2", "result = double(3)"] if python else ["function double(n) {", "  return n * 2;", "}", "const result = double(3);"]
        return [("Function call",src,"Follow the call with three as its argument. Inside this function, the parameter n has the value three."),
                ("Debugger • return value",["n          3","n * 2      6","result     6"],"The function returns six. The caller stores that value in result.")]
    ops = {"map":("map(n => n * 2)", "[4, 8, 12]"), "filter":("filter(n => n > 3)", "[4, 6]"),
           "find":("find(n => n > 3)", "4"), "some/every":("every(n => n > 3)", "false"),
           "reduce":("reduce((sum, n) => sum + n, 0)", "12")}
    if t in ops:
        call, result = ops[t]
        return [("JavaScript",["const values = [2, 4, 6];",f"values.{call}"],f"Start with the values two, four and six. Apply {t.split('/')[ -1]} to that collection."),
                ("Console", [result], {"map":"Each value doubles. The new array contains four, eight and twelve.",
                 "filter":"Only four and six pass the test, so the result contains those two values.",
                 "find":"Four is the first value above three. The search stops there.",
                 "some/every":"Two fails the test, so every returns false.",
                 "reduce":"The running sum moves from zero to two, then six, then twelve."}[t])]
    if t == "required":
        return [("Form preview",["Email", "", "Submit"],"Try submitting with the required Email field empty. The browser asks you to fill it in."),
                ("Form preview",["Email", "learner@example.org", "Submit"],"Enter an email address. The field now passes the required-value check.")]
    if t in {"form","label","accessible form controls","name/value","form submission","submission","form events","click/input/submit","controlled inputs","form state"}:
        return [("Form preview",["Email", "│ learner@example.org", "[ Submit ]"],"In this example, the Email label identifies the field. Type an address into the field."),
                ("Submitted fields",["name     email","value    learner@example.org"],"On submission, the field name identifies which value the form sends.")]
    if t in {"request/response","http methods","fetch","http client","requests","headers","http lifecycle","server data fetching","rate limits","rate handling"}:
        limited = "rate" in t
        return [("Network inspector • request",["GET /items HTTP/1.1","Accept: application/json"],"The client asks for the items resource and requests a JSON response."),
                ("Network inspector • response",["429 Too Many Requests","Retry-After: 60"] if limited else ["200 OK","Content-Type: application/json",'{"items": []}'],
                 "The server limits the request. Retry-After tells the client to wait sixty seconds." if limited else "The server replies with status two hundred. The response body contains an empty list of items.")]
    if t in {"working tree","incremental change","push/pull"}:
        return [("Terminal",["$ git status --short"," M notes.txt"],"The status output shows a change in the working tree."),
                ("Terminal",["$ git add notes.txt","$ git commit -m \"Update notes\"","$ git push"],"Stage the edit, commit it, then push the committed change to the remote repository.")]
    if t in {"indexes", "subqueries"}:
        if t == "indexes":
            return [("SQL", ["CREATE INDEX orders_customer ON orders(customer_id);"],
                     "An index keeps the search key alongside references to matching rows."),
                    ("Index entries",["customer_id    row references","12    4, 7","29    2"],
                     "For customer twelve, the index points to rows four and seven. The database can use those references to find the orders.")]
        return [("SQL",["SELECT name FROM customers","WHERE id IN (SELECT customer_id FROM orders);"],
                 "Read the inner query first. It supplies the customer identifiers found in orders."),
                ("Query result",["customer    has an order","Amina    yes","Luis    no"],
                 "If Amina has placed an order and Luis has not, the outer query returns only Amina's name.")]
    if t in {"gap", "breakpoints", "media queries","minmax","auto-fit"}:
        return [("Layout preview",["wide","Notes","Projects","Contact"],"At a wide viewport, the three items fit side by side with space between them."),
                ("Layout preview",["narrow","Notes","Projects","Contact"],
                 "At a narrow viewport, this responsive layout stacks the items. The gap still separates each pair.")]
    if t in {"textcontent","createelement","append","element references","classlist","dom tree","component tree","children"}:
        return [("Document tree",["main","  section","    h2  Projects"],"In this example, a section inside main contains a heading."),
                ("Document tree",["main","  section","    h2  Projects","    p   New project"],"Appending a paragraph to the section makes it another child, alongside the heading.")]
    if t in {"lists","arrays","slicing"}:
        return [("Index entries",["index    value","0    red","1    green","2    blue"],"Each item has a position. The first position is zero."),
                ("Console",["colors[1]", "green"],"Read position one to get the second item, green.")]
    return []

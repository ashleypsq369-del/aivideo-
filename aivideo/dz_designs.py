"""DZ design stage – Python bridge between scene data and the v18 design templates.

This module provides two things:

1. DZ_REGISTRY – the authoritative mapping of design ID → lesson subjects,
   slots, and beat narrations.  Extracted directly from DZ.register() calls
   in ai_studio_designs_v18.html.

2. steps_for_design(design_id, scene, overrides) – returns a list of step
   dicts with {dz:{frag, fills, beat}, say, w} that desktop_stage.py can
   pass to pack_capture / the DZ runtime.

Usage from desktop_lesson.py dispatcher:
    from .dz_designs import steps_for_design, design_for_scene
    if design_id := design_for_scene(scene):
        return steps_for_design(design_id, scene)

The DZ runtime in ai_studio_designs_v18.html handles:
  - DZ.mount(id, fills)   – clones the <template id="dXX"> into #dz
  - DZ.beat(n)            – reveals elements up to beat n
  - step() override       – plays dz:{frag,fills,beat} steps in sequence
"""

from __future__ import annotations
import re
from typing import Any

from .design_registry import canonical_design_id, legacy_design_id


def _clean_template_text(value: Any) -> Any:
    """Repair common mojibake before a value reaches the rendered card."""
    if not isinstance(value, str):
        return value
    return (value.replace("\ufffd", " - ")
                 .replace("â€”", "–")
                 .replace("â€“", "–")
                 .replace("â€¦", "…")
                 .replace("Â·", "·"))

# ---------------------------------------------------------------------------
# Registry – extracted from DZ.register() calls in v18
# Each entry: id, lessons, slots (k→default), beats (i, el, say, pause)
# ---------------------------------------------------------------------------

DZ_REGISTRY: dict[str, dict] = {

    # ── Web Foundations ────────────────────────────────────────────────────

    "d-01": {
        "name": "HTTP request and response",
        "lessons": ["L001","L034","L036","L054","L061","L020"],
        "subjects": ["http","request","response","server","browser","fetch","api"],
        "slots": {
            "url":            "codelaunch.dev",
            "method":         "GET",
            "path":           "/index.html",
            "status":         "200 OK · HTML",
            "render_content": "Hello World",
        },
        "beats": [
            {"i":0,"say":"You type a web address, and your browser prepares a request."},
            {"i":1,"say":"The request travels across the internet to the web server."},
            {"i":2,"say":"The server receives the request and finds the file."},
            {"i":3,"say":"It sends the response back – status 200, with the HTML attached."},
            {"i":4,"say":"Your browser reads the HTML and renders the page you see."},
        ],
    },

    "d-02": {
        "name": "DNS lookup",
        "lessons": ["L020","L080"],
        "subjects": ["dns","domain","ip","address","resolver","lookup"],
        "slots": {"domain":"codelaunch.dev","ip":"104.21.0.1"},
        "beats": [
            {"i":0,"say":"Your browser asks: what is this domain's IP address?"},
            {"i":1,"say":"A DNS resolver receives the question and checks its records."},
            {"i":2,"say":"The authoritative server answers with the IP address."},
            {"i":3,"say":"Your browser connects to that IP over HTTPS."},
        ],
    },

    "d-03": {
        "name": "HTML skeleton",
        "lessons": ["L002","L006","L009"],
        "subjects": ["html","head","body","structure","skeleton","doctype","title"],
        "slots": {"doctype_line":"", "html_open":"<html>", "title_line":"",
                  "head_elements":[], "body_elements":[]},
        "beats": [
            {"i":0,"say":"One html element wraps the whole document."},
            {"i":1,"say":"Inside html, the head section holds information about the page – the browser reads it, but users never see it."},
            {"i":2,"say":"The title tag goes inside head – it sets the text in the browser tab."},
            {"i":3,"say":"The body section holds everything users actually see on screen."},
            {"i":4,"say":"Headings, paragraphs, images – all visible content goes inside body."},
            {"i":5,"say":"Remember: head equals invisible metadata. Body equals everything visible."},
        ],
    },

    "d-04": {
        "name": "Tag anatomy",
        "lessons": ["L002","L007"],
        "subjects": ["tag","opening","closing","attribute","anatomy","element"],
        "slots": {"tag_name":"h1","content":"Hello World","attr_name":"src","attr_value":"photo.jpg"},
        "beats": [
            {"i":0,"say":"A tag pair wraps content between opening and closing tags."},
            {"i":1,"say":"The opening tag starts the element, the closing tag ends it. The slash signals the closing tag."},
            {"i":2,"say":"Some elements are self-closing – they have no content."},
            {"i":3,"say":"Attributes live inside the opening tag and add extra information."},
            {"i":4,"say":"Forgetting the forward slash in the closing tag is the most common HTML mistake."},
        ],
    },

    "d-05": {
        "name": "Folder tree and terminal",
        "lessons": ["L001","L003","L008","L029","L041","L056"],
        "subjects": ["folder","file","folders and files","terminal","pwd","ls","directory","tree","project",
                      "module","import","export","file organisation"],
        "slots": {"root_folder":"codelaunch-site","files":"index.html\nstyle.css\nscript.js","pwd_path":"/Users/alex/codelaunch-site"},
        "beats": [
            {"i":0,"say":"This project folder holds your HTML, CSS and JavaScript."},
            {"i":1,"say":"In the terminal, pwd prints working directory – it confirms you are inside the right folder."},
            {"i":2,"say":"ls lists every file at this location. It matches exactly what you see in the tree."},
            {"i":3,"say":"Each file in the terminal output corresponds to exactly one file in the folder. Same files, different view."},
        ],
    },

    "d-06": {
        "name": "Relative file path",
        "lessons": ["L003","L008","L049"],
        "subjects": ["path","relative","href","src","file","folder","../","images"],
        "slots": {
            "root":"site","current_folder":"pages","current_file":"about.html",
            "target_folder":"images","target_file":"photo.jpg",
            "attribute":"src","final_path":"../images/photo.jpg",
        },
        "beats": [
            {"i":0,"say":"One file needs to link to a file elsewhere in the project."},
            {"i":1,"say":"You are standing here – in the pages folder, inside about.html."},
            {"i":2,"say":"Two dots slash means: go up one level to the parent folder."},
            {"i":3,"say":"Then go down into the images folder."},
            {"i":4,"say":"And land on the target file."},
            {"i":5,"say":"The complete path is two-dots-slash-images-slash-photo.jpg – directions from where you are to where you need to go."},
        ],
    },

    "d-07": {
        "name": "CSS box model",
        "lessons": ["L011"],
        "subjects": ["box model","margin","border","padding","content","box-sizing","css"],
        "slots": {"content_w":"width: 20rem","padding":"padding: 1.5rem","border":"border: 1px solid #ccc","margin":"margin: 1rem"},
        "beats": [
            {"i":0,"say":"Content is the innermost area. Width and height size it by default."},
            {"i":1,"say":"Padding adds transparent space between the content and the border."},
            {"i":2,"say":"The border is the visible line around padding and content."},
            {"i":3,"say":"Margin is transparent space outside the border. It separates this element from its neighbours."},
            {"i":4,"say":"With content-box, total width equals content plus padding plus border."},
            {"i":5,"say":"With border-box, the stated width includes padding and border. The box never grows beyond what you set."},
        ],
    },

    "d-08": {
        "name": "Flexbox axes",
        "lessons": ["L013"],
        "subjects": ["flexbox","flex","justify-content","align-items","main axis","cross axis","gap","alignment","wrapping","css"],
        "slots": {"direction":"row","jc_values":"flex-start\ncenter\nspace-between"},
        "beats": [
            {"i":0,"say":"A flex container holds items, arranged in a row by default."},
            {"i":1,"say":"The main axis runs in the direction items flow – left to right for flex-direction row."},
            {"i":2,"say":"The cross axis runs perpendicular to the main axis."},
            {"i":3,"say":"justify-content controls spacing along the main axis. align-items controls positioning on the cross axis."},
            {"i":4,"say":"Here are the most common justify-content values: flex-start, center, and space-between."},
        ],
    },

    "d-09": {
        "name": "Grid lines and spans",
        "lessons": ["L014"],
        "subjects": ["grid","css grid","column","row","track","tracks","span","line","1fr","fr units","gap","minmax","auto-fit","auto fit"],
        "slots": {"cols":"1fr 2fr 1fr","item_a_code":"grid-column: 1 / span 2","item_b_code":"grid-row: 1 / 3"},
        "beats": [
            {"i":0,"say":"A grid divides space into columns and rows, called tracks."},
            {"i":1,"say":"Column lines are numbered from 1 on the left to one more than the number of columns."},
            {"i":2,"say":"Row lines run across, numbered from 1 at the top."},
            {"i":3,"say":"Item A starts at column line 1 and spans two columns – it ends at line 3."},
            {"i":4,"say":"Item B spans two rows – from row line 1 to row line 3."},
            {"i":5,"say":"The code maps directly to the line numbers. Span 2 means cross 2 tracks."},
        ],
    },

    "d-10": {
        "name": "DOM tree and HTML source",
        "lessons": ["L016","L031","L032"],
        "subjects": ["dom","tree","node","element","html","source","textcontent","mutation"],
        "slots": {"html_lines":"...","mutation_id":"status","mutation_value":"Loaded ✓"},
        "beats": [
            {"i":0,"say":"Here is a simple HTML file. The browser parses it line by line."},
            {"i":1,"say":"The result is the DOM – a tree of nodes. Each HTML element becomes one node."},
            {"i":2,"say":"Every node in the tree corresponds to exactly one tag in the source."},
            {"i":3,"say":"This paragraph node has an id attribute – status. That is how JavaScript will find it."},
            {"i":4,"say":"JavaScript changes the tree at runtime. Here, the text content of the status node updates."},
        ],
    },

    "d-11": {
        "name": "querySelector",
        "lessons": ["L016","L031","L032"],
        "subjects": ["queryselector","selector","find","dom","element","css selector"],
        "slots": {"selector":"#status","tag":"p","old":"Loading…","new":"Loaded ✓"},
        "beats": [
            {"i":0,"say":"Here is a page with a heading, a paragraph and a button."},
            {"i":1,"say":"document.querySelector searches the DOM for the first element that matches the CSS selector."},
            {"i":2,"say":"The amber beam scans the tree and locks on the matching node."},
            {"i":3,"say":"The variable now holds a reference to that node. You can read or change it."},
        ],
    },

    "d-12": {
        "name": "Events and listeners",
        "lessons": ["L017","L033"],
        "subjects": ["event","listener","addeventlistener","click","handler","dom"],
        "slots": {"button":"Like","event":"click","before":"0 likes","after":"1 like"},
        "beats": [
            {"i":0,"say":"The page waits for the user to do something."},
            {"i":1,"say":"The user clicks. The browser creates a click event and fires it on the button."},
            {"i":2,"say":"The listener receives the event and calls your handler function."},
            {"i":3,"say":"The handler runs, changes the DOM, and the page updates."},
        ],
    },

    "d-13": {
        "name": "Git three zones",
        "lessons": ["L018","L112"],
        "subjects": ["git","working tree","staging","repository","add","commit","reset"],
        "slots": {"file_1":"index.html","file_2":"style.css","commit_msg":"Build initial portfolio structure"},
        "beats": [
            {"i":0,"say":"Git tracks files through three zones. You start in the working tree, your files on disk."},
            {"i":1,"say":"git add moves selected changes to the staging area. Only staged changes go into the next commit."},
            {"i":2,"say":"git commit takes a snapshot of the staging area and saves it permanently in the repository."},
            {"i":3,"say":"git status shows you which zone each changed file is in."},
            {"i":4,"say":"If you stage a file by mistake, git reset brings it back to the working tree."},
        ],
    },

    "d-14": {
        "name": "Git commit chain and push",
        "lessons": ["L018","L019","L112"],
        "subjects": ["git","commit","chain","push","history","head","main","branch","remote"],
        "slots": {"msg_1":"Add page","msg_2":"Style header","msg_3":"Fix link","branch":"main","remote":"origin/main"},
        "beats": [
            {"i":0,"say":"Each commit is a snapshot with its own ID."},
            {"i":1,"say":"Commits form a chain – each one points to the previous."},
            {"i":2,"say":"HEAD points to the current position on the branch."},
            {"i":3,"say":"git push sends your local commits to the remote repository."},
        ],
    },

    "d-15": {
        "name": "Variable box farm",
        "lessons": ["L021","L042"],
        "subjects": ["variable","const","let","type","number","string","boolean","declare"],
        "slots": {
            "var_1_name":"age","var_1_val":"25","var_1_type":"number",
            "var_2_name":"name","var_2_val":"Alex",
            "var_3_name":"isActive","var_3_val":"true",
        },
        "beats": [
            {"i":0,"say":"A variable is a named container for a value. Here, age holds the number 25."},
            {"i":1,"say":"This variable holds a string – text wrapped in quotes."},
            {"i":2,"say":"A boolean holds only two values – true or false."},
            {"i":3,"say":"const means the variable cannot be reassigned. Use it by default."},
            {"i":4,"say":"let allows reassignment. Use it for counters and state."},
            {"i":5,"say":"Watch: the value inside the let variable updates. The label stays the same."},
        ],
    },

    "d-16": {
        "name": "Decision fork",
        "lessons": ["L022","L043","L051"],
        "subjects": ["if","else","condition","branch","decision","truthiness","boolean"],
        "slots": {"condition":"age >= 18","yes_action":"grantAccess()","no_action":"denyAccess()"},
        "beats": [
            {"i":0,"say":"The if statement evaluates one condition, a question that is either true or false."},
            {"i":1,"say":"When the condition is true, the YES path runs. Only this block executes."},
            {"i":2,"say":"When the condition is false, the NO path runs instead."},
            {"i":3,"say":"Both paths rejoin – code after the if-else block runs regardless."},
            {"i":4,"say":"JavaScript evaluates conditions using truthiness. Zero, empty string, null, undefined, and NaN are all falsy."},
        ],
    },

    "d-17": {
        "name": "Loop execution cycle with exit",
        "lessons": ["L023","L043"],
        "subjects": ["loop","for","while","iteration","counter","exit","body"],
        "slots": {"init":"let i = 0","condition":"i < 3","update":"i++","body":"console.log(i)"},
        "beats": [
            {"i":0,"say":"Initialise once: set the counter variable before the loop starts."},
            {"i":1,"say":"Test before every pass. If the condition is false, the loop exits immediately."},
            {"i":2,"say":"The body runs – this is the work the loop repeats."},
            {"i":3,"say":"Update the counter. Without this, the condition never becomes false."},
            {"i":4,"say":"When the test returns false, execution leaves the loop."},
            {"i":5,"say":"The counter animates through its values: zero, one, two – then exits at three."},
        ],
    },

    "d-18": {
        "name": "Function machine",
        "lessons": ["L024","L044","L052"],
        "subjects": ["function","parameter","return","call","argument","reusable"],
        "slots": {
            "fn_name":"add","params":"a, b","process":"a + b",
            "input_a":"a = 3","input_b":"b = 4","output_1":"7",
            "call_2":"add(10, 5)","output_2":"15",
        },
        "beats": [
            {"i":0,"say":"A function receives inputs called parameters."},
            {"i":1,"say":"The function body defines the process – what happens to the inputs."},
            {"i":2,"say":"The function returns the result. Every call with these inputs produces this same output."},
            {"i":3,"say":"Change the inputs and the same machine gives a different result."},
            {"i":4,"say":"Without a return statement, the function produces undefined. Always be explicit."},
        ],
    },

    "d-19": {
        "name": "Live code to live render",
        "lessons": ["L001","L002","L003","L004","L005","L006","L007","L008","L009","L011","L012","L013","L014","L015","L016","L017"],
        "subjects": ["html","css","javascript","editor","browser","live","render","vscode","vs code","code editor","interface","sidebar","terminal","integrated","pane","tab",
                      "form","label","input","accessible","validation","required"],
        "slots": {"filename":"index.html","code_lines":"<!DOCTYPE html>\n<html>","render_title":"My Page","render_h1":"Hello World!"},
        "beats": [
            {"i":0,"say":"Open VS Code and create a new file. The editor is blank, ready for your first HTML."},
            {"i":1,"say":"The DOCTYPE declaration tells the browser this is an HTML5 document."},
            {"i":2,"say":"The html element wraps everything – it is the root of the document."},
            {"i":3,"say":"The head section holds metadata – the title that appears in the browser tab."},
            {"i":4,"say":"Watch the browser tab – it already shows the title text."},
            {"i":5,"say":"The body section is where visible content goes."},
            {"i":6,"say":"The h1 heading appears in the browser immediately."},
            {"i":7,"say":"Save the file. The browser flashes and refreshes."},
        ],
    },

    "d-21": {
        "name": "Browser console",
        "lessons": ["L005","L021","L031"],
        "subjects": ["console","javascript","expression","referenceerror","devtools","repl"],
        "slots": {
            "expr_1":"2 + 3","out_1":"5",
            "expr_2":"const user = \"Alex\"","out_2":"undefined",
            "expr_3":"user.length","out_3":"4",
            "bad":"usr","error":"ReferenceError: usr is not defined",
        },
        "beats": [
            {"i":0,"say":"Type an expression, press Enter, and read the result."},
            {"i":1,"say":"JavaScript evaluates the expression immediately."},
            {"i":2,"say":"A variable declaration returns undefined – there is no value to display."},
            {"i":3,"say":"Misspell the name and JavaScript cannot find it. A ReferenceError names the exact problem."},
        ],
    },

    "d-22": {
        "name": "Network tab",
        "lessons": ["L020","L034","L036"],
        "subjects": ["network","devtools","request","waterfall","timing","404","status"],
        "slots": {
            "file_1":"index.html","file_2":"style.css","file_3":"photo.jpg",
            "time_1":"84 ms","time_2":"41 ms","time_3":"37 ms",
        },
        "beats": [
            {"i":0,"say":"The browser first requests the HTML document."},
            {"i":1,"say":"The HTML references a stylesheet. The browser requests that next."},
            {"i":2,"say":"An image request returns 404. The path is wrong."},
            {"i":3,"say":"Fix the path, reload, and the 404 disappears."},
        ],
    },

    "d-23": {
        "name": "Promise traffic light and async/await",
        "lessons": ["L035","L036","L077"],
        "subjects": ["promise","async","await","pending","fulfilled","rejected","fetch",
                      "upload","background task","job boundary","operational"],
        "slots": {"url":"https://api.example.com/data"},
        "beats": [
            {"i":0,"say":"A Promise starts in the pending state. The request is in-flight."},
            {"i":1,"say":"When the server responds successfully, the Promise is fulfilled. The .then() handler runs."},
            {"i":2,"say":"If the request fails, the Promise is rejected. The .catch() handler runs."},
            {"i":3,"say":"async and await are syntax for the same three states."},
            {"i":4,"say":"await pauses only the current function – not the whole application."},
        ],
    },

    "d-24": {
        "name": "Class blueprint to instances",
        "lessons": ["L052","L082","L107"],
        "subjects": ["class","instance","object","blueprint","init","self","method","oop"],
        "slots": {
            "class_name":"Course","field_1":"title: str","field_2":"completed: bool = False","method":"complete()",
            "inst_1_title":"HTML Basics","inst_1_done":"✗ False",
            "inst_2_title":"CSS Layout","inst_2_done":"✓ True",
        },
        "beats": [
            {"i":0,"say":"A class is a blueprint – it defines the structure and behaviour every object of this type will have."},
            {"i":1,"say":"The __init__ method sets the initial attributes. Every instance gets its own copy."},
            {"i":2,"say":"Methods are functions defined on the class. They operate on each instance through the self parameter."},
            {"i":3,"say":"Calling Course creates the first instance – a specific object with its own data."},
            {"i":4,"say":"Calling Course again creates a second, completely independent instance."},
            {"i":5,"say":"self is the instance the method is currently working on."},
        ],
    },

    "d-25": {
        "name": "SQL query to result grid",
        "lessons": ["L064","L065","L066","L067","L068"],
        "subjects": ["sql","select","from","where","order by","query","result","grid","database"],
        "slots": {"query":"SELECT name, email\nFROM users\nWHERE age > 18\nORDER BY name ASC;","col_1":"name","col_2":"email","row_count":"5 rows · 0.012s"},
        "beats": [
            {"i":0,"say":"The query editor holds the SQL. Each clause has a specific job."},
            {"i":1,"say":"SELECT names the columns. FROM names the table. WHERE filters. ORDER BY sorts."},
            {"i":2,"say":"Press run. The database executes the query."},
            {"i":3,"say":"The result grid shows the returned data – column headers, matching rows, and a timing footer."},
            {"i":4,"say":"NULL appears when a column has no value for that row."},
        ],
    },

    "d-26": {
        "name": "Variable scope",
        "lessons": ["L025"],
        "subjects": ["scope","variable","function","global","local","closure"],
        "slots": {"code_1":"let x = 1","code_2":"function f() {","code_3":"  let y = 2","code_4":"}"},
        "beats": [
            {"i":0,"say":"A variable declared outside every block is visible everywhere here."},
            {"i":1,"say":"Inside a function, a new scope begins. Variables here are invisible outside."},
            {"i":2,"say":"Inner code can read variables from outer scopes."},
            {"i":3,"say":"Outside code cannot read the function's local variable."},
        ],
    },

    "d-27": {
        "name": "React partial re-render",
        "lessons": ["L082","L083","L084","L085","L086","L097","L098"],
        "subjects": ["react","re-render","state","setstate","virtual dom","diff","component",
                      "controlled input","form state","validation","submission"],
        "slots": {"counter_label":"Completed","initial_count":"0","updated_count":"1"},
        "beats": [
            {"i":0,"say":"The App component renders a Header, a Counter card, and two ProjectCard components."},
            {"i":1,"say":"Click the plus button – this triggers setCount, which updates state."},
            {"i":2,"say":"React re-renders the Counter component. The whole component function runs again."},
            {"i":3,"say":"React diffs the new output against the previous. Only the number has changed."},
            {"i":4,"say":"React patches only the changed DOM node. The Header and ProjectCards are untouched."},
        ],
    },

    "d-28": {
        "name": "Auth flow sequence",
        "lessons": ["L071","L072","L073","L094"],
        "subjects": ["auth","login","jwt","token","password","hash","authorization","bearer"],
        "slots": {"user":"ama@codelaunch.dev","url":"/login","status":"200 OK"},
        "beats": [
            {"i":0,"say":"You fill in the login form: email and password."},
            {"i":1,"say":"The form sends a POST request to the server. The server compares the password with its stored hash."},
            {"i":2,"say":"The server signs a JWT. The payload is readable but cannot be forged without the secret key."},
            {"i":3,"say":"The browser stores the token for later requests."},
            {"i":4,"say":"Every subsequent request carries the token in the Authorization header."},
            {"i":5,"say":"The server validates the token. A valid token returns 200. An expired one returns 401."},
        ],
    },

    "d-29": {
        "name": "Docker build, run and port",
        "lessons": ["L117","L118","L119","L120","L128"],
        "subjects": ["docker","dockerfile","build","run","port","container","image","layers"],
        "slots": {"dockerfile_lines":"FROM node:20-alpine\nCOPY package*.json ./\nRUN npm ci\nCOPY . .\nRUN npm run build","port_host":"8080","port_container":"80"},
        "beats": [
            {"i":0,"say":"A Dockerfile is a recipe. Each line becomes one layer of the image."},
            {"i":1,"say":"docker build runs each instruction and caches the result as a layer."},
            {"i":2,"say":"Cached layers are reused. Only changed layers and those after them rebuild."},
            {"i":3,"say":"docker run starts a container from the image. The -p flag maps a host port to the container port."},
            {"i":4,"say":"The app is reachable at localhost on the host port you chose."},
        ],
    },

    "d-30": {
        "name": "Merge conflict resolution",
        "lessons": ["L018","L112","L128"],
        "subjects": ["git","merge","conflict","branch","markers","resolve"],
        "slots": {"your_version":"const timeout = 3000;","their_version":"const timeout = 5000;","resolved_version":"const timeout = 5000;"},
        "beats": [
            {"i":0,"say":"Two branches changed the same line. Git cannot decide which one wins, so the merge pauses."},
            {"i":1,"say":"Git inserts conflict markers. Your version is above the separator, theirs is below."},
            {"i":2,"say":"You choose the version to keep, remove the markers, and commit."},
        ],
    },

    "d-31": {
        "name": "Python indentation",
        "lessons": ["L043"],
        "subjects": ["indentation","python","block","colon","if","indent","error"],
        "slots": {"code_1":"if age >= 18:","code_2":"    print('adult')","code_3":"print('done')","code_4":"print('oops')"},
        "beats": [
            {"i":0,"say":"A colon says that a block follows."},
            {"i":1,"say":"Indented lines belong to the if statement."},
            {"i":2,"say":"This last line runs either way – it is outside the if block."},
            {"i":3,"say":"Missing indentation stops the program before it runs."},
        ],
    },

    "d-32": {
        "name": "ERD with crow's foot",
        "lessons": ["L063","L075","L064","L065"],
        "subjects": ["erd","entity","relationship","foreign key","primary key","table","sql","database"],
        "slots": {"table_1":"user","pk_1":"id","col_1a":"name TEXT","col_1b":"email TEXT","table_2":"project","pk_2":"id","fk_col":"owner_id","col_2a":"title TEXT"},
        "beats": [
            {"i":0,"say":"Each table in a relational database maps to one real-world entity."},
            {"i":1,"say":"The project table holds one row per project. Every project belongs to exactly one user."},
            {"i":2,"say":"The foreign key – owner_id – creates the relationship."},
            {"i":3,"say":"The crow's-foot at the project end means 'many'. One user can own many projects."},
            {"i":4,"say":"Primary key uniquely identifies a row. Foreign key references a primary key in another table."},
        ],
    },

    "d-33": {
        "name": "JOIN Venn and table merge",
        "lessons": ["L065"],
        "subjects": ["join","inner join","left join","sql","venn","table","overlap"],
        "slots": {"table_a":"users","table_b":"orders","join_condition":"users.id = orders.user_id"},
        "beats": [
            {"i":0,"say":"Two tables drawn as circles. The left circle holds users, the right holds orders."},
            {"i":1,"say":"The overlap contains rows where the join condition matches."},
            {"i":2,"say":"INNER JOIN returns only the overlap."},
            {"i":3,"say":"LEFT JOIN adds everyone from the left table, even if they have no match. Missing values appear as NULL."},
        ],
    },

    "d-34": {
        "name": "Hashing one-way machine",
        "lessons": ["L071"],
        "subjects": ["hash","bcrypt","password","plaintext","salt","one-way","security"],
        "slots": {"password_example":'"MyPassword123"',"hash_preview":"$2b$12$Kix9…vQe"},
        "beats": [
            {"i":0,"say":"The user types a password. It arrives over HTTPS."},
            {"i":1,"say":"bcrypt hashes the password with a random salt. The result is a fixed-length string."},
            {"i":2,"say":"The hash cannot be reversed. The database stores only the hash, never the plaintext."},
            {"i":3,"say":"At login, re-hash the attempt with the same salt and compare. No plaintext is ever stored."},
        ],
    },

    "d-35": {
        "name": "RBAC permission matrix",
        "lessons": ["L074"],
        "subjects": ["rbac","role","permission","admin","editor","viewer","access control"],
        "slots": {},
        "beats": [
            {"i":0,"say":"Each role has a fixed set of permissions."},
            {"i":1,"say":"Admin can read, write, delete and manage roles."},
            {"i":2,"say":"Editor can read and write but not delete."},
            {"i":3,"say":"Viewer can only read."},
        ],
    },

    "d-36": {
        "name": "Index versus table scan",
        "lessons": ["L076"],
        "subjects": ["index","scan","database","performance","query","btree","b-tree"],
        "slots": {"table_name":"orders","index_col":"customer_id"},
        "beats": [
            {"i":0,"say":"The table has about a thousand rows, and you want the one with this customer ID."},
            {"i":1,"say":"Without an index, the database reads every row in order – about a thousand comparisons."},
            {"i":2,"say":"With an index, a sorted tree halves the search each step – about ten comparisons."},
            {"i":3,"say":"An index makes reads faster but slows writes and uses space. Use it on columns you filter frequently."},
        ],
    },

    "d-37": {
        "name": "Component tree and rendered UI",
        "lessons": ["L082","L083","L088"],
        "subjects": ["component","tree","react","render","jsx","hierarchy","props"],
        "slots": {"app_name":"App","child_1":"Header","child_2":"ProjectList","grandchild":"ProjectCard"},
        "beats": [
            {"i":0,"say":"Every React application is a tree of components. App is the root."},
            {"i":1,"say":"The rendered UI on the right mirrors the tree on the left."},
            {"i":2,"say":"Each component maps to a visible region. The colour-matching shows which is which."},
        ],
    },

    "d-38": {
        "name": "Loading, error and empty states",
        "lessons": ["L088", "L116"],
        "subjects": ["loading", "error", "empty", "state", "ui", "fetch", "spinner",
                      "timeout", "retry", "retries", "idempotence", "reliability",
                      "graceful degradation"],
        "slots": {"err":"Could not load projects"},
        "beats": [
            {"i":0,"say":"While data is on its way, show a loading state."},
            {"i":1,"say":"If the request fails, show an error state with a way to recover."},
            {"i":2,"say":"If the request succeeds but there is no data, show an empty state with a call to action."},
            {"i":3,"say":"When data arrives, show the success state."},
        ],
    },

    "d-39": {
        "name": "Python notebook cell to output",
        "lessons": ["L041","L042","L043","L044","L045","L046","L047","L048","L049","L050","L051","L052","L053","L054","L055","L056","L057","L058","L059","L060"],
        "subjects": ["python","notebook","jupyter","cell","output","venv","repl","pip"],
        "slots": {"code_1":"print('Hello, CodeLaunch!')","out_1":"Hello, CodeLaunch!","code_2":"2 + 3 * 4","out_2":"14","code_3":"type([1,2,3])","out_3":"<class 'list'>","venv_prompt":"(.venv)"},
        "beats": [
            {"i":0,"say":"The (.venv) prefix in the terminal prompt confirms the virtual environment is active."},
            {"i":1,"say":"Each notebook cell is an independent unit. You type code and run it."},
            {"i":2,"say":"An expression without print shows its value as the cell output."},
            {"i":3,"say":"type() reveals what kind of object you are looking at."},
        ],
    },

    "d-40": {
        "name": "String slice ruler",
        "lessons": ["L048"],
        "subjects": ["string","slice","index","python","ruler","substring","negative index"],
        "slots": {"text":"CodeLaunch","slice_start":"2","slice_end":"7","slice_result":"deLau"},
        "beats": [
            {"i":0,"say":"Every character in a Python string has an index. Counting starts at zero from the left."},
            {"i":1,"say":"Negative indices count from the right."},
            {"i":2,"say":"A slice selects a range. The end index is exclusive – the character at that position is not included."},
            {"i":3,"say":"The result is the five characters between those positions."},
        ],
    },

    "d-41": {
        "name": "Try, except and finally dual path",
        "lessons": ["L051","L035"],
        "subjects": ["try","except","finally","exception","error","python","path"],
        "slots": {"risky_code":"result = 10 / number","except_type":"ZeroDivisionError","except_action":"print('Cannot divide by zero')","finally_action":"print('Done')"},
        "beats": [
            {"i":0,"say":"The try block runs the risky code. If no exception is raised, the success path continues."},
            {"i":1,"say":"Success path – green. All try lines ran without error."},
            {"i":2,"say":"If any line in try raises an exception, Python immediately jumps to except."},
            {"i":3,"say":"The error path – the except block handles the failure."},
            {"i":4,"say":"Finally always runs – after the success path and after the error path."},
        ],
    },

    "d-42": {
        "name": "Virtual environments (terminal)",
        "lessons": ["L050"],
        "subjects": ["venv","virtualenv","pip","python","environment","activate","packages"],
        "slots": {"venv":".venv","pkg":"requests"},
        "beats": [
            {"i":0,"say":"Create a private environment inside the project folder."},
            {"i":1,"say":"Activate it. The prompt prefix confirms you are inside."},
            {"i":2,"say":"Install packages. They go into this environment only, not the system Python."},
            {"i":3,"say":"Record the environment with pip freeze so anyone can recreate it."},
        ],
    },

    "d-43": {
        "name": "Server and client rendering",
        "lessons": ["L091","L092"],
        "subjects": ["csr","ssr","ssg","rendering","nextjs","server","client","static"],
        "slots": {},
        "beats": [
            {"i":0,"say":"Client rendering starts with an almost empty page."},
            {"i":1,"say":"JavaScript runs and fills in the content. The user sees a blank page first."},
            {"i":2,"say":"Server rendering sends a full HTML page on the first response."},
            {"i":3,"say":"Then JavaScript runs to make the page interactive."},
            {"i":4,"say":"Static generation builds pages at deploy time. The CDN serves them instantly."},
        ],
    },

    "d-44": {
        "name": "Next.js server and client boundary",
        "lessons": ["L091","L092"],
        "subjects": ["nextjs","server component","client component","use client","boundary","react"],
        "slots": {"server_comp":"DataTable","client_comp":"SearchInput"},
        "beats": [
            {"i":0,"say":"Server components run on the server. They can access databases and secrets."},
            {"i":1,"say":"Client components run in the browser. They can use state, effects and event handlers."},
            {"i":2,"say":"The boundary is explicit. The 'use client' directive at the top marks a client component."},
            {"i":3,"say":"By default, every component is a server component. Only add 'use client' when you need browser APIs."},
        ],
    },

    "d-45": {
        "name": "OWASP radial threat map",
        "lessons": ["L113","L074","L079"],
        "subjects": ["owasp","security","injection","xss","csrf","authentication","access control","threat"],
        "slots": {},
        "beats": [
            {"i":0,"say":"Every web application has a surface an attacker might target. This map shows the most common categories."},
            {"i":1,"say":"Injection – untrusted input interpreted as commands or queries. Mitigated by parameterised queries."},
            {"i":2,"say":"Broken authentication – weak or missing identity controls. Mitigated by hashing, rate-limiting, and secure sessions."},
            {"i":3,"say":"Cross-site scripting causes untrusted script to execute in a user's browser. Mitigated by output encoding and CSP."},
            {"i":4,"say":"Broken access control – authenticated users accessing things they should not. Mitigated by server-side checks."},
            {"i":5,"say":"Security misconfiguration – debug mode in production, default passwords. Mitigated by per-environment reviews."},
            {"i":6,"say":"CSRF – a forged request sent in an authenticated session. Mitigated by CSRF tokens and SameSite cookies."},
        ],
    },

    "d-46": {
        "name": "CI/CD pipeline with failure halt",
        "lessons": ["L109", "L110", "L117", "L118", "L123"],
        "subjects": ["cicd", "pipeline", "tests", "testing", "unit", "integration", "e2e",
                      "test pyramid", "risk-based testing", "lint", "build", "staging",
                      "deploy", "halt", "stage", "coverage", "fixtures", "mocks",
                      "test suite", "automated test", "code review", "hallucinated api",
                      "verification"],
        "slots": {"stage_1":"Tests","stage_2":"Lint","stage_3":"Build","stage_4":"Staging","stage_5":"Prod 🚀"},
        "beats": [
            {"i":0,"say":"A CI/CD pipeline runs every time code is pushed. Each stage must pass before the next begins."},
            {"i":1,"say":"A commit triggers the pipeline. The first stage runs automatically."},
            {"i":2,"say":"Each passing stage turns green and the pipeline advances."},
            {"i":3,"say":"If any stage fails, the pipeline halts. Downstream stages are blocked. The developer receives a notification."},
            {"i":4,"say":"Only when all stages pass does the pipeline reach production."},
        ],
    },

    "d-47": {
        "name": "Container versus VM layers",
        "lessons": ["L119"],
        "subjects": ["container","vm","docker","virtual machine","hypervisor","kernel","layers"],
        "slots": {},
        "beats": [
            {"i":0,"say":"A virtual machine packages a full operating system on top of a hypervisor. It is complete but heavy."},
            {"i":1,"say":"A container shares the host OS kernel. It packages only the application and its dependencies."},
            {"i":2,"say":"A VM takes minutes to start and costs gigabytes. A container starts in milliseconds and costs megabytes."},
        ],
    },

    "d-48": {
        "name": "Docker layer cache",
        "lessons": ["L119"],
        "subjects": ["docker","layer","cache","dockerfile","build","rebuild","cached"],
        "slots": {"layer_1":"FROM node:20-alpine","layer_2":"COPY package*.json ./","layer_3":"RUN npm ci","layer_4":"COPY . .","layer_5":"RUN npm run build"},
        "beats": [
            {"i":0,"say":"Every Dockerfile line creates a layer, stacked from the top down."},
            {"i":1,"say":"When you rebuild, Docker reuses cached layers from the top until it finds a change."},
            {"i":2,"say":"Layers after the change must rebuild. Layers before it are served from cache."},
            {"i":3,"say":"Order layers least-often-changed first. Install dependencies before copying source code."},
        ],
    },

    "d-49": {
        "name": "Observability: three signals",
        "lessons": ["L111","L120"],
        "subjects": ["observability","logs","metrics","traces","monitoring","alert","production"],
        "slots": {"log_message":"Slow query: orders lookup took 1620ms","metric_name":"http_request_duration_p95","trace_name":"POST /api/orders"},
        "beats": [
            {"i":0,"say":"Metrics tell you that something is wrong. This line is steady, then climbs past the alert threshold."},
            {"i":1,"say":"The alert fires. You pivot to logs – they confirm the error and give a trace ID."},
            {"i":2,"say":"The trace shows each step of one request. The slow step – the database query – is immediately visible."},
            {"i":3,"say":"Metrics detect. Logs explain. Traces locate. All three are needed."},
        ],
    },

    "d-50": {
        "name": "Full-stack architecture template",
        "lessons": ["L101","L105","L121","L125","L126","L127","L128","L129","L130"],
        "subjects": ["fullstack","architecture","react","fastapi","postgresql","jwt","api","capstone",
                      "readme","documentation","demo","deployment evidence","assessment",
                      "ai assistant","specification","context","technical defence","handover",
                      "reflection","professional"],
        "slots": {"frontend":"React / Next.js","api":"FastAPI (Python)","db":"PostgreSQL","auth":"JWT Auth","ext_api":"External API"},
        "beats": [
            {"i":0,"say":"Every full-stack application has the same basic structure. Your capstone follows this pattern."},
            {"i":1,"say":"The frontend lives in the browser. It handles UI, routing, and user interaction."},
            {"i":2,"say":"The API layer receives requests, applies business logic, and communicates with the database."},
            {"i":3,"say":"The database persists your data between sessions."},
            {"i":4,"say":"Authentication sits across both layers – the API validates tokens, the frontend stores and sends them."},
            {"i":5,"say":"Many applications integrate external APIs – payment, email, maps, AI."},
        ],
    },

    "d-51": {
        "name": "Lists and tuples",
        "lessons": ["L046"],
        "subjects": ["list","tuple","python","mutable","immutable","append","sequence"],
        "slots": {"lst":"[7, 3, 9]","tup":"(7, 3)"},
        "beats": [
            {"i":0,"say":"A list uses square brackets and holds items in order."},
            {"i":1,"say":"You can append, remove, or change items in a list."},
            {"i":2,"say":"A tuple uses parentheses and cannot be changed after creation."},
            {"i":3,"say":"Use a tuple for a fixed group, such as coordinates. Use a list when items change."},
        ],
    },

    "d-52": {
        "name": "Git branch, pull request and merge",
        "lessons": ["L112","L018"],
        "subjects": ["git","branch","pull request","pr","merge","review","feature"],
        "slots": {"branch_name":"feature/login","commit_1":"a1b2c","commit_2":"d3e4f","pr_title":"Add login endpoint"},
        "beats": [
            {"i":0,"say":"Main holds stable, deployable code. Every feature starts as a branch off main."},
            {"i":1,"say":"The feature branch diverges from main. Commits here do not affect main."},
            {"i":2,"say":"When the feature is ready, a pull request opens – teammates review the code."},
            {"i":3,"say":"After approval, the branch merges into main. Main now contains the feature."},
        ],
    },

    "d-53": {
        "name": "Arrays",
        "lessons": ["L026", "L037"],
        "subjects": ["array","index","push","map","javascript","list","search",
                      "filter","sort","derived state","comparator","empty states"],
        "slots": {"code_1":"const arr = ['A','B','C']","code_2":"arr[0]","code_3":"arr.push('D')","code_4":"arr.map(x => x.toLowerCase())"},
        "beats": [
            {"i":0,"say":"An array keeps values in order."},
            {"i":1,"say":"Read by index – counting starts at zero."},
            {"i":2,"say":"push adds an item to the end."},
            {"i":3,"say":"map builds a new array from the old one."},
        ],
    },

    "d-55": {
        "name": "Dictionaries",
        "lessons": ["L055"],
        "subjects": ["dictionary","dict","key","value","python","lookup","hash"],
        "slots": {"name":"user"},
        "beats": [
            {"i":0,"say":"A dictionary stores pairs: a key and its value."},
            {"i":1,"say":"Python hashes the key and jumps straight to the slot. Lookup is fast regardless of size."},
            {"i":2,"say":"Use .get() to read safely. It returns None instead of raising a KeyError when the key is missing."},
            {"i":3,"say":"Iterate with .items() to process every key-value pair."},
        ],
    },

    "d-56": {
        "name": "Reading and writing files",
        "lessons": ["L056"],
        "subjects": ["file","open","read","write","python","with","path","csv","json",
                      "pathlib","glob","rename","move","copy","idempotence"],
        "slots": {"fname":"notes.txt"},
        "beats": [
            {"i":0,"say":"Use with open so Python closes the file for you, even if an error occurs."},
            {"i":1,"say":"The mode string controls what you can do: r reads, w writes and replaces, a appends."},
            {"i":2,"say":"Read the file back as a string with .read()."},
            {"i":3,"say":"If the file does not exist, Python raises FileNotFoundError."},
        ],
    },

    "d-57": {
        "name": "Objects",
        "lessons": ["L027"],
        "subjects": ["object","property","key","value","javascript","destructure","dot notation"],
        "slots": {"code_1":"const obj = {name:'Alex'}","code_2":"obj.name","code_3":"obj.name = 'Beth'","code_4":"const {name} = obj"},
        "beats": [
            {"i":0,"say":"An object groups named values together."},
            {"i":1,"say":"Use a dot and the key to read."},
            {"i":2,"say":"const allows changing properties, but not reassigning the object itself."},
            {"i":3,"say":"Destructuring pulls properties into variables in one statement."},
        ],
    },

    "d-58": {
        "name": "Fetch and JSON",
        "lessons": ["L036"],
        "subjects": ["fetch","json","promise","then","catch","async","http","api"],
        "slots": {"code_1":"fetch(url)","code_2":"response.ok","code_3":"response.json()","code_4":".catch(err)"},
        "beats": [
            {"i":0,"say":"fetch sends a request and waits for the response."},
            {"i":1,"say":"An error status does not reject, so check it."},
            {"i":2,"say":"Reading the JSON body also takes time."},
            {"i":3,"say":"Catch network problems and the errors you throw."},
        ],
    },

    "d-59": {
        "name": "SQL clause anatomy",
        "lessons": ["L064"],
        "subjects": ["sql","select","from","where","order by","clause","colour","syntax"],
        "slots": {"query_full":"SELECT name, email\nFROM users\nWHERE age > 18\nORDER BY name ASC"},
        "beats": [
            {"i":0,"say":"SELECT declares the columns you want returned."},
            {"i":1,"say":"FROM names the table you are reading from."},
            {"i":2,"say":"WHERE is the filter – only rows where this condition is true survive."},
            {"i":3,"say":"ORDER BY sorts the survivors."},
            {"i":4,"say":"Watch: WHERE removes rows that do not match."},
            {"i":5,"say":"ORDER BY then reorders the remaining rows."},
        ],
    },

    "d-60": {
        "name": "Three-tier architecture stack",
        "lessons": ["L061","L095","L101"],
        "subjects": ["architecture","browser","api","database","tier","http","json","sql","fastapi"],
        "slots": {"frontend":"React (Browser)","backend":"FastAPI (Python)","database":"PostgreSQL"},
        "beats": [
            {"i":0,"say":"The frontend runs in the user's browser. It sends requests and renders responses."},
            {"i":1,"say":"HTTP and JSON connect the frontend to the backend."},
            {"i":2,"say":"The backend API processes the request and queries the database."},
            {"i":3,"say":"SQL connects the backend to the database."},
            {"i":4,"say":"The database stores data persistently. Only the backend can reach it."},
        ],
    },

    "d-61": {
        "name": "Transactions",
        "lessons": ["L078"],
        "subjects": ["transaction","begin","commit","rollback","sql","database","acid"],
        "slots": {"a_bal":"500","b_bal":"200"},
        "beats": [
            {"i":0,"say":"A transaction groups several changes into one unit."},
            {"i":1,"say":"The first UPDATE debits account A. The change is not saved yet."},
            {"i":2,"say":"The second UPDATE credits account B. Still not saved."},
            {"i":3,"say":"COMMIT saves both changes together. Either both succeed or neither does."},
        ],
    },

    "d-62": {
        "name": "SQL injection defence",
        "lessons": ["L079"],
        "subjects": ["sql injection","security","parameterised query","user input","safe","unsafe"],
        "slots": {"evil":"' OR '1'='1"},
        "beats": [
            {"i":0,"say":"Joining user input into a SQL string is dangerous."},
            {"i":1,"say":"An attacker can craft input that breaks out of the string and rewrites the query."},
            {"i":2,"say":"A parameterised query sends the value separately. It is never interpreted as SQL."},
            {"i":3,"say":"The database looks for a user literally named that string – and finds none."},
        ],
    },

    "d-63": {
        "name": "useEffect lifecycle timeline",
        "lessons": ["L086"],
        "subjects": ["useeffect","lifecycle","mount","unmount","cleanup","dependency","react"],
        "slots": {"dep":"[userId]","effect_code":"loadProfile(userId)","cleanup_code":"controller.abort()"},
        "beats": [
            {"i":0,"say":"On mount, React runs the effect once after the first render."},
            {"i":1,"say":"The effect runs – here, it loads the user profile."},
            {"i":2,"say":"When the dependency changes, React first runs the cleanup from the previous effect."},
            {"i":3,"say":"Cleanup cancels the previous operation."},
            {"i":4,"say":"Then React runs the effect again with the new dependency value."},
            {"i":5,"say":"On unmount, React runs cleanup one final time. This prevents memory leaks."},
        ],
    },

    # ── New designs from v18 (ADD-1, ADD-2, UPG-9) ────────────────────────

    "d-64": {
        "name": "Virtual environment bubbles",
        "lessons": ["L041","L050"],
        "subjects": ["venv","virtualenv","python","environment","bubble","packages","isolate"],
        "slots": {"venv":".venv","venv_name":"project-a"},
        "beats": [
            {"i":0,"say":"Python is installed once on your machine – the system Python."},
            {"i":1,"say":"python -m venv .venv creates an isolated bubble for your project."},
            {"i":2,"say":"This project now has its own Python environment with only the packages it needs."},
            {"i":3,"say":"A second project creates its own separate bubble. Same machine, completely different packages."},
            {"i":4,"say":"Packages cannot cross the membrane between bubbles."},
            {"i":5,"say":"source .venv/bin/activate enters the bubble. The (.venv) prefix confirms you are inside."},
            {"i":6,"say":"pip freeze writes your bubble's exact package list to requirements.txt."},
        ],
    },

    "d-65": {
        "name": "JOIN Venn circles with result",
        "lessons": ["L065"],
        "subjects": ["join","inner join","left join","sql","venn","table","overlap","null"],
        "slots": {"table_a":"users","table_b":"orders","join_condition":"users.id = orders.user_id"},
        "beats": [
            {"i":0,"say":"Two tables drawn as circles. The left circle holds users, the right holds orders."},
            {"i":1,"say":"The overlap contains rows where the join condition matches."},
            {"i":2,"say":"INNER JOIN returns only the overlap. Users with no orders are excluded."},
            {"i":3,"say":"LEFT JOIN adds everyone from the left table, even if they have no matching row."},
            {"i":4,"say":"Kofi appears with NULL because he has no orders."},
            {"i":5,"say":"The ON clause tells the database which columns to match."},
        ],
    },

    "d-66": {
        "name": "Network timing waterfall",
        "lessons": ["L005","L034","L090"],
        "subjects": ["network","waterfall","timing","dns","ttfb","download","devtools","performance"],
        "slots": {},
        "beats": [
            {"i":0,"say":"Each row in the Network panel is one request. The bar on the right shows when it ran and how long each phase took."},
            {"i":1,"say":"index.html has a long grey segment – that is waiting for the server's first byte. It is the most common bottleneck."},
            {"i":2,"say":"style.css is fast. The connection was reused – no DNS lookup, no TCP handshake."},
            {"i":3,"say":"photo.jpg returned 404. The bar stops after the wait segment – the server responded with an error, sending no file data."},
            {"i":4,"say":"Each colour is a phase: purple is DNS, blue is connecting, grey is waiting for the server, amber is downloading."},
        ],
    },

    # ── Placeholder entries for unregistered IDs seen in lesson JSONs ─────

    "dNN": {
        "name": "Generic design placeholder",
        "lessons": [],
        "subjects": [],
        "slots": {},
        "beats": [{"i":0,"say":""}],
    },
}


# ---------------------------------------------------------------------------
# Subject → design mapping (for auto-selection from scene content)
# ---------------------------------------------------------------------------

def _build_subject_index() -> dict[str, list[str]]:
    idx: dict[str, list[str]] = {}
    for did, info in DZ_REGISTRY.items():
        for subj in info.get("subjects", []):
            idx.setdefault(subj, []).append(did)
    return idx


_SUBJECT_INDEX = _build_subject_index()

# Lesson ID → design IDs
_LESSON_INDEX: dict[str, list[str]] = {}
for _did, _info in DZ_REGISTRY.items():
    for _lid in _info.get("lessons", []):
        _LESSON_INDEX.setdefault(_lid, []).append(_did)


def designs_for_lesson(lesson_id: str) -> list[str]:
    """Return all design IDs registered for a lesson."""
    return _LESSON_INDEX.get(lesson_id, [])


def _subject_count(text: str, subject: str) -> int:
    """Count real subject occurrences without matching inside other words.

    The previous substring scan treated ``map`` in ``mapped`` as a strong
    signal for the Arrays design, and similarly matched short terms such as
    ``state`` inside unrelated words.  Phrase boundaries keep the catalogue
    content-driven while still allowing code tokens such as ``../``.
    """
    value = (subject or "").strip().lower()
    if not value:
        return 0
    if re.search(r"[^\w\s]", value):
        return text.lower().count(value)
    # Accept ordinary plural labels (folder/folders, test/tests) while still
    # rejecting longer words such as mapped/map or stateful/state.
    words = value.split()
    if len(words) > 1:
        value_pattern = r"\s+".join(re.escape(w) for w in words[:-1])
        value_pattern += r"\s+" + re.escape(words[-1]) + r"s?"
    else:
        value_pattern = re.escape(value) + r"s?"
    pattern = r"(?<!\w)" + value_pattern + r"(?!\w)"
    return len(re.findall(pattern, text.lower()))


def design_for_scene(scene: Any, lesson_id: str = "") -> str | None:
    """Return the best design ID for a scene, or None.

    Priority:
    1. scene.visual["dz_design"] if explicitly set
    2. lesson_id direct match – but pick the design whose name/subjects best
       match the scene title, not always the first registered design
    3. Title / narration subject keyword match – weighted by title proximity
    """
    # Explicit override.  New scenes use design_id; return the historical ID
    # here for compatibility with the legacy subject index and callers.
    if hasattr(scene, "visual"):
        visual = scene.visual or {}
        if visual.get("design_id"):
            return legacy_design_id(visual["design_id"]) or visual["design_id"]
        if visual.get("dz_design"):
            return visual["dz_design"]

    scene_title = (getattr(scene, "title", "") or "").lower()
    scene_narr  = (getattr(scene, "narration", "") or "")[:300].lower()
    combined    = scene_title + " " + scene_narr
    # Lesson-level match – score each candidate against scene title.  A
    # catalogue can contain short connector words such as ``from`` or
    # ``in``; those are not evidence that a scene teaches that design.  They
    # previously routed a CRUD resource example to the SQL result-grid
    # template merely because its narration said "from the route".
    _GENERIC_SUBJECTS = {
        "a", "an", "and", "as", "at", "by", "for", "from", "in", "into",
        "is", "of", "on", "or", "the", "to", "with", "via", "using",
    }
    if lesson_id:
        lesson_designs = designs_for_lesson(lesson_id)
        if lesson_designs:
            if len(lesson_designs) == 1:
                candidate = lesson_designs[0]
                if not combined.strip():
                    return candidate
                info = DZ_REGISTRY.get(candidate, {})
                if any(subject.lower() not in _GENERIC_SUBJECTS
                       and _subject_count(combined, subject)
                       for subject in info.get("subjects", [])) \
                        or any(_subject_count(scene_title, word) for word in info.get("name", "").split()
                               if len(word) > 3):
                    return candidate
                # A single catalogue association is not permission to show
                # its demo for every scene in the lesson.  If the concept is
                # unrelated, let the role renderer build a neutral visual.
                return None
            # Multiple designs for this lesson – pick the one whose
            # subjects best match the scene title + narration
            def _lesson_score(did: str) -> int:
                info = DZ_REGISTRY.get(did, {})
                score = 0
                for subj in info.get("subjects", []):
                    # Narration often mentions neighbouring tools.  A title
                    # match must dominate those incidental words, otherwise a
                    # browser/server scene can be routed to the folder-tree
                    # design merely because it also mentions a terminal.
                    score += (_subject_count(scene_title, subj) * 8
                              + _subject_count(scene_narr, subj))
                # Exact design name word match is a strong signal
                name_words = info.get("name", "").lower().split()
                for w in name_words:
                    if len(w) > 3 and _subject_count(scene_title, w):
                        score += 3
                return score
            best = max(lesson_designs, key=_lesson_score)
            # A lesson can register several designs.  If neither the title
            # nor the narration names a subject for any candidate, choosing
            # the first entry is arbitrary and was the source of wrong
            # diagrams on otherwise valid scenes.  Let the global subject
            # matcher try instead; if it also finds nothing, the dispatcher
            # will use its role-specific Studio design.
            # With no scene text at all, the lesson ID is the only available
            # authority, so retain the first registered design as a stable
            # fallback.  Once title or narration exists, require a real
            # subject match to avoid choosing the wrong diagram.
            if _lesson_score(best) > 0 or not combined.strip():
                return best
            # The lesson has an explicit candidate set, but this scene did
            # not describe any of those designs.  Do not fall through to a
            # globally matching design from another lesson (for example,
            # turning “fr units” into a CI/CD pipeline because “unit” occurs
            # in “unit tests”).  The role dispatcher will provide a neutral,
            # scene-specific visual instead.
            return None

    # Subject keyword scan – weight title hits 4×, narration hits 1×
    # Require a minimum score of 4 (at least one title hit or 4 narration hits)
    # to avoid spurious matches from incidental keyword mentions.
    best_id, best_score = None, 0
    for subj, design_ids in _SUBJECT_INDEX.items():
        if len(subj) < 3:
            continue
        title_hits  = _subject_count(scene_title, subj) * 4
        narr_hits   = _subject_count(scene_narr, subj)
        score = title_hits + narr_hits
        if score >= 4 and score > best_score:   # minimum threshold
            best_score = score
            best_id = design_ids[0]

    return best_id


def canonical_design_for_scene(scene: Any, lesson_id: str = "") -> str | None:
    """Resolve a scene to the canonical module ID used by v22 runtime."""
    return canonical_design_id(design_for_scene(scene, lesson_id=lesson_id))


def _short_scene_text(value: Any, limit: int = 72) -> str:
    """Return a compact learner-facing label from manuscript text."""
    text = re.sub(r"\s+", " ", str(value or "")).strip()
    if len(text) <= limit:
        return text
    words = text.split()
    out = ""
    for word in words:
        candidate = (out + " " + word).strip()
        if len(candidate) > limit - 1:
            break
        out = candidate
    return (out or text[:limit - 1]).rstrip(" ,;:") + "…"


def _scene_content(scene: Any) -> dict[str, Any]:
    """Collect authoritative lesson content used to edit a DZ template.

    Registry defaults are useful for the template picker, but they are not
    valid teaching content for every lesson.  This normalises the manuscript
    payload once so each design can receive the current concept, definition,
    example, files, code and project context instead of stale demo values.
    """
    visual = getattr(scene, "visual", {}) or {}
    title = visual.get("concept_name") or visual.get("lesson_concept") \
        or getattr(scene, "title", "") or "Lesson concept"
    definition = visual.get("concept_definition") or visual.get("definition") \
        or getattr(scene, "narration", "") or ""
    labels = visual.get("labels") or []
    if not definition and len(labels) > 1:
        definition = labels[1]
    parts: list[str] = []
    for value in (
        title, definition, visual.get("concept_prompt", ""),
        visual.get("concept_example", ""), visual.get("lesson_deliverable", ""),
        visual.get("lesson_title", ""), visual.get("project", ""),
        visual.get("files", ""), visual.get("terminal", ""),
        visual.get("source_file", ""), visual.get("target_file", ""),
        getattr(scene, "narration", ""),
    ):
        if isinstance(value, (list, tuple)):
            parts.extend(str(x) for x in value if x)
        elif value:
            parts.append(str(value))
    text = " ".join(parts)

    # Prefer authored visual/source fields for code and examples, then use
    # fenced or inline code from the narration as a safe fallback.
    code_values: list[str] = []
    for key, value in visual.items():
        # ``source_refs`` and ``source_excerpt`` identify the manuscript; they
        # are not executable lesson code.  Treating their document paths as
        # code was the reason DZ diagrams displayed long .docx paths as file
        # lists and status text.
        key_lower = key.lower()
        if key_lower in {"source_refs", "authored_source_refs", "source_excerpt",
                         "authored_narration"}:
            continue
        if value and any(token in key_lower for token in
                         ("code", "snippet", "query", "html", "source")):
            if isinstance(value, (list, tuple)):
                code_values.extend(str(x) for x in value)
            elif isinstance(value, str):
                code_values.append(value)
    code_values.extend(re.findall(r"```(?:[a-z0-9_+-]+)?\s*([\s\S]*?)```", text, re.I))
    code_values.extend(re.findall(r"`([^`]+)`", text))
    code_lines: list[str] = []
    for value in code_values:
        for line in str(value).splitlines():
            line = line.strip()
            if line and line not in code_lines:
                code_lines.append(line)

    files: list[str] = []
    file_pattern = r"\b[\w./-]+\.(?:html?|css|js|ts|py|json|md|txt|csv|jsx|tsx)\b"
    for value in re.findall(file_pattern, text, re.I):
        if value not in files:
            files.append(value)
    urls = re.findall(
        r"(?:https?://)?[a-z0-9][a-z0-9.-]*\.(?:dev|com|org|net|io|test)"
        r"(?:/[a-z0-9_./-]+)?", text, re.I)
    paths = re.findall(r"(?<!\w)/(?:[\w.-]+/)*[\w.-]+", text)
    numbers = re.findall(r"\b\d+(?:\.\d+)?(?:px|ms|%)?\b", text, re.I)
    return {
        "visual": visual,
        "title": _short_scene_text(title, 54),
        "raw_title": str(title),
        "definition": _short_scene_text(definition, 150),
        "raw_text": text,
        "code": code_lines,
        "files": files,
        "urls": urls,
        "paths": paths,
        "numbers": numbers,
        "example": _short_scene_text(
            visual.get("concept_example") or (code_lines[0] if code_lines else definition), 72
        ),
    }


def _content_fills(design_id: str, scene: Any, resolved: dict[str, Any]) -> dict[str, Any]:
    """Derive template slot values from the current scene/manuscript.

    Explicit ``scene.visual['dz_fills']`` values always win.  The remaining
    values are conservative, slot-aware substitutions: code slots get code,
    file slots get files, labels get the current concept, and explanatory
    slots get the current definition.  This prevents a matching design from
    displaying an unrelated registry example.
    """
    if scene is None:
        return resolved
    design_id = legacy_design_id(design_id) or design_id
    info = DZ_REGISTRY.get(design_id, {})
    visual = getattr(scene, "visual", {}) or {}
    content = _scene_content(scene)
    slots = info.get("slots", {})
    explicit = {}
    for key in ("dz_fills", "design_fills", "fills"):
        value = visual.get(key)
        if isinstance(value, dict):
            explicit.update(value)
    for key in ("template_data", "template_data_overrides"):
        value = visual.get(key)
        if isinstance(value, dict):
            explicit.update(value)
    explicit.update({k: visual[k] for k in slots if k in visual})
    resolved.update({k: v for k, v in explicit.items() if k in slots})

    title = content["title"]
    definition = content["definition"]
    example = content["example"]
    code = content["code"]
    files = content["files"]
    paths = content["paths"]
    urls = content["urls"]
    text = content["raw_text"]

    def put(key: str, value: Any, *, force: bool = False) -> None:
        if key not in slots or key in explicit or (not force and value in (None, "", [])):
            return
        if force or resolved.get(key) in (None, ""):
            resolved[key] = value

    # Common slot semantics shared by many of the registered designs.
    for key in slots:
        low = key.lower()
        if low == "title_text" and design_id == "d-03":
            # An HTML document title is source content, never the scene heading.
            continue
        if low in {"title_text", "render_title", "render_h1", "app_name",
                   "class_name", "fn_name", "name", "button", "component"}:
            put(key, title, force=True)
        elif low in {"content", "body", "text", "render_content", "message",
                     "note", "description", "mutation_value"}:
            put(key, example or definition, force=True)
        elif "file" in low and files:
            index = re.search(r"(?:file|_)(\d+)", low)
            pos = int(index.group(1)) - 1 if index else 0
            put(key, files[pos] if pos < len(files) else files[0], force=True)
        elif ("code" in low or low.endswith("_lines") or low in {"query", "query_full"}) and code:
            index = re.search(r"(?:code|line|layer|_)(\d+)", low)
            if index and len(code) > 1:
                pos = int(index.group(1)) - 1
                put(key, code[pos] if pos < len(code) else code[-1], force=True)
            else:
                put(key, "\n".join(code[:8]), force=True)
        elif low in {"url", "domain"} and urls:
            put(key, urls[0], force=True)
        elif low.endswith("_path") or low in {"path", "final_path", "current_file", "target_file"}:
            if paths:
                put(key, paths[0], force=True)
        elif low.startswith("port_"):
            port = re.search(r"\b(?:port\s*)?(\d{2,5})\b", text, re.I)
            if port:
                put(key, port.group(1), force=True)

    if design_id == "d-03":
        # Render only HTML actually supplied by this scene. The old defaults
        # invented a title, meta tags, external CSS, and body elements that
        # were sometimes absent from the lesson being taught.
        source_candidates: list[list[str]] = []
        for key, value in visual.items():
            if key.lower() not in {"code", "html", "html_source", "source_code", "source"}:
                continue
            if isinstance(value, (list, tuple)):
                source_candidates.append([str(line) for line in value])
            elif isinstance(value, str):
                source_candidates.append(value.splitlines())
        for step in visual.get("desktop_steps") or []:
            if not isinstance(step, dict):
                continue
            if step.get("op") == "type" and step.get("text"):
                source_candidates.append(str(step["text"]).splitlines())
            code_action = step.get("code")
            if isinstance(code_action, dict):
                lines = code_action.get("l", [])
                if isinstance(lines, (list, tuple)):
                    source_candidates.append([str(line) for line in lines])
        source_lines = max(source_candidates, key=len, default=[])
        source_text = "\n".join(source_lines)
        doctype = re.search(r"(?im)^\s*(<!DOCTYPE\s+[^>]+>)", source_text)
        put("doctype_line", doctype.group(1) if doctype else "", force=True)
        html_open = re.search(r"(?im)^\s*(<html\b[^>]*>)", source_text)
        put("html_open", html_open.group(1) if html_open else "<html>", force=True)
        title_match = re.search(r"<title\b[^>]*>(.*?)</title\s*>", source_text, re.I | re.S)
        title_line = f"<title>{title_match.group(1).strip()}</title>" if title_match else ""
        put("title_line", title_line, force=True)
        head_match = re.search(r"<head\b[^>]*>([\s\S]*?)</head\s*>", source_text, re.I)
        head_source = head_match.group(1) if head_match else ""
        head_rows = [line.strip() for line in head_source.splitlines()
                     if line.strip() and not re.search(r"</?title\b", line, re.I)]
        if not head_rows and head_source:
            head_rows = re.findall(r"<(?!(?:title)\b)[^>]+>", head_source, re.I)[:6]
        put("head_elements", head_rows[:6], force=True)
        body_match = re.search(r"<body\b[^>]*>([\s\S]*?)</body\s*>", source_text, re.I)
        body_source = body_match.group(1) if body_match else ""
        body_rows = []
        for line in body_source.splitlines():
            line = line.strip()
            if line and re.search(r"</?(?:header|nav|main|section|article|footer|h[1-6]|p|a|img|div|button)\b", line, re.I):
                body_rows.append(line)
        if not body_rows and body_source:
            body_rows = re.findall(
                r"<(?:header|nav|main|section|article|footer|h[1-6]|p|a|img|div|button)\b[^>]*>(?:[^<]*|<[^/][^>]*>[^<]*</[^>]+>)*",
                body_source, re.I,
            )[:8]
        put("body_elements", body_rows[:8], force=True)

    # High-value diagrams get more precise substitutions than the generic
    # slot rules above.
    if design_id == "d-01":
        method = re.search(r"\b(GET|POST|PUT|PATCH|DELETE)\b", text, re.I)
        put("method", method.group(0).upper() if method else "", force=True)
        put("path", paths[0] if paths else "", force=True)
        status = re.search(r"\b[1-5]\d{2}\b[^,.;]*", text)
        put("status", status.group(0) if status else "", force=True)
    elif design_id == "d-02":
        ip = re.search(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", text)
        put("ip", ip.group(0) if ip else "", force=True)
    elif design_id == "d-05":
        folder = re.search(r"\bmkdir\s+([\w./-]+)", text, re.I)
        if not folder:
            folder = re.search(
                r"\b(?:project\s+)?folder\s+(?:named|called)\s+([\w./-]+)",
                text, re.I)
        root = folder.group(1) if folder else ""
        put("root_folder", root, force=True)
        if files:
            put("files", "\n".join(files[:6]), force=True)
        else:
            put("files", "", force=True)
        absolute_path = next((path for path in paths if path.startswith("/")), "")
        put("pwd_path", absolute_path, force=True)
    elif design_id == "d-06":
        put("current_file", str(visual.get("source_file") or ""), force=True)
        put("target_file", str(visual.get("target_file") or ""), force=True)
    elif design_id == "d-19":
        put("filename", str(visual.get("file") or (files[0] if files else "")), force=True)
        code_preview = "\n".join(code[:8]) if code else ""
        put("code_lines", code_preview, force=True)
        put("render_title", title, force=True)
        put("render_h1", title, force=True)
    elif design_id in {"d-53", "d-57", "d-58"} and code:
        for i, line in enumerate(code[:4], 1):
            put(f"code_{i}", line, force=True)
    elif design_id in {"d-25", "d-33", "d-59", "d-65"}:
        tables = re.findall(r"\b(?:from|join|table)\s+([a-z_][\w-]*)", text, re.I)
        if tables:
            put("table_a", tables[0], force=True)
            put("table_b", tables[1] if len(tables) > 1 else tables[0], force=True)

    if design_id == "d-01" and not re.search(r"\b[1-5]\d{2}\b", text):
        resolved["status"] = ""
    # The visual library's slot defaults are demonstration samples, not lesson
    # evidence. Clear any unedited sample value that the scene never mentions.
    evidence = content["raw_text"].casefold()
    for key, default in slots.items():
        value = resolved.get(key)
        if key in explicit or value != default or value in (None, "", []):
            continue
        sample = "\n".join(str(part) for part in value) if isinstance(value, (list, tuple)) else str(value)
        sample = sample.strip()
        if sample and sample.casefold() not in evidence:
            resolved[key] = "" if isinstance(value, str) else []
    return resolved


def steps_for_design(design_id: str, scene: Any = None, fills: dict | None = None,
                     teacher_id: str = "", learner_style: str = "") -> list[dict]:
    """Return a list of step dicts with {dz:{frag, fills, beat}, say, w} pairs.

    Beat 0 mounts the template (DZ.mount).
    Beats 1+ advance the reveal (DZ.beat).

    Parameters
    ----------
    design_id    : str  – one of the keys in DZ_REGISTRY (e.g. "d-01").
    scene        : Scene, optional – used to extract slot values and profile hints.
    fills        : dict, optional – explicit slot overrides.
    teacher_id   : str  – teacher persona key ("guide"|"mapper"|"challenger"|"coach"|"storyteller").
    learner_style: str  – learner style key ("visual"|"auditory"|"kinesthetic"|"reading").
    """
    canonical_id = canonical_design_id(design_id) or design_id
    legacy_id = legacy_design_id(design_id) or design_id
    info = DZ_REGISTRY.get(legacy_id)
    if info is None:
        return []

    # Resolve fills: defaults → scene.visual → explicit overrides
    resolved: dict = {k: v for k, v in info.get("slots", {}).items()}
    if scene is not None:
        visual = getattr(scene, "visual", {}) or {}
        for k in resolved:
            if k in visual:
                resolved[k] = str(visual[k])
        # Pull teacher/learner from scene visual if not passed explicitly
        if not teacher_id:
            teacher_id = visual.get("teacher_id", "") or visual.get("adaptive_teacher", "")
        if not learner_style:
            learner_style = visual.get("adaptive_learning_style", "") or visual.get("learning_style", "")
    # A teacher can be selected without an explicit learner profile.  Use the
    # visual script as the neutral default in that case; otherwise the
    # teacher's persona would change only the opening card while every DZ
    # phase kept the generic registry narration.
    if teacher_id and not learner_style:
        learner_style = "visual"
    # Replace registry demo values with content derived from this scene.  An
    # explicit `fills=` argument is applied immediately afterwards so callers
    # still have the final override.
    resolved = _content_fills(legacy_id, scene, resolved)
    if fills:
        resolved.update(fills)
    resolved = {key: _clean_template_text(value)
                for key, value in resolved.items()}

    # Apply tailored narration (teacher × learner style)
    base_beats = info.get("beats", [{"i": 0, "say": ""}])

    # If the scene has its own narration, use it split into beats
    # rather than the registry's fixed beat text.
    # The registry beats are authoritative only when no scene narration exists
    # (i.e. when this is a standalone DZ scene built directly from dz_designs).
    n_registry_beats = max(b["i"] for b in base_beats) + 1
    scene_narration = ""
    if scene is not None:
        scene_narration = getattr(scene, "narration", "") or ""
    if scene_narration.strip():
        # Split scene narration into sentences and distribute *all* of it
        # across the visual beats.  The old implementation used floor
        # division and then forced one sentence into every beat.  That had
        # two bad consequences: long scripts were silently truncated, while
        # short scripts produced trailing silent beats (a blank frame while
        # the next scene was already being narrated).  Both are especially
        # noticeable in the capture renderer because each beat has its own
        # post-speech hold.
        import re as _re
        raw_sentences = [
            s.strip() for s in _re.split(r"(?<=[.!?])\s+", scene_narration.strip())
            if s.strip()
        ]
        if raw_sentences:
            # A scene's narration is authoritative. Never append registry
            # sample lines: those can describe a different example than the
            # learner sees. Use only as many visual beats as the script has.
            n_b = min(n_registry_beats, len(raw_sentences))
            scene_beat_says: list[str] = []
            total = len(raw_sentences)
            # Round-robin balanced partition: the first `remainder` beats
            # receive one additional sentence and the authored order is kept.
            base, remainder = divmod(total, n_b)
            idx = 0
            for bi in range(n_b):
                take = base + (1 if bi < remainder else 0)
                scene_beat_says.append(" ".join(raw_sentences[idx:idx + take]))
                idx += take
            base_beats = [
                {"i": bi, "say": scene_beat_says[bi] if bi < len(scene_beat_says) else ""}
                for bi in range(n_b)
            ]

    try:
        from aivideo.dz_narration import apply_narration, has_pause, strip_pause
        # An authored scene already has a lesson-specific explanation.  The
        # catalogue persona scripts are reusable examples, not a replacement
        # for that explanation; applying them here caused wrong subjects,
        # “Beat 1” mechanical language, and narration/visual mismatches.  Keep
        # teacher and learner metadata for the renderer's pacing and layout,
        # while preserving the authored voice.
        if scene_narration.strip():
            beats = base_beats
        else:
            beats = apply_narration(base_beats, legacy_id, teacher_id, learner_style)
    except Exception:
        beats = base_beats

    n_beats = max(b["i"] for b in beats) + 1

    steps = []
    for beat_i in range(n_beats):
        beat_says = [b["say"] for b in beats if b["i"] == beat_i]
        say_raw = " ".join(beat_says) if beat_says else ""
        paused = any(b.get("pause") for b in beats if b["i"] == beat_i)

        # Challenger scripts embed [PAUSE] – convert to pause beat
        try:
            if has_pause(say_raw):
                paused = True
                say_raw = strip_pause(say_raw)
        except Exception:
            pass

        # `design` is the canonical runtime payload.  `dz` remains a
        # read-only compatibility alias for older callers and tests; it is
        # never used by the new modular browser runtime.
        design_payload = {"beat": beat_i}
        legacy_payload = {"beat": beat_i}
        step: dict = {
            "design": design_payload,
            "dz": legacy_payload,
            "say": say_raw,
            # w = post-speech hold so the learner can absorb the visual.
            # h.say() in design_stage_v28.html already waits for speech to
            # finish; h.sl(w) then adds this hold on top.
            # Short beats (< 6 words): 800 ms hold – animation finishes first.
            # Medium beats (6-14 words): 500 ms – animation well settled.
            # Long beats (15+ words): 300 ms – narration is the hold itself.
            "w": _post_hold_ms(say_raw),
        }

        if beat_i == 0:
            design_payload.update({
                "frag": canonical_id,
                "fills": dict(resolved),
                "beat": 0,
            })
            legacy_payload.update({
                "frag": legacy_id,
                "fills": dict(resolved),
                "beat": 0,
            })

        if paused:
            design_payload["pause"] = True
            legacy_payload["pause"] = True

        steps.append(step)

    return steps


def _tts_ms(text: str) -> int:
    """Estimate TTS duration in milliseconds (2.6 words/sec × 1000)."""
    words = len(text.split())
    return max(500, int(words / 2.6 * 1000))


def _post_hold_ms(text: str) -> int:
    """Post-speech hold in milliseconds – time for learner to absorb the visual.

    h.say() already waits for speech to finish; this is added on top via h.sl().
    - No text (silent beat): 1200 ms so the frame is captured fully rendered.
    - Very short (1-5 words): 900 ms – animation is still transitioning.
    - Short (6-10 words): 700 ms – transition finishes during speech; small top-up.
    - Medium (11-18 words): 450 ms – narration itself is the natural pause.
    - Long (19+ words): 250 ms – speech is long; minimal hold needed.
    """
    words = len(text.split())
    if words == 0:
        return 1200
    if words <= 5:
        return 900
    if words <= 10:
        return 700
    if words <= 18:
        return 450
    return 250

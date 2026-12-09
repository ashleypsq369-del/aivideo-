"""Tailored narration scripts for DZ designs × teacher personas × learner styles.

Each entry is a list of beat narrations — one string per beat — matching the
beat count in dz_designs.DZ_REGISTRY.  The engine merges these over the base
registry beats at render time.

Structure
---------
SCRIPTS[design_id][teacher_id][learner_style] = [beat_0_say, beat_1_say, ...]

Where:
  design_id    : e.g. "d-01"
  teacher_id   : "guide" | "mapper" | "challenger" | "coach" | "storyteller"
  learner_style: "visual" | "auditory" | "kinesthetic" | "reading"

A missing teacher or learner key means: use the base registry narration.
Partial lists are padded with base beats at the end.

The analogy/story layer
-----------------------
Each teacher has a signature analogy per design that is embedded in beat 0
(the opening beat) or beat 1 (after the visual appears).  The analogy is
the same concept, same idea — different vehicle.

  GUIDE:       step-by-step + "we" language + simple metaphor
  MAPPER:      shows the complete map first + cross-lesson context
  CHALLENGER:  question before reveal + pause marker [PAUSE]
  COACH:       one sentence + immediate quiz question
  STORYTELLER: situation → concept name → back to situation

Usage in the pipeline
---------------------
    from aivideo.dz_narration import narration_for
    beats = narration_for("d-01", teacher_id="guide", learner_style="auditory")
    # beats is a list of strings, one per beat
    # steps_for_design() calls this automatically when teacher/learner are set
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Script library
# Each entry: [beat_0, beat_1, beat_2, ...]   (must match beat count in DZ_REGISTRY)
# ---------------------------------------------------------------------------

SCRIPTS: dict[str, dict[str, dict[str, list[str]]]] = {

    # ── D-01: HTTP request and response ────────────────────────────────────

    "d-01": {
        "guide": {
            "visual": [
                "Watch the left side of the diagram — that round shape is your browser. "
                "It is about to do something. We call what it does a request.",
                "Watch the amber arrow leave. We are sending a GET message across the internet — "
                "asking for the page at that address.",
                "The server on the right receives our message and finds the file we asked for.",
                "The green arrow brings the answer back — a 200 means success, "
                "and it carries the HTML we asked for.",
                "Our browser reads that HTML and builds the page you can see. "
                "That is the full cycle — five steps, under a second.",
            ],
            "auditory": [
                "Let me walk you through this slowly. You type an address and press Enter. "
                "Your browser — Chrome, Firefox, whatever you use — takes that address "
                "and writes a message. We call that message an HTTP request. "
                "Think of it like writing a letter: you write what you want, then post it.",
                "That message travels through the internet — cables under the ocean, "
                "signals between towers — until it arrives at the web server. "
                "The server is just another computer running all the time, waiting for letters.",
                "The server opens your letter. It says GET slash index.html. "
                "The server goes and finds that file on its hard drive.",
                "It writes a reply — a response — and sends it back along the same route. "
                "The response says 200 OK, which means: I found it, here it is, "
                "and it has the HTML attached.",
                "Your browser receives that HTML and draws the page on screen. "
                "Every website you have ever visited went through these exact five steps.",
            ],
            "kinesthetic": [
                "Open your browser right now — any browser. "
                "Put your finger on the address bar. "
                "When you press Enter, your browser is about to send a request. "
                "Pause here — predict: what do you think leaves your computer?",
                "Press Enter on any URL. Watch the loading spinner. "
                "That spinner is your browser waiting for the response. "
                "The request is in-flight right now.",
                "The server on the other end received your request. "
                "Look in DevTools Network tab — you can see it arrive there. "
                "The server is finding the file.",
                "The response comes back. In DevTools, you will see status 200 "
                "and a size in kilobytes — that is the HTML file you just received.",
                "Your browser painted the page from that HTML. "
                "Now try it again — this time watch the Network tab the whole time.",
            ],
            "reading": [
                "Request: a structured message from your browser to a server. "
                "It has a method (GET = retrieve), a URL (the address), "
                "and optional headers (browser version, language preference). "
                "See the labels on screen.",
                "Transit: the request travels as TCP packets across the internet. "
                "Routing decisions happen at every network node. "
                "The annotations show the path.",
                "Server: receives the request, looks up the URL in its file system "
                "or database, prepares a response object.",
                "Response: contains a status code (200 = OK, 404 = not found, "
                "500 = server error), headers, and the body — the HTML, CSS, or JSON. "
                "See the annotation for the full status code table.",
                "Render: the browser parses the HTML, builds the DOM, applies CSS, "
                "runs JavaScript, and paints pixels. "
                "This whole pipeline is covered in L097 — Application Performance.",
            ],
        },
        "mapper": {
            "visual": [
                "Before we look at any one step — here is the complete five-step cycle. "
                "Browser, request, cloud, server, response, render. "
                "You will see this same shape in L034 fetch, L071 auth, and every network lesson.",
                "Step 1: the GET request leaves. "
                "Same arrow, same direction, in every network diagram we will ever draw.",
                "Step 2: the server processes. "
                "In L067 this will be FastAPI. In L082 this will be a React backend call. "
                "Same position on the map.",
                "Step 3: 200 OK. "
                "In L069 you will learn all the status codes. "
                "200 is the most important — it means success.",
                "Step 4: render. "
                "In L097 you will learn why this step is slow — and how to fix it. "
                "For now, notice it is the last step. The cycle is complete.",
            ],
            "auditory": [
                "Think of this as the master map for every network concept you will learn. "
                "HTTP request and response is the foundation. "
                "In L034 you will write it in JavaScript. "
                "In L054 you will write it in Python. "
                "In L061 it is the entry point of your FastAPI backend. "
                "Same five steps — always.",
                "The request arrow is the same in every network diagram. "
                "Same direction. Same meaning. "
                "When you see it in authentication or fetch or REST, "
                "you will recognise it because you built the map here.",
                "The server box is the backend. "
                "In L001 it is a static file server. "
                "In L067 it is SQLAlchemy returning database rows. "
                "Same position on the map.",
                "The response arrow is the same as the data payload in every lesson. "
                "200 today, JSON data in L034, a JWT token in L072. "
                "Same arrow.",
                "The render step is the client-side React in CL05. "
                "Same position on the map — always at the end. "
                "The map does not change.",
            ],
        },
        "challenger": {
            "visual": [
                "Look at the diagram. Browser on the left, server on the right. "
                "I am about to show you beat 1 — the request leaving. "
                "Before it appears: what is the name of the protocol that carries this request? "
                "[PAUSE]",
                "HTTP. HyperText Transfer Protocol. "
                "Now beat 2: before the server appears — "
                "what does the server need to do when it receives a GET request?",
                "Find the file. Correct. "
                "Now: what number comes back when it finds the file successfully? [PAUSE]",
                "200. That is the HTTP success code. "
                "Now: name two HTTP codes that mean failure. [PAUSE]",
                "404 — not found. 500 — server error. "
                "You just walked through the whole cycle from memory. "
                "That is what understanding looks like.",
            ],
            "auditory": [
                "Before I explain anything — a question. "
                "When you type a web address and press Enter, "
                "what do you think your browser actually does? "
                "Say your answer before the next beat appears. [PAUSE]",
                "Now I will show you. Watch the arrow. "
                "Was your prediction close? "
                "Before beat 3: what do you think the server does "
                "when it receives that message? [PAUSE]",
                "It finds the file. "
                "What does it send back? Name the parts. [PAUSE]",
                "A status code — 200. And a body — the HTML. "
                "Before the last beat: what does the browser do with the HTML? [PAUSE]",
                "It builds the page. "
                "Five questions, five correct answers. "
                "You understood this before I explained it.",
            ],
            "kinesthetic": [
                "Before this beat appears — open DevTools Network tab. "
                "Reload this page. Find the first row. "
                "What is the method in that row? [PAUSE]",
                "GET. That is what the diagram shows. "
                "Now look at the status column. What number is there? [PAUSE]",
                "200. That is beat 3. "
                "Now click on that row — find the response headers. "
                "What is Content-Type? [PAUSE]",
                "text/html. That is the body of the response. "
                "Now close DevTools. "
                "Before the last beat: describe the render step in your own words. [PAUSE]",
                "The browser parses HTML, builds the DOM, paints the page. "
                "You read it in DevTools — now you have seen it happen.",
            ],
        },
        "coach": {
            "visual": [
                "Beat 0: browser prepares a GET request. "
                "Before beat 1: what is a GET request? Say it.",
                "Beat 1: request travels to the server. "
                "Before beat 2: name the protocol that carries it.",
                "Beat 2: server processes the request. "
                "Before beat 3: what status code means success?",
                "Beat 3: response returns with status 200. "
                "Before beat 4: name one status code that means the file was not found.",
                "Beat 4: browser renders. "
                "Final question: how long does the whole five-step cycle take? "
                "Order of magnitude — milliseconds, seconds, or minutes?",
            ],
            "auditory": [
                "Five beats, five questions. "
                "Beat 0: the browser sends a request. "
                "What is the name of the protocol? Say it now.",
                "HTTP. Good. "
                "Beat 1: the request travels. "
                "What carries it physically across the internet?",
                "TCP packets through cables. "
                "Beat 2: the server receives. "
                "What is the first thing it does?",
                "It looks up the URL. "
                "Beat 3: the response returns. "
                "What is in the body of a typical first response?",
                "HTML. "
                "Beat 4: the browser renders. "
                "What does the browser build from the HTML?",
            ],
            "kinesthetic": [
                "Beat 0. Open DevTools Network tab now. "
                "Reload. Find the first row. What method is listed?",
                "GET. Right. "
                "Beat 1. What is the status code on that row?",
                "200. "
                "Beat 2. Click on the row. Open Response Headers. "
                "What is Content-Type?",
                "text/html. "
                "Beat 3. Click on the Response tab. "
                "What is the first tag in the response body?",
                "DOCTYPE or html. "
                "Beat 4. Close DevTools. "
                "You just verified every step of this diagram in a real browser.",
            ],
        },
        "storyteller": {
            "visual": [
                "A restaurant. You are at the table — that is the browser. "
                "The kitchen is across town — that is the server. "
                "Watch beat 1: the waiter is about to leave. "
                "That waiter is your request.",
                "The waiter leaves with your order. "
                "In HTTP, your order says GET slash index.html. "
                "The waiter carries it to the kitchen.",
                "The kitchen — the server — receives the order and starts preparing. "
                "It finds the ingredients: the HTML file.",
                "The waiter returns with your meal — the response. "
                "It says 200, which in restaurant language means: "
                "your order is ready and here it is.",
                "You enjoy the meal. The browser renders the page. "
                "Every website you visit is you placing an order "
                "and the kitchen delivering it — in under a second.",
            ],
            "auditory": [
                "Imagine you call a takeaway. You say what you want. "
                "That phone call is the GET request — you are asking for something specific. "
                "The person who picks up writes down your order. "
                "That is the server logging your request.",
                "The shop prepares your food. "
                "The server finds the file, adds the headers, writes the response. "
                "You are waiting, expecting your meal.",
                "The delivery driver picks it up. "
                "In HTTP, that driver is the response travelling through the internet "
                "back to your browser.",
                "The food arrives at your door. "
                "Status 200 means: order delivered successfully. "
                "The delivery contains your food — in HTTP, it contains the HTML.",
                "You eat the meal. The browser renders the HTML into a visible page. "
                "The story of every web page load: "
                "a phone call, a kitchen, a delivery, a meal. "
                "And it all happens in the time it takes to blink.",
            ],
        },
    },

    # ── D-07: CSS box model ────────────────────────────────────────────────

    "d-07": {
        "guide": {
            "visual": [
                "Look at the innermost blue box. That is the content — "
                "the text or image the element holds. Width and height control this box.",
                "Now watch the green ring appear around it. "
                "That is padding — transparent space between the content and the border. "
                "Padding makes an element feel less cramped.",
                "The dark ring is the border — the visible line. "
                "It sits outside the padding.",
                "The outer grey ring is margin — space outside the border. "
                "It pushes other elements away. You cannot see margin, but you can feel it.",
                "Now look at the right panel. With content-box, "
                "the total width is content plus padding plus border — "
                "often wider than you intended. "
                "With border-box, width stays what you set. "
                "Always use border-box.",
                "One rule: put star, star-before, star-after, box-sizing colon border-box "
                "at the top of every stylesheet. Done. Never think about this again.",
            ],
            "auditory": [
                "Every HTML element is four nested rectangles. "
                "Start from the inside and work out. "
                "The innermost one is the content area — "
                "where the text or image lives. "
                "Width and height set the size of this rectangle.",
                "Outside the content sits padding. "
                "Padding is transparent space. "
                "It is part of the element's visible background — "
                "so if the element has a background colour, padding shows that colour.",
                "Outside padding sits the border. "
                "The border is the visible line. "
                "Three properties: border-width, border-style, border-colour. "
                "Or use the shorthand: border colon one pixel solid hash CCC.",
                "Outside the border sits margin. "
                "Unlike padding, margin is completely transparent — "
                "it has no background colour. "
                "It just pushes other elements away.",
                "Here is the trap. With the default content-box, "
                "if you set width to 300 pixels and add 20 pixels of padding on each side, "
                "the element takes up 340 pixels on screen. "
                "That surprises every beginner. "
                "With border-box, the same element stays at 300 pixels. "
                "The padding fits inside.",
                "The fix is one line of CSS at the top of your stylesheet: "
                "star, star-before, star-after, box-sizing colon border-box. "
                "Every developer does this. "
                "Consider it part of your HTML boilerplate.",
            ],
            "kinesthetic": [
                "Open your project in a browser. Right-click any element and inspect it. "
                "In DevTools, you will see the box model diagram — "
                "content blue, padding green, border yellow, margin orange. "
                "That is the same diagram on screen. "
                "Find it on a real element before continuing.",
                "In DevTools, hover over the padding number and change it. "
                "Watch the element grow. "
                "That is the content-box problem — padding adds to the size.",
                "Now add box-sizing colon border-box to that element in DevTools. "
                "Change the padding again. "
                "Notice the total size stays the same. "
                "The padding ate into the content instead of expanding the element.",
                "Now check the margin. Click on the outer orange zone. "
                "Change the margin value. "
                "Watch the surrounding elements shift. "
                "Margin controls spacing between elements, not inside them.",
                "Add this to your stylesheet now: "
                "star, star-before, star-after, open brace, "
                "box-sizing colon border-box, close brace. "
                "Reload. Every element on your page now uses border-box.",
                "One rule added, dozens of layout bugs prevented. "
                "Every professional CSS file starts with this.",
            ],
            "reading": [
                "content: the innermost area. "
                "width and height properties size this area in content-box mode. "
                "Default sizing model.",
                "padding: the space between content and border. "
                "Part of the visible background. "
                "padding-top, padding-right, padding-bottom, padding-left "
                "or the shorthand: padding: top right bottom left.",
                "border: the drawn line around padding and content. "
                "border: 1px solid #ccc sets width, style, and colour together. "
                "Adds to total rendered width in content-box mode.",
                "margin: the transparent space outside the border. "
                "Separates this element from adjacent elements. "
                "Adjacent vertical margins collapse to the larger of the two values.",
                "box-sizing: content-box (default) — "
                "total width = content + left padding + right padding + left border + right border. "
                "box-sizing: border-box — "
                "total width = stated width (padding and border fit inside).",
                "Standard reset: *, *::before, *::after { box-sizing: border-box; } "
                "Apply at the top of every stylesheet. "
                "Reference: MDN Web Docs — CSS box model.",
            ],
        },
        "challenger": {
            "visual": [
                "Four rings. Before beat 1: "
                "which ring is part of the element's visible background — padding or margin? [PAUSE]",
                "Padding. It shares the background colour. "
                "Before beat 2: "
                "if width is 300px, padding is 20px each side, border is 1px each side — "
                "what is the total rendered width with content-box? [PAUSE]",
                "342 pixels. "
                "Before beat 3: "
                "what property do you set to stop that arithmetic? [PAUSE]",
                "box-sizing: border-box. "
                "Before beat 4: "
                "do adjacent vertical margins add together or collapse? [PAUSE]",
                "They collapse to the larger value. "
                "You just walked through every important rule about the box model from memory.",
                "One line. Add it to your stylesheet now.",
            ],
        },
        "storyteller": {
            "auditory": [
                "Imagine a gift box. "
                "The toy inside is the content. "
                "The bubble wrap is the padding — it protects the content and fills the box. "
                "The cardboard is the border — the visible container. "
                "The gap on the shelf is the margin.",
                "Now imagine you ordered a 30 centimetre box. "
                "You put in 2 centimetres of bubble wrap on each side. "
                "With content-box sizing, the box you receive is 34 centimetres. "
                "That is the padding-surprise every beginner faces.",
                "With border-box sizing, the box stays 30 centimetres. "
                "The bubble wrap compresses the content area instead of expanding the box. "
                "Same gift, same wrapping, same shelf space.",
                "The moral: always use border-box. "
                "It is like ordering a shelf that fits, not one that might fit.",
                "One rule, top of every stylesheet: star box-sizing border-box. "
                "Your future self will thank you.",
                "Now you understand why every CSS framework starts with this rule. "
                "It is the gift box that always fits.",
            ],
        },
    },

    # ── D-13: Git three zones ──────────────────────────────────────────────

    "d-13": {
        "guide": {
            "auditory": [
                "Git has three places your files live. "
                "Think of it like a photographer's workflow. "
                "Working tree: you are still taking photos — files you are editing. "
                "Staging area: the photos you have selected for the album. "
                "Repository: the finished albums, saved forever.",
                "git add moves a file from your camera roll to the selection tray. "
                "It does not upload anything. It is just selection.",
                "git commit saves everything in the selection tray as one permanent snapshot. "
                "Every commit has an identifier, a message, and a timestamp.",
                "git status shows you exactly which zone each file is in. "
                "Green means staged. Red means changed but not staged. "
                "Run it after every change — it is your compass.",
                "git reset undoes a stage. "
                "The file goes back to working tree. "
                "The commit history never changes. "
                "You cannot corrupt the past with git reset.",
            ],
        },
        "challenger": {
            "visual": [
                "Three zones. Before beat 1: "
                "which zone holds files you are currently editing — "
                "working tree, staging, or repository? [PAUSE]",
                "Working tree. "
                "Before beat 2: "
                "which command moves a file from working tree to staging? [PAUSE]",
                "git add. "
                "Before beat 3: "
                "you staged a file by mistake. "
                "Which command moves it back to working tree? [PAUSE]",
                "git reset. "
                "Before beat 4: "
                "git status shows a file in red. "
                "Which zone is it in? [PAUSE]",
                "Working tree — changed but not staged. "
                "You know the three zones without looking at the diagram.",
            ],
        },
        "storyteller": {
            "visual": [
                "A building site. Working tree: construction in progress — bricks everywhere. "
                "Staging area: the inspector's checklist — what you plan to sign off. "
                "Repository: the official blueprint archive — permanent record.",
                "git add: the inspector ticks a completed section. "
                "It is on the list now — not in the archive yet.",
                "git commit: the architect signs off the inspection. "
                "Everything on the list goes into the official record.",
                "git status: the inspector reads you the current checklist. "
                "Green: on the list. Red: finished work not yet listed.",
                "git reset: the inspector removes something from the list. "
                "The work does not disappear — it goes back to in-progress. "
                "The official record never changes.",
            ],
        },
    },

    # ── D-16: Decision fork (if/else) ─────────────────────────────────────

    "d-16": {
        "guide": {
            "auditory": [
                "Programming has only three patterns: do something, repeat something, or choose. "
                "The if statement is the choose pattern. "
                "It evaluates one condition — a question that is true or false — "
                "and runs different code depending on the answer.",
                "The YES path runs when the condition is true. "
                "Only this code executes — the NO code is completely skipped.",
                "The NO path runs when the condition is false. "
                "One path, never both.",
                "After the if-else, both paths join up. "
                "Code after the closing brace runs regardless of which path was taken.",
                "JavaScript uses truthiness to evaluate conditions. "
                "Zero, empty string, null, undefined, and NaN are falsy — "
                "everything else is truthy. "
                "An empty array is truthy. That surprises many people.",
            ],
        },
        "storyteller": {
            "auditory": [
                "Every decision in life is a crossroads. "
                "You are walking and you reach a fork in the road. "
                "The sign says: if you are over 18, go left. Otherwise, go right. "
                "That sign is your if statement.",
                "You walk down one road. "
                "You cannot walk down both. "
                "The other road still exists — but you do not take it.",
                "The roads eventually rejoin. "
                "Whatever happened on your road, you are back on the main path. "
                "Code after the if-else runs for everyone.",
                "JavaScript evaluates conditions using truthiness. "
                "The crossroads sign checks whether the condition is truthy. "
                "Zero means do not cross. One means cross. "
                "Empty string means do not cross. Any text means cross.",
                "Here are the five things that mean do not cross: "
                "zero, empty string, null, undefined, and NaN. "
                "Everything else means cross.",
            ],
        },
    },

    # ── D-23: Promise traffic light ────────────────────────────────────────

    "d-23": {
        "guide": {
            "auditory": [
                "When JavaScript sends a network request, it does not wait. "
                "It hands you a Promise — an object that represents a future result. "
                "The Promise starts in one state: pending. "
                "Think of it like handing your coat to a cloakroom attendant. "
                "You have a ticket. The coat is on its way.",
                "When the response arrives, the Promise fulfils. "
                "The .then handler runs with the data. "
                "Your coat has been found and is being brought to you.",
                "If something goes wrong — the server is down, the network fails — "
                "the Promise rejects. "
                "The .catch handler runs with the error. "
                "The cloakroom says: sorry, we cannot find your coat.",
                "async and await are the same three states, written to look synchronous. "
                "await pauses only the current async function — "
                "not the whole browser. "
                "Other tabs, other fetches, animations — they all keep running.",
                "The pause marker on screen shows exactly where await stops. "
                "Code below that line does not run until the Promise settles. "
                "Code elsewhere in the application runs freely.",
            ],
        },
        "challenger": {
            "visual": [
                "Three lights. Before beat 1: "
                "if fetch() is called and the request is still in-flight — "
                "which light is on? [PAUSE]",
                "Yellow — pending. "
                "Before beat 2: the server returns 200 OK. "
                "Which handler runs — .then or .catch? [PAUSE]",
                ".then. "
                "Before beat 3: the network is down. "
                "Which light turns on? [PAUSE]",
                "Red — rejected. "
                "Before beat 4: await pauses which scope — "
                "the current function, the whole app, or the browser tab? [PAUSE]",
                "Only the current async function. "
                "Three lights, three states. "
                "You can now diagnose any Promise without looking at this diagram.",
            ],
        },
    },

    # ── D-24: Class blueprint ──────────────────────────────────────────────

    "d-24": {
        "guide": {
            "auditory": [
                "A class is a blueprint. "
                "Think of an architect's drawing — it describes a house "
                "without being a house itself. "
                "The class defines what every Course object will look like "
                "and what it can do.",
                "The __init__ method runs when you create a new instance. "
                "It sets the initial state. "
                "Every instance gets its own copy of these values. "
                "They are independent.",
                "Methods are functions inside the class. "
                "They always receive self as the first argument. "
                "self is the specific instance the method is working on right now. "
                "It is how the method knows which Course's data to read or change.",
                "Calling Course with arguments creates an instance — "
                "a real object built from the blueprint. "
                "You can build as many as you want. "
                "Each one has its own data.",
                "Here are two instances. "
                "Same blueprint, different data. "
                "Changing one does not affect the other. "
                "They are independent objects in memory.",
                "self is the dot. "
                "course.complete() means: run complete() on this specific course. "
                "self inside that method refers to that same course.",
            ],
        },
        "storyteller": {
            "auditory": [
                "An architect draws a blueprint. "
                "The blueprint describes every room, every wall, every door. "
                "But a blueprint is not a house. "
                "You cannot live in a blueprint. "
                "The class is the blueprint.",
                "When a builder follows the blueprint and constructs a house, "
                "that house is an instance. "
                "Every house built from the same blueprint has the same structure "
                "but its own address, its own keys, its own history.",
                "The builder is Course() — the constructor call. "
                "You call it, Python builds an instance, "
                "and __init__ sets the starting values. "
                "title is the address. completed is the move-in status.",
                "Methods are what the house can do — or more precisely, "
                "what the occupant can do with it. "
                "complete() is like getting the keys: "
                "it changes the status of that specific house.",
                "Here are two houses from the same blueprint. "
                "One has the title HTML Basics — it is not completed yet. "
                "The other has CSS Layout — the occupant just got the keys.",
                "self means this house — the specific one you are standing in. "
                "Every method knows which house it is working on through self.",
            ],
        },
    },

    # ── D-45: OWASP threat map ─────────────────────────────────────────────

    "d-45": {
        "challenger": {
            "visual": [
                "Your application is at the centre. Six spokes, six attack categories. "
                "Before beat 1: "
                "what attack type involves putting SQL code inside a form field? [PAUSE]",
                "Injection. Spoke 1. "
                "Before beat 2: "
                "if a site stores passwords in plaintext and is breached — "
                "which spoke failed? [PAUSE]",
                "Broken authentication. The fix is bcrypt hashing. "
                "Before beat 3: "
                "a malicious script runs in another user's browser when they view a comment. "
                "Which spoke? [PAUSE]",
                "Cross-site scripting — XSS. "
                "Before beat 4: "
                "a regular user can delete another user's post by guessing the post ID. "
                "Which spoke? [PAUSE]",
                "Broken access control. Server-side authorisation check is missing. "
                "Before beat 5: "
                "you found your database admin panel at /admin with no password. "
                "Which spoke? [PAUSE]",
                "Security misconfiguration. "
                "And the last spoke — CSRF — is a forged request "
                "sent in a victim's authenticated session. "
                "Six spokes, six defences. You just produced a threat model.",
            ],
        },
        "mapper": {
            "visual": [
                "Security is not a checklist at the end. "
                "It is six architectural questions you ask at every decision point. "
                "This map covers the OWASP Top Ten — the most exploited vulnerabilities globally.",
                "Injection: every place user input touches SQL, shell commands, or templates. "
                "Parameterised queries close this door completely.",
                "Broken authentication: every entry point that checks identity. "
                "Hashing, rate-limiting, secure sessions — three controls, one spoke.",
                "XSS: every place your app renders user content in a browser. "
                "Output encoding and Content Security Policy close this door.",
                "Access control: every API endpoint. "
                "The check must happen on the server, not the client.",
                "Misconfiguration and CSRF: defaults and cross-origin state. "
                "Review environment configs. Use CSRF tokens and SameSite cookies. "
                "Six spokes, six questions, every code review.",
            ],
        },
    },

    # ── D-50: Full-stack architecture (capstone) ───────────────────────────

    "d-50": {
        "mapper": {
            "visual": [
                "This is the master map for your capstone. "
                "Every component you have built in CL01 through CL06 has a place here. "
                "Frontend from CL05, API from CL04, database from CL04, "
                "auth from L071, external APIs from L036.",
                "The frontend is the React or Next.js application from CL05. "
                "It lives in the browser, handles UI, and stores the JWT token.",
                "The API is the FastAPI service from CL04. "
                "It validates the token, runs business logic, and queries the database.",
                "The database is PostgreSQL from CL04. "
                "It is the only tier that persists data between sessions.",
                "JWT auth runs across both frontend and API. "
                "The frontend sends the token. The API verifies it. "
                "This is the pattern from L071 through L074.",
                "External APIs — payments, email, maps, AI — are services your API calls. "
                "Your frontend never calls them directly. "
                "This is the pattern from L036 and L057. "
                "Now draw your own version with your project's service names.",
            ],
        },
        "guide": {
            "visual": [
                "We are going to draw the architecture of your capstone together. "
                "Start from the browser — the learner using your app. "
                "That is the frontend box.",
                "The frontend talks to the API. "
                "We use HTTP and JSON — the same cycle from L001. "
                "The API is the FastAPI service we built in CL04.",
                "The API talks to the database. "
                "We use SQL — the queries from L064. "
                "The database is PostgreSQL.",
                "Authentication sits across both layers. "
                "The frontend stores and sends the JWT token. "
                "The API verifies it on every request. "
                "We built both sides in L071 and L072.",
                "If your project calls a third-party service, "
                "draw the external API box. "
                "Your API calls it — your frontend never does directly.",
                "This is your architecture diagram. "
                "Replace the labels with your own service names. "
                "Every line represents a decision you have already implemented.",
            ],
        },
    },
}


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def narration_for(
    design_id: str,
    teacher_id: str = "",
    learner_style: str = "",
) -> list[str] | None:
    """Return beat narrations for a design+teacher+learner combination.

    Returns a list of strings (one per beat) or None if no tailored script exists.
    When None is returned, the caller should use the base registry beats.
    """
    design_scripts = SCRIPTS.get(design_id)
    if not design_scripts:
        return None

    teacher_scripts = design_scripts.get(teacher_id)
    if not teacher_scripts:
        return None

    return teacher_scripts.get(learner_style)


def apply_narration(
    beats: list[dict],
    design_id: str,
    teacher_id: str = "",
    learner_style: str = "",
) -> list[dict]:
    """Apply tailored narration to a beat list, returning an updated copy.

    If no tailored script exists for this combination, returns beats unchanged.
    Partial scripts are padded with the original beats at the end.
    """
    scripts = narration_for(design_id, teacher_id, learner_style)
    if not scripts:
        return beats

    result = []
    for i, beat in enumerate(beats):
        if i < len(scripts):
            updated = dict(beat)
            updated["say"] = scripts[i]
            result.append(updated)
        else:
            result.append(beat)

    return result


def build_beat_say(
    design_id: str,
    teacher_id: str = "",
    learner_style: str = "",
    beat_index: int = 0,
) -> str | None:
    """Return the say text for a single beat, or None to use the base."""
    scripts = narration_for(design_id, teacher_id, learner_style)
    if scripts and beat_index < len(scripts):
        return scripts[beat_index]
    return None


# ---------------------------------------------------------------------------
# PAUSE marker handling
# Challenger scripts embed [PAUSE] markers to trigger the countdown ring.
# ---------------------------------------------------------------------------

PAUSE_MARKER = "[PAUSE]"


def has_pause(say: str) -> bool:
    return PAUSE_MARKER in say


def strip_pause(say: str) -> str:
    return say.replace(PAUSE_MARKER, "").strip()


def coverage_report() -> dict:
    """Return a summary of narration coverage."""
    total_designs = 64
    covered = len(SCRIPTS)
    teacher_coverage: dict[str, int] = {}
    learner_coverage: dict[str, int] = {}

    for design_id, teacher_map in SCRIPTS.items():
        for teacher_id, learner_map in teacher_map.items():
            teacher_coverage[teacher_id] = teacher_coverage.get(teacher_id, 0) + 1
            for learner_style in learner_map:
                learner_coverage[learner_style] = learner_coverage.get(learner_style, 0) + 1

    return {
        "total_designs": total_designs,
        "designs_with_tailored_narration": covered,
        "coverage_pct": round(100 * covered / total_designs),
        "teacher_coverage": teacher_coverage,
        "learner_coverage": learner_coverage,
        "total_scripts": sum(
            len(lm) for tm in SCRIPTS.values() for lm in tm.values()
        ),
    }


# ---------------------------------------------------------------------------
# BATCH 2 — CL01 Web Foundations: D-02 to D-06, D-08 to D-12, D-14, D-19
# ---------------------------------------------------------------------------

SCRIPTS.update({

    "d-02": {  # DNS lookup
        "guide": {
            "visual": [
                "Watch the first card — that browser icon is you, asking a question. "
                "The question is: what is the IP address for this domain?",
                "A DNS resolver receives the question. "
                "Think of it as a helpful librarian who checks several shelves.",
                "The authoritative server holds the official answer — the IP address. "
                "It replies with a number like 104 dot 21 dot 0 dot 1.",
                "Now the browser has the number it needs. "
                "It connects to that IP address over HTTPS. "
                "The padlock confirms the connection is encrypted.",
            ],
            "auditory": [
                "Before your browser can send the HTTP request from the last lesson, "
                "it has to solve one problem: it has a name, like codelaunch.dev, "
                "but computers talk in numbers, not names. "
                "DNS is the system that translates names into numbers. "
                "Think of it as the internet's phone book.",
                "Your browser asks a DNS resolver: what number goes with this name? "
                "The resolver is like a directory enquiries service — "
                "it does not always know the answer, so it asks other servers.",
                "Eventually, one server holds the official record — "
                "the authoritative DNS server. "
                "It answers: this domain maps to this IP address. "
                "That number is the server's location on the internet.",
                "Now the browser has the number. "
                "It connects to that IP address, negotiates HTTPS encryption, "
                "and then sends the GET request from lesson one. "
                "DNS is the step that happens before every single request.",
            ],
            "kinesthetic": [
                "Open a terminal now. "
                "Type: nslookup codelaunch.dev "
                "Press Enter. The number that appears is the IP address. "
                "That is the DNS lookup in a live terminal.",
                "The resolver in the diagram did exactly that lookup. "
                "It asked other servers, working its way up the chain.",
                "The authoritative server replied with that number. "
                "Match what you saw in the terminal to this card.",
                "Your browser used that number to connect. "
                "Every page load starts with this four-step lookup — "
                "usually cached so it takes under a millisecond.",
            ],
            "reading": [
                "DNS: Domain Name System. Translates human-readable names "
                "like codelaunch.dev to machine-readable IP addresses like 104.21.0.1. "
                "Four actors: browser, recursive resolver, root server, authoritative server.",
                "Resolver: a caching intermediary that queries other servers on your behalf. "
                "Usually provided by your ISP or a public service like 1.1.1.1.",
                "Authoritative server: holds the actual DNS records (A, AAAA, CNAME, MX). "
                "The A record maps a domain to an IPv4 address.",
                "TTL: Time To Live. How long the resolver caches the answer. "
                "Short TTL = fresh but slower. Long TTL = fast but stale. "
                "See also: dns-prefetch link tag in L020.",
            ],
        },
        "challenger": {
            "visual": [
                "Four cards, four steps. Before beat 1: "
                "which piece of information does the browser not yet have at this point? [PAUSE]",
                "The IP address. "
                "Before beat 2: what is the difference between a DNS resolver "
                "and an authoritative DNS server? [PAUSE]",
                "Resolver asks on your behalf — it may not know the answer. "
                "Authoritative server holds the official record. "
                "Before beat 3: what protocol does the browser switch to "
                "after it has the IP address? [PAUSE]",
                "HTTPS — the padlock. "
                "You just walked through the DNS lookup from memory.",
            ],
        },
        "storyteller": {
            "auditory": [
                "You want to visit a friend but you only know their name, not their address. "
                "You call directory enquiries — that is the DNS resolver. "
                "They look up the name and give you the street address.",
                "Sometimes the person at directory enquiries has to call another office "
                "to find the record. "
                "That is the recursive lookup — asking other DNS servers.",
                "One office holds the official record. "
                "They say: 104.21.0.1 — that is where your friend lives.",
                "Now you have the address. "
                "You drive there and knock on the door. "
                "That knock is the HTTPS connection. "
                "DNS was just getting the address — finding your friend before visiting.",
            ],
        },
    },

    "d-03": {  # HTML skeleton
        "guide": {
            "visual": [
                "Watch the outer box appear. "
                "Every HTML document has exactly one of these — the html element. "
                "It is the container for everything else.",
                "Inside html, the head section appears. "
                "Notice the blue tint. "
                "Head contains information about the page — the browser reads it, "
                "but users never see it.",
                "The title chip goes inside head. "
                "It sets the text in the browser tab — not on the page itself.",
                "Now the body section appears below head. "
                "Green tint. Everything users see goes here — "
                "headings, paragraphs, images, buttons.",
                "The chips inside body are your visible elements. "
                "h1 is the main heading. p is a paragraph. img is an image.",
                "Two rules to remember: head equals invisible. "
                "Body equals everything visible. "
                "Every HTML file you ever write follows this exact shape.",
            ],
            "auditory": [
                "Every HTML file — no matter how simple or complex — "
                "follows the same outer skeleton. "
                "One html element wraps everything. "
                "Inside it, exactly two sections: head and body.",
                "The head section is like the cover of a book — "
                "it has the title, the author, the copyright information. "
                "Users do not read the cover while reading the story. "
                "The browser reads the head to configure itself.",
                "Inside the head, the title tag sets the browser tab text. "
                "If you have ever noticed a website's tab says its name — "
                "that came from the title tag.",
                "The body section is the story itself — "
                "everything the user actually sees on the page. "
                "Every heading, paragraph, image, link, and button lives in the body.",
                "The chips you see are examples: "
                "h1 for the main heading, p for a paragraph, img for an image. "
                "In later lessons you will fill the body with many more elements.",
                "The golden rule: if it is about the page, it goes in head. "
                "If it is on the page, it goes in body. "
                "This skeleton never changes.",
            ],
            "kinesthetic": [
                "Open VS Code now. Create a new file. Save it as index.html. "
                "You are about to build this skeleton from scratch.",
                "Type the DOCTYPE declaration, then type html on the next line. "
                "Now type the closing html tag at the bottom. "
                "You have the outer container.",
                "Inside html, type head on its own line, "
                "then the closing head tag below it. "
                "Inside those head tags, type the title tag with your name inside.",
                "Below the closing head tag, type body. "
                "Then closing body tag below it. "
                "Inside those body tags, type h1 with any text.",
                "Open the file in your browser. "
                "Look at the tab — you should see your name. "
                "Look at the page — you should see your heading. "
                "Head versus body, proved by what you see.",
                "Now try moving the h1 into the head section. "
                "Reload. The heading disappears from the page. "
                "That is why head is invisible.",
            ],
            "reading": [
                "<!DOCTYPE html>: document type declaration. Required on line 1. "
                "Tells the browser to use standards mode. Not an HTML element.",
                "<html>: root element. Wraps every other element. "
                "One per document. Attributes: lang='en' for accessibility and SEO.",
                "<head>: metadata container. Contents not rendered in the viewport. "
                "Contains: <title>, <meta>, <link>, <script> (sometimes), <style>.",
                "<title>: sets the browser tab text and the default bookmark name. "
                "Required for accessibility and SEO. Max 60 characters recommended.",
                "<body>: rendered content container. Everything users see. "
                "Only one body element per document. "
                "Contains: headings, paragraphs, sections, images, forms, scripts.",
                "Reference: MDN — 'Document and website structure'. "
                "HTML5 outline algorithm uses semantic elements inside body.",
            ],
        },
        "challenger": {
            "visual": [
                "Outer box appears. Before beat 1: "
                "how many sections live directly inside the html element? [PAUSE]",
                "Two: head and body. "
                "Before beat 2: name three things that go inside head. [PAUSE]",
                "title, meta, link. "
                "Before beat 3: name the tag that sets the browser tab text. [PAUSE]",
                "title. "
                "Before beat 4: I remove the title tag. What changes? [PAUSE]",
                "The browser tab shows the filename instead. "
                "Before beat 5: I move h1 into the head. What happens? [PAUSE]",
                "It disappears from the page. Head is invisible.",
            ],
        },
        "storyteller": {
            "auditory": [
                "A building has a foundation plan and the visible rooms. "
                "The head is the foundation plan — "
                "it tells the engineers how the building is structured. "
                "Visitors never see the plan. They see the rooms.",
                "The title tag is the sign above the front door — "
                "you read it from the outside, in the browser tab. "
                "It is on the building, not inside a room.",
                "The body is every room visitors walk into. "
                "Every piece of furniture — headings, paragraphs, images — "
                "lives in a room inside the body.",
                "The chips you see are pieces of furniture. "
                "h1 is the main reception desk. p is a chair. img is a painting on the wall.",
                "One rule: if it is about the building, it goes in head. "
                "If it is inside the building, it goes in body. "
                "Every website you have ever visited follows this plan.",
                "Now you can read any HTML file in the world "
                "and immediately know its structure. "
                "The skeleton never changes.",
            ],
        },
    },

    "d-04": {  # Tag anatomy
        "guide": {
            "visual": [
                "Look at the first row. Three coloured zones. "
                "Opening tag in blue on the left. Content in white in the middle. "
                "Closing tag in blue on the right. "
                "Every paired HTML element follows this pattern.",
                "The labels tell you: opening tag starts the element, "
                "content is what the user reads, "
                "and the forward slash in the closing tag ends it. "
                "The slash is the signal — it means stop.",
                "Now the second row. A self-closing element — img. "
                "It has no content to wrap, so it has no closing tag. "
                "The slash at the end is optional in HTML5, but it is good practice.",
                "The attribute zones: a name, an equals sign, and a value in quotes. "
                "src tells the browser where the image file lives. "
                "alt tells screen readers what the image shows.",
                "The warning at the bottom is the most common mistake: "
                "forgetting the forward slash in a closing tag. "
                "Without it, the browser thinks the element never ends.",
            ],
            "auditory": [
                "HTML tags come in two shapes. "
                "Most elements are tag pairs: an opening tag, some content, a closing tag. "
                "Think of them like brackets in a sentence — "
                "you open the bracket, write the text, close the bracket.",
                "The opening tag is a less-than sign, the tag name, a greater-than sign. "
                "The closing tag is the same but with a forward slash before the tag name. "
                "The slash is the signal that tells the browser: this element ends here.",
                "Some elements have no content — they are self-closing. "
                "An image has no text inside it, so img does not need a closing tag. "
                "Instead, it carries its information as attributes.",
                "An attribute is a name-value pair inside the opening tag. "
                "src equals the file path in quotes. "
                "alt equals a text description in quotes. "
                "The equals sign connects the name to its value.",
                "The most common mistake for every beginner is forgetting the slash. "
                "Without a closing tag, the browser keeps applying the element's effect "
                "to everything that follows. "
                "An unclosed bold tag makes the rest of the page bold.",
            ],
            "kinesthetic": [
                "In your index.html, add a paragraph tag. "
                "Type p, then write any text, then close it with forward-slash p. "
                "Save and reload. The text appears.",
                "Now delete the closing tag. "
                "Save and reload. "
                "The text still appears — but inspect it in DevTools. "
                "The browser added a closing tag for you. "
                "That auto-correction hides the bug.",
                "Now add an img tag below the paragraph. "
                "Give it src equals your image file and alt equals a description. "
                "No closing tag needed. "
                "Save and reload.",
                "Change the alt text to something wrong. "
                "Now right-click the image in the browser and use a screen reader preview. "
                "The wrong alt text is what gets read to a blind user. "
                "Alt is not optional.",
                "One more: try writing p inside another p. "
                "Inspect the DOM. "
                "The browser untangles the nesting — invalid HTML is auto-corrected. "
                "Valid HTML does not rely on that.",
            ],
            "reading": [
                "Opening tag: <tagname>. Less-than sign + tag name + greater-than sign. "
                "Starts the element. Some tags accept attributes.",
                "Content: the text or child elements between the opening and closing tags. "
                "Can be text, other elements, or both (mixed content).",
                "Closing tag: </tagname>. Same as opening tag but with a forward slash. "
                "Required for all paired elements. "
                "Missing closing tags cause DOM parsing errors.",
                "Self-closing element: <tagname attr='val' />. "
                "Used for void elements: img, input, br, hr, meta, link. "
                "These elements cannot have child content.",
                "Attribute: name='value' inside the opening tag. "
                "Common attributes: src, href, alt, id, class, type, name. "
                "Values always in quotes. "
                "Boolean attributes (e.g. disabled) need no value.",
                "Warning: browsers auto-correct invalid HTML. "
                "DevTools shows the corrected DOM, not your source. "
                "Always validate at validator.w3.org.",
            ],
        },
        "challenger": {
            "visual": [
                "Three zones in row 1. Before beat 1: "
                "which character distinguishes a closing tag from an opening tag? [PAUSE]",
                "The forward slash. "
                "Before beat 2: an img element has no closing tag. "
                "What type of element is it called? [PAUSE]",
                "A void element or self-closing element. "
                "Before beat 3: name the two attributes shown on the img. "
                "What does each one do? [PAUSE]",
                "src: the file path. alt: the text description for screen readers. "
                "Before beat 4: I forget the closing tag on a p element. "
                "What does the browser do? [PAUSE]",
                "It auto-corrects — but the DOM may not match your intent. "
                "Always close your tags deliberately.",
            ],
        },
        "storyteller": {
            "auditory": [
                "HTML tags are like parentheses in a sentence. "
                "You open one — left bracket — write your words, then close it — right bracket. "
                "The opening tag is the left bracket. The closing tag is the right bracket. "
                "The forward slash is the signal that this bracket closes, not opens.",
                "Self-closing elements are like a full stop — "
                "they stand alone and need no matching symbol. "
                "An image is a full stop: it appears, it delivers its content, it ends.",
                "Attributes are the adjectives. "
                "An image with src tells the browser its location. "
                "An image with alt tells screen readers its meaning. "
                "Every attribute is an extra piece of information attached to the opening bracket.",
                "The warning is real: a missing right bracket breaks the sentence. "
                "Without a closing tag, the browser applies the element's style "
                "to everything until the page ends — or until it guesses where to stop.",
                "One habit: every time you type an opening tag, "
                "immediately type the closing tag. "
                "Then go back and fill in the content. "
                "You will never forget a closing tag again.",
            ],
        },
    },

    "d-05": {  # Folder tree and terminal
        "guide": {
            "kinesthetic": [
                "Open your terminal now. "
                "It is probably at the bottom of VS Code. "
                "If you do not see it, press Control-backtick to open it.",
                "Type pwd and press Enter. "
                "The path that appears is where the terminal is currently sitting. "
                "Match that to the tree on the left — find the same folder.",
                "Type ls and press Enter. "
                "The file names that appear should match the files in the tree. "
                "If your project folder is empty, the list will be empty.",
                "Notice the link lines connecting each ls output to its tree file. "
                "Same files, different view. "
                "The terminal and the file explorer show the same information.",
            ],
            "auditory": [
                "A project folder is a container on your computer. "
                "It holds your HTML, CSS, and JavaScript files. "
                "The file explorer in VS Code shows you that container visually. "
                "The terminal shows you the same container as text.",
                "pwd stands for print working directory. "
                "Working directory means: the folder the terminal is currently inside. "
                "It prints the full path from the root of your computer to that folder.",
                "ls stands for list. "
                "It prints every file and subfolder in the current directory. "
                "The same files you see in the VS Code sidebar appear as text in the terminal.",
                "These two tools — the sidebar and the terminal — "
                "show identical information in different forms. "
                "The terminal is more powerful for some tasks. "
                "The sidebar is easier to navigate visually. "
                "You will use both throughout the course.",
            ],
        },
        "challenger": {
            "kinesthetic": [
                "Terminal is open. Before beat 1: "
                "type a command that shows where the terminal currently is. "
                "Do not look at the diagram. [PAUSE]",
                "pwd. The path appeared. "
                "Before beat 2: type a command that shows all files in this folder. [PAUSE]",
                "ls. "
                "Before beat 3: how would you navigate one level up in the folder tree "
                "using the terminal? [PAUSE]",
                "cd .. — two dots means parent folder. "
                "Now navigate back into your project: cd codelaunch-site.",
            ],
        },
    },

    "d-06": {  # Relative file path
        "guide": {
            "visual": [
                "Look at the folder tree. The amber pill marks where you are — "
                "about.html inside the pages folder. "
                "The green pill marks where you need to get to — "
                "photo.jpg inside the images folder.",
                "The animated arrow goes UP first. "
                "Two dots slash means: go up one level to the parent folder. "
                "You have left the pages folder and are now at the site root.",
                "Now the arrow goes DOWN into the images folder. "
                "You name the folder you are entering.",
                "And you land on the target file. "
                "Name the file. The path is complete.",
                "Watch the path assemble below: "
                "two-dots-slash, images-slash, photo.jpg. "
                "Each segment is one movement in the directory tree.",
                "The final src attribute uses that exact path. "
                "Change your location in the tree and the path changes. "
                "Relative means: relative to where you currently are.",
            ],
            "auditory": [
                "A relative path is a set of walking directions from one file to another. "
                "It describes the route — not an absolute address. "
                "If you move a file, the relative path from it changes. "
                "If you move an absolute path is unaffected.",
                "Two dots slash means: go up one folder level. "
                "It is the signal for the parent. "
                "Three dots does not exist. "
                "To go up two levels, you write two-dots-slash twice.",
                "After the two dots slash, you name each folder you enter. "
                "Slash separates folder names. "
                "The last segment is the file name with its extension.",
                "Here, from pages-slash-about.html to images-slash-photo.jpg, "
                "the path is: two-dots-slash, images-slash, photo.jpg. "
                "Up one level, then down into images, then the file.",
                "If you get the path wrong, the browser cannot find the file. "
                "In DevTools Network tab, you will see a 404 on that resource. "
                "That is your diagnostic — wrong path, not wrong syntax.",
                "One habit: always check the Network tab after adding a new src or href. "
                "A green 200 means the path was correct. "
                "A red 404 means retrace your steps.",
            ],
        },
        "challenger": {
            "visual": [
                "Tree is visible. You are at pages/about.html. "
                "Target is images/photo.jpg. "
                "Before beat 1: write the complete relative path. "
                "No hints. [PAUSE]",
                "../images/photo.jpg. "
                "Now: if the target were images/icons/logo.svg instead, "
                "what would the path be? [PAUSE]",
                "../images/icons/logo.svg. "
                "Now: if you were writing the path from index.html at the root, "
                "not from pages/about.html, what would it be? [PAUSE]",
                "images/photo.jpg — no ../ needed because index.html is already at the root.",
                "Before beat 5: a 404 appears in DevTools for photo.jpg. "
                "Name the first two things you would check. [PAUSE]",
                "One: does the file exist at that path. "
                "Two: does the path in the src attribute match the actual file location.",
            ],
        },
        "storyteller": {
            "auditory": [
                "You are standing in a building, in room 101 — that is about.html. "
                "You need to find a painting that is stored in the gallery on the ground floor. "
                "A relative path is the directions you give someone from your room.",
                "First instruction: leave this floor — go up the stairs to the main level. "
                "That is two dots slash. Leave the pages floor, arrive at the site root.",
                "Second instruction: enter the gallery. "
                "That is images-slash. You are now in the images folder.",
                "Third instruction: the painting is photo.jpg. "
                "You have arrived.",
                "The complete directions: up the stairs, into the gallery, photo.jpg. "
                "Written as a path: two-dots-slash-images-slash-photo.jpg.",
                "If you move your room to the ground floor — "
                "say you move about.html to the root — "
                "the directions change: now you just say images-slash-photo.jpg. "
                "No stairs needed. That is what relative means.",
            ],
        },
    },

    "d-08": {  # Flexbox axes
        "guide": {
            "visual": [
                "Look at the container with three boxes. "
                "The long amber arrow runs left to right — that is the main axis. "
                "Items stack along this direction by default.",
                "The shorter blue arrow runs top to bottom — that is the cross axis. "
                "It is always perpendicular to the main axis.",
                "justify-content controls spacing along the main axis — the amber arrow. "
                "align-items controls positioning on the cross axis — the blue arrow.",
                "Now the five justify-content states appear. "
                "flex-start packs items to the start. "
                "center centres them. space-between spreads them to the edges.",
                "Every flexbox problem starts with one question: "
                "which axis am I working on right now? "
                "Main axis for justify. Cross axis for align.",
            ],
            "auditory": [
                "Flexbox has two axes. "
                "The main axis is the direction items flow. "
                "By default it is horizontal — left to right. "
                "If you change flex-direction to column, it becomes vertical — top to bottom.",
                "The cross axis is perpendicular. "
                "If main is horizontal, cross is vertical. "
                "If main is vertical, cross is horizontal. "
                "They always point in different directions.",
                "justify-content spaces items along the main axis. "
                "align-items positions items on the cross axis. "
                "These two properties control everything about where items sit.",
                "Here are the five most used justify-content values: "
                "flex-start, flex-end, center, space-between, and space-around. "
                "Each one changes where the items land along the main axis.",
                "The question you ask before every flexbox declaration: "
                "am I spacing along the main axis — use justify — "
                "or positioning on the cross axis — use align. "
                "Get the axis right and flexbox becomes predictable.",
            ],
        },
        "challenger": {
            "visual": [
                "Container and boxes. No labels. "
                "Before beat 1: which direction does the main axis run "
                "with flex-direction: row? [PAUSE]",
                "Left to right. "
                "Before beat 2: which property controls spacing along the main axis? [PAUSE]",
                "justify-content. "
                "Before beat 3: I want to centre items vertically in a row container. "
                "Which property and which axis? [PAUSE]",
                "align-items controls the cross axis — which is vertical for a row. "
                "Before beat 4: flex-direction: column is set. "
                "Now justify-content controls which direction? [PAUSE]",
                "Vertical — the main axis is now vertical.",
            ],
        },
        "storyteller": {
            "auditory": [
                "A conveyor belt in a factory. "
                "Items travel along the belt from left to right. "
                "That belt is the main axis.",
                "Workers stand beside the belt, perpendicular to it. "
                "That perpendicular direction is the cross axis.",
                "justify-content is the factory manager deciding "
                "how far apart items are spaced along the belt. "
                "Space-between pushes them to both ends. "
                "Centre groups them in the middle.",
                "align-items is the manager deciding "
                "whether items sit at the top of the belt, the bottom, or centred. "
                "That is the cross axis — perpendicular to the direction of travel.",
                "One question before every flex declaration: "
                "am I adjusting the belt — main axis — or the workers' side — cross axis? "
                "Belt is justify. Side is align.",
            ],
        },
    },

    "d-09": {  # Grid lines and spans
        "guide": {
            "visual": [
                "Look at the dashed lines. "
                "The numbers above the columns — 1, 2, 3, 4 — are the column line numbers. "
                "They count the edges between columns, not the columns themselves.",
                "The numbers on the left — 1, 2, 3 — are the row line numbers. "
                "Same idea: they count the edges between rows.",
                "Item A starts at column line 1 and ends at column line 3. "
                "That is two columns — grid-column 1 slash span 2.",
                "Item B starts at row line 1 and ends at row line 3. "
                "That is two rows — grid-row 1 slash 3.",
                "The track sizes below show 1fr, 2fr, 1fr — "
                "the middle column is twice as wide as the outer ones.",
                "The coordinates system means you can place any item anywhere "
                "precisely, without floats or positioning. "
                "Line numbers are the address. Span is the size.",
            ],
            "auditory": [
                "CSS Grid uses a coordinate system. "
                "The coordinates are line numbers — not column numbers, line numbers. "
                "Think of the lines as the edges of each track, not the tracks themselves. "
                "A three-column grid has four column lines: 1, 2, 3, 4.",
                "To place an item, you give it a start line and an end line. "
                "grid-column: 1 / 3 starts at line 1 and ends at line 3 — "
                "that spans two columns. "
                "Or you can write it as 1 / span 2 — same result.",
                "Row lines work the same way. "
                "grid-row: 1 / 3 starts at row line 1 and ends at row line 3 — "
                "that spans two rows.",
                "Track sizes use the fr unit — fraction of available space. "
                "1fr 2fr 1fr means the middle column gets twice as much space "
                "as the outer columns.",
                "The power of grid is explicit placement. "
                "You say exactly where every item starts and ends. "
                "Nothing shifts when you add or remove items. "
                "That is what makes it ideal for page layouts.",
            ],
        },
        "challenger": {
            "visual": [
                "Grid with line numbers. "
                "Before beat 1: how many column lines does a three-column grid have? [PAUSE]",
                "Four — lines 1, 2, 3, 4. "
                "Before beat 2: item A spans two columns starting at line 1. "
                "Write the grid-column declaration. [PAUSE]",
                "grid-column: 1 / span 2 — or grid-column: 1 / 3. "
                "Before beat 3: item B spans two rows. Write grid-row. [PAUSE]",
                "grid-row: 1 / 3. "
                "Before beat 4: what does 1fr mean? [PAUSE]",
                "One fraction of the remaining available space. "
                "If the container is 600px and you have three 1fr columns, "
                "each column is 200px.",
            ],
        },
    },

    "d-10": {  # DOM tree and HTML source
        "guide": {
            "visual": [
                "Left side: HTML source code — the file you wrote. "
                "Right side: the DOM tree — what the browser built from it. "
                "Watch the sync lines connect each source tag to its tree node.",
                "The document node is the root. "
                "It is the entry point for every JavaScript operation.",
                "Every HTML element becomes one node. "
                "The tree reflects the nesting of your source — "
                "body contains h1, p, and button.",
                "The amber node is the paragraph with id status. "
                "That id is how JavaScript will find it in the next lesson.",
                "Watch the mutation badge appear. "
                "JavaScript changed textContent on that node. "
                "The page updated — without reloading.",
            ],
            "auditory": [
                "When a browser receives HTML, it does not display it raw. "
                "It parses the text and builds a tree in memory. "
                "That tree is the Document Object Model — the DOM. "
                "JavaScript reads and changes the DOM, not the original file.",
                "The tree reflects the nesting in your HTML. "
                "Elements inside other elements become child nodes. "
                "The browser keeps track of every parent-child relationship.",
                "Every element in your HTML becomes one node in the tree. "
                "Text content is a text node — a child of its element. "
                "Attributes live on the element node.",
                "The paragraph with id status has that id as an attribute. "
                "JavaScript can call document.querySelector and pass the id "
                "to get a reference to that specific node.",
                "When JavaScript changes textContent on a node, "
                "the browser immediately updates what is painted on screen. "
                "No reload. No new request. The DOM changed — the page reflects it.",
            ],
            "kinesthetic": [
                "Open DevTools in your browser. "
                "Click the Elements tab. "
                "You are looking at the DOM tree — the same tree on the right side of the diagram.",
                "Click any element in the Elements panel. "
                "The corresponding region on the page gets a blue overlay. "
                "That is the DOM node linking to its visual region.",
                "In the Console tab, type: "
                "document.querySelector('#status').textContent = 'Changed!' "
                "Press Enter. The page text changes without reloading.",
                "Now click the Elements tab again. "
                "Find the p#status node. "
                "Its text content now shows Changed. "
                "You just made a DOM mutation in a live browser.",
                "Reload the page. The change disappears — "
                "you modified the DOM, not the HTML file. "
                "The DOM is the runtime version. The file is the source.",
            ],
            "reading": [
                "DOM: Document Object Model. "
                "An in-memory tree representation built by the browser when it parses HTML. "
                "JavaScript interacts with the DOM, not the HTML source file.",
                "Node types: Element (most tags), Text (content between tags), "
                "Attribute (properties on elements), Comment, Document (root).",
                "Tree structure: parent nodes contain child nodes. "
                "Siblings share the same parent. "
                "document is the root — parent of html, which is parent of head and body.",
                "textContent: reads or sets the plain text inside a node. "
                "Replaces all child text nodes. Safer than innerHTML (no HTML injection risk).",
                "Mutation: a change to the DOM. "
                "The browser repaints only what changed — selective update, not full reload. "
                "Reference: MDN — 'Introduction to the DOM'.",
            ],
        },
        "storyteller": {
            "auditory": [
                "HTML is a recipe. The DOM is the meal the browser cooked from it. "
                "The recipe never changes — it is the file on disk. "
                "The meal is what exists at runtime — it can be modified while you eat.",
                "Imagine a family tree. The document is the ancestor at the top. "
                "Html is a child of document. Body is a child of html. "
                "Every element is a family member with known parents and children.",
                "The id attribute is like a name badge. "
                "document.querySelector uses the name badge to find the right person. "
                "In a room of hundreds of elements, the id finds the exact one.",
                "Changing textContent is like handing that person a new name badge. "
                "The room — the page — sees the new name immediately. "
                "No one leaves and comes back in.",
                "Reload is starting over — everyone comes back with their original name. "
                "The DOM change was temporary. "
                "To make it permanent, you change the HTML file.",
            ],
        },
    },

    "d-11": {  # querySelector
        "guide": {
            "visual": [
                "The DOM tree is visible. A selector string appears: hash status. "
                "The amber beam is about to scan.",
                "Watch the beam sweep through the nodes. "
                "It checks h1 — no match. "
                "It checks the text node — no match. "
                "It checks p#status — match. The node lights up.",
                "The beam locks on p#status. "
                "The not-visited nodes dim. "
                "One node is highlighted in amber.",
                "The capture chip appears below: "
                "const el equals document.querySelector hash status. "
                "el now holds a reference to that exact node.",
            ],
            "auditory": [
                "document.querySelector is a search function. "
                "You give it a CSS selector — the same syntax you use in stylesheets — "
                "and it finds the first element that matches.",
                "Hash status means: find the element with id equals status. "
                "The browser searches the DOM tree from top to bottom "
                "and returns the first match.",
                "If no element matches, querySelector returns null. "
                "That is the most common cause of cannot read properties of null — "
                "you gave it a selector that matched nothing.",
                "The return value is a live reference to the DOM node. "
                "Store it in a variable and you can read or change it at any time. "
                "el.textContent gives you the current text. "
                "el.textContent equals something sets new text.",
            ],
            "kinesthetic": [
                "Open the Console in DevTools. "
                "Type: document.querySelector('p') "
                "Press Enter. The first paragraph element is returned.",
                "Now try: document.querySelector('#status') "
                "It should return the paragraph with that id.",
                "Now try: document.querySelector('.nonexistent') "
                "It returns null — no element has that class. "
                "That null is what causes the TypeError in real code.",
                "Store the result: const el = document.querySelector('#status') "
                "Then: el.textContent = 'Found it!' "
                "The page text changes.",
            ],
        },
        "challenger": {
            "visual": [
                "DOM tree visible. Selector: #status. "
                "Before beat 1: how many elements will querySelector return? [PAUSE]",
                "One — it always returns the first match, never a list. "
                "Before beat 2: the beam checks h1 first. Why not stop there? [PAUSE]",
                "h1 does not have id=status. The selector does not match. "
                "Before beat 3: what does querySelector return if no element matches? [PAUSE]",
                "null. Reading a property on null throws TypeError. "
                "Always check the return value before using it.",
            ],
        },
    },

    "d-12": {  # Events and listeners
        "guide": {
            "visual": [
                "Four actors, four steps. "
                "The user is on the left. The page update is on the right. "
                "Watch the numbered badges reveal the sequence.",
                "Step 1: the user clicks. "
                "Step 2: the browser creates a click event object "
                "and dispatches it on the button.",
                "Step 3: the addEventListener listener runs. "
                "It calls your handler function with the event object.",
                "Step 4: your handler updates the DOM. "
                "The page reflects the change immediately.",
            ],
            "auditory": [
                "Browsers are event-driven. "
                "Nothing happens until the user does something. "
                "addEventListener is how you tell the browser: "
                "when this thing happens, run this function.",
                "The event object is created by the browser. "
                "It carries information about what happened — "
                "which key was pressed, which element was clicked, "
                "where the mouse was.",
                "The handler function is your code. "
                "It receives the event object as its first argument. "
                "You call event.preventDefault() to stop the default action. "
                "You call event.stopPropagation() to stop it bubbling up.",
                "The sequence is always: user acts, event fires, listener runs, page updates. "
                "Understanding this sequence helps you debug event-related bugs — "
                "if the page does not update, ask which of the four steps failed.",
            ],
            "kinesthetic": [
                "In your JavaScript file, add: "
                "const btn = document.querySelector('button') "
                "Then: btn.addEventListener('click', () => console.log('clicked!'))",
                "Open the Console. Click the button. "
                "The message appears. That is step 3 — your handler ran.",
                "Now change the handler to: "
                "btn.addEventListener('click', e => { e.preventDefault(); console.log(e.type) }) "
                "Click again. The event type — click — is printed.",
                "Add a second listener to the same button. "
                "Both listeners fire when clicked. "
                "Event listeners stack — they do not replace each other.",
            ],
        },
        "challenger": {
            "visual": [
                "Four steps, badges hidden. "
                "Before beat 1: describe step 1 in one sentence. [PAUSE]",
                "User performs an action — a click, keypress, or submit. "
                "Before beat 2: what does the browser create in step 2? [PAUSE]",
                "An event object containing information about the action. "
                "Before beat 3: what is the name of the method used to register a listener? [PAUSE]",
                "addEventListener. "
                "Before beat 4: if the handler never runs, which step failed? [PAUSE]",
                "Either the listener was never attached — step 3 never connected — "
                "or the event was never fired — step 2 never happened.",
            ],
        },
        "storyteller": {
            "auditory": [
                "A doorbell system. The user is the visitor — step 1, they press the button. "
                "The electrical signal is the event — step 2, it travels to the control box. "
                "The chime is the listener — step 3, it was registered to respond to this signal. "
                "The homeowner answers the door — step 4, the DOM updates.",
                "addEventListener is the moment you wire up the chime. "
                "Without it, the visitor presses the button and nothing happens — "
                "the signal fires but no one is listening.",
                "The event object is the postmark on the signal — "
                "it records who pressed, when, and from where.",
                "event.preventDefault is telling the door not to open automatically. "
                "You handle the visit yourself.",
                "Every interaction on every website goes through these four steps. "
                "Every form submit, every key press, every mouse move. "
                "Same doorbell, different visitor.",
            ],
        },
    },

    "d-14": {  # Git commit chain and push
        "guide": {
            "visual": [
                "Three green circles in a line — that is your commit history. "
                "Each circle is one snapshot of your project at a moment in time.",
                "HEAD is the amber arrow pointing to where you are right now. "
                "It follows the tip of the branch as you make new commits.",
                "The branch label — main — sits above the last commit. "
                "It is a pointer, just like HEAD. "
                "Usually HEAD and main point to the same commit.",
                "git push sends your local commits to the remote repository. "
                "The remote gets a copy of main — including every commit you made.",
            ],
            "auditory": [
                "Every git commit is a snapshot. "
                "Think of it as a photograph of your project at a moment in time. "
                "Each snapshot has a unique identifier — a short hash — "
                "and a message describing what changed.",
                "Commits form a chain. Each one knows its parent. "
                "Following the chain backward gives you the full history of your project. "
                "You can see every change ever made, by whom, and when.",
                "HEAD is Git's bookmark. "
                "It points to the commit you are currently working from. "
                "Usually it points to the tip of the branch — the most recent commit.",
                "git push uploads your local chain to GitHub. "
                "The remote repository becomes a copy of your local one. "
                "Now your work is backed up and your team can see it.",
            ],
            "kinesthetic": [
                "In your terminal: git log --oneline "
                "You should see a list of commits — each with a hash and a message. "
                "That is your commit chain in text form.",
                "Notice the word HEAD at the top of the log. "
                "It points to your most recent commit.",
                "Now make a small change to index.html. "
                "git add index.html "
                "git commit -m 'Update heading text' "
                "Run git log --oneline again. A new commit appears at the top. "
                "HEAD moved forward.",
                "git push origin main uploads everything to GitHub. "
                "Open GitHub in your browser — your commits are there.",
            ],
        },
        "challenger": {
            "visual": [
                "Three commits. HEAD visible. "
                "Before beat 1: what is the difference between a commit hash and a commit message? [PAUSE]",
                "Hash: auto-generated unique identifier. "
                "Message: human-written description of the change. "
                "Before beat 2: HEAD points to the last commit. "
                "What happens to HEAD when you make a new commit? [PAUSE]",
                "HEAD moves forward to the new commit. "
                "Before beat 3: origin/main appears on the remote. "
                "What is the command that sent commits to the remote? [PAUSE]",
                "git push origin main.",
            ],
        },
    },

    "d-19": {  # Live code to live render
        "guide": {
            "visual": [
                "Left side: VS Code editor — blank for now. "
                "Right side: browser — blank for now. "
                "Watch both sides as we type each line.",
                "DOCTYPE declaration types on line 1. "
                "The browser does not change yet — it needs the full structure.",
                "html tags appear. Still no visible change. "
                "These are the container — nothing is in the body yet.",
                "Head and title type. "
                "Watch the browser tab on the right — the title text appears there. "
                "The title is in the head, not the body — it shows in the tab, not the page.",
                "Body and h1 type. "
                "Watch the right side — the heading appears on the page. "
                "That is the body rendering.",
                "Save — the dirty dot clears. "
                "The browser flashes and refreshes with the saved version.",
                "Every line of code you write has an immediate visible consequence. "
                "This is the edit-save-test loop you will use for every lesson.",
                "Open VS Code now and build this skeleton from scratch. "
                "Match the right panel before moving on.",
            ],
            "kinesthetic": [
                "This lesson is a build-along. "
                "Open VS Code. Create index.html. "
                "Every step you are about to see: type it yourself.",
                "Type DOCTYPE html and Enter. Nothing visible yet — that is correct.",
                "Type html tags — opening and closing. Enter.",
                "Type head section with title inside. "
                "Save with Control-S. Open in browser. "
                "Check the tab text — your title should be there.",
                "Type body section with h1 inside. "
                "Save again. Reload the browser. "
                "The heading appears on the page.",
                "If the tab shows the filename instead of your title — "
                "the title tag is in the wrong place. Check it is inside head.",
                "Now close all tags and verify every line matches the left panel. "
                "You built your first valid HTML document.",
                "Screenshot this. "
                "Every website you ever build starts with these exact lines.",
            ],
        },
        "challenger": {
            "visual": [
                "Empty editor and browser. "
                "Before beat 1: what is on line 1 of every HTML file? [PAUSE]",
                "DOCTYPE declaration. "
                "Before beat 3: the head section just typed. "
                "What appears on the right side? [PAUSE]",
                "Nothing visible yet — head is invisible. "
                "Before beat 4: the title tag types. "
                "Where does the title text appear? [PAUSE]",
                "In the browser tab — not on the page. "
                "Before beat 5: the body types. "
                "What can now appear on the page? [PAUSE]",
                "Visible content — headings, paragraphs, images. "
                "Before beat 7: you save the file. What does the browser do? [PAUSE]",
                "It refreshes — displays the saved version.",
            ],
        },
    },

})

# ---------------------------------------------------------------------------
# BATCH 3 — CL02 JavaScript: D-15, D-17, D-18, D-21, D-22, D-26, D-53, D-57, D-58
# ---------------------------------------------------------------------------

SCRIPTS.update({

    "d-15": {  # Variable box farm
        "guide": {
            "auditory": [
                "A variable is a named container for a value. "
                "Think of a labelled jar on a shelf. "
                "The label is the variable name. "
                "What is inside the jar is the value.",
                "The first jar holds a number — 25. "
                "The second holds a string — text in quotes. "
                "The third holds a boolean — either true or false, nothing else.",
                "const means the jar is sealed — you cannot put a different value in. "
                "Use const by default. "
                "It tells the next developer: this value will not change.",
                "let means the jar can be refilled. "
                "Use let when the value needs to change — counters, state, accumulators.",
                "Watch the let variable flip from 25 to 26. "
                "The label stayed the same. "
                "Only the contents changed. "
                "That is what assignment means: change the value, keep the name.",
                "The rule: always try const first. "
                "If the program needs to reassign, change it to let. "
                "Never use var — it has unpredictable scoping.",
            ],
        },
        "challenger": {
            "visual": [
                "Three boxes. No type chips visible. "
                "Before beat 1: what type holds a whole number like 25? [PAUSE]",
                "number. "
                "Before beat 2: what type holds text like 'Alex'? [PAUSE]",
                "string. "
                "Before beat 3: name the two possible values a boolean can hold. [PAUSE]",
                "true and false — nothing else. "
                "Before beat 4: I want to store a user's score that changes. const or let? [PAUSE]",
                "let — it needs to be reassigned. "
                "Before beat 5: I try to reassign a const variable. What happens? [PAUSE]",
                "TypeError: assignment to constant variable.",
            ],
        },
        "storyteller": {
            "auditory": [
                "A school register. Each student has a row — a name and their current score. "
                "The name column is the variable name — it identifies the row. "
                "The score column is the value — it holds the current data.",
                "const means the name is engraved on the register — permanent. "
                "The score might change, but you will always find it under the same name. "
                "The name never changes.",
                "let means the score can be updated. "
                "The register still has the same row. "
                "The score in that row changes.",
                "A boolean is a register column with only two states: "
                "present or absent, yes or no, true or false. "
                "No other values are allowed.",
                "Every program is a collection of labelled jars. "
                "Understanding variables is understanding how programs store information. "
                "Everything else builds on this.",
                "One rule going forward: "
                "const until you need to change it, then let. "
                "Never var.",
            ],
        },
    },

    "d-17": {  # Loop cycle
        "guide": {
            "auditory": [
                "A loop repeats a block of code. "
                "The for loop has four parts that always appear in this order: "
                "initialise, test, body, update. "
                "They form a cycle — a circular process with an exit.",
                "Initialise runs once before the cycle begins. "
                "It creates the counter variable and sets its starting value. "
                "It never runs again.",
                "Test runs before every pass through the body. "
                "If the test is true, the body runs. "
                "If the test is false, the loop exits immediately — "
                "even if the body has never run.",
                "The body is the work you want repeated. "
                "Every line inside the curly braces runs once per pass.",
                "Update runs after the body, before the next test. "
                "It advances the counter. "
                "Without the update, the counter never changes, "
                "the test stays true, and the loop runs forever.",
                "Watch the counter badge: 0 runs, 1 runs, 2 runs, 3 — the test fails, loop exits. "
                "Three passes, three executions. "
                "The exit condition is what makes a loop finite.",
            ],
        },
        "challenger": {
            "visual": [
                "Circular diagram. Before beat 1: "
                "which part runs only once — before the loop starts? [PAUSE]",
                "Initialise. "
                "Before beat 2: the test returns false on the first check. "
                "How many times does the body run? [PAUSE]",
                "Zero — the loop exits before the body ever runs. "
                "Before beat 3: the update is missing. What happens? [PAUSE]",
                "Infinite loop — the test never becomes false. "
                "Before beat 4: i starts at 0, condition is i < 5, update is i plus plus. "
                "How many times does the body run? [PAUSE]",
                "Five times — when i equals 5, the test fails. "
                "Before beat 5: for-of loop. When would you use it instead of for? [PAUSE]",
                "When you need each value but not the index. for-of is simpler.",
            ],
        },
        "storyteller": {
            "auditory": [
                "A roundabout in a city. Cars enter at the on-ramp — that is initialise. "
                "They check the exit sign as they circle — that is the test. "
                "They drive around the circle — that is the body. "
                "The sign post advances as they circle — that is the update.",
                "Without the exit sign, the cars circle forever — an infinite roundabout. "
                "Every real roundabout has an exit. Every real loop has an exit condition.",
                "When the sign says i equals 3 — your exit — the car leaves. "
                "The body ran three times before the exit appeared.",
                "The for-of loop is a roundabout where the exit appears automatically — "
                "once per item in the collection. "
                "You do not need to manage the sign yourself.",
                "One rule: always check that the update will eventually make the test fail. "
                "If not, your program locks up — the browser tab freezes. "
                "That is an infinite roundabout with no exit.",
            ],
        },
    },

    "d-18": {  # Function machine
        "guide": {
            "auditory": [
                "A function is a reusable machine. "
                "You describe the process once — "
                "and then you run that process as many times as you want "
                "with different inputs.",
                "The inputs are called parameters. "
                "Here, a and b are the parameters. "
                "They are placeholders — they get real values when the function is called.",
                "The function body is the process. "
                "It runs with the given inputs and produces a result. "
                "return sends that result back to the caller.",
                "Every call to the function is a new run through the machine. "
                "add(3, 4) gives 7. add(10, 5) gives 15. "
                "Same machine, different inputs, different outputs.",
                "Without a return statement, the function produces undefined. "
                "That is not an error — it is the default return value. "
                "But if you expected a result, undefined will cause bugs downstream. "
                "Always return explicitly.",
            ],
        },
        "challenger": {
            "visual": [
                "Machine visible. Before beat 1: "
                "what is the difference between a parameter and an argument? [PAUSE]",
                "Parameter: the placeholder name in the definition (a, b). "
                "Argument: the actual value passed at the call site (3, 4). "
                "Before beat 2: what does the return keyword do? [PAUSE]",
                "Sends a value back to the caller and exits the function. "
                "Before beat 3: add(3, 4) returns 7. "
                "What does add(3, 4) return if the return statement is removed? [PAUSE]",
                "undefined. "
                "Before beat 4: I call add('3', 4). What is the result? [PAUSE]",
                "'34' — JavaScript concatenates the string with the number. "
                "Type coercion. This is a common bug.",
            ],
        },
        "storyteller": {
            "auditory": [
                "A vending machine. You put in coins — those are the arguments. "
                "The machine processes your selection — that is the function body. "
                "A snack comes out — that is the return value.",
                "The vending machine is designed once. "
                "It works the same way for every customer. "
                "Same machine, different coins, different snacks.",
                "Without a return, the machine takes your coins and gives you nothing. "
                "No error — just silence. That is undefined.",
                "The machine does not know what it did last time. "
                "Every call is fresh. "
                "No memory between calls unless you use a variable outside the function.",
                "Every useful program is a collection of vending machines — "
                "each one doing one job, returning one result. "
                "Functions are how you organise that collection.",
            ],
        },
    },

    "d-21": {  # Browser console
        "guide": {
            "kinesthetic": [
                "Open DevTools. Click the Console tab. "
                "You are now looking at a live JavaScript environment.",
                "Type: 2 + 3 and press Enter. "
                "The result — 5 — appears immediately. "
                "The console evaluates any JavaScript expression.",
                "Type: const user = 'Alex' and press Enter. "
                "It returns undefined — a declaration has no value to display. "
                "Now type: user and press Enter. "
                "The value Alex appears.",
                "Type: usr — misspelled. Press Enter. "
                "ReferenceError: usr is not defined. "
                "The error tells you exactly what went wrong and where.",
            ],
        },
        "challenger": {
            "kinesthetic": [
                "Console open. Before beat 1: "
                "type 1 + '2' and predict the output before pressing Enter. [PAUSE]",
                "12 — the string. Type coercion. "
                "Now predict: typeof 42. [PAUSE]",
                "'number'. "
                "Now predict: null == undefined. [PAUSE]",
                "true — loose equality. "
                "Now predict: null === undefined. [PAUSE]",
                "false — strict equality. "
                "Four console experiments, four JavaScript surprises.",
            ],
        },
    },

    "d-22": {  # Network tab
        "guide": {
            "kinesthetic": [
                "Open DevTools. Click the Network tab. "
                "If it is empty, reload the page. "
                "Every row is one HTTP request.",
                "Look at the first row — that is the HTML document. "
                "Status 200 means it arrived successfully.",
                "Look for any red rows. Those are failures — 404 or 500 status codes. "
                "Click a red row to see the full request details.",
                "The waterfall bars show timing. "
                "A long grey segment means the server took time to respond. "
                "A long amber segment means the file was large.",
            ],
        },
        "challenger": {
            "visual": [
                "Three rows. Before beat 1: "
                "index.html has status 200. What does 200 mean? [PAUSE]",
                "Success — the resource was found and returned. "
                "Before beat 2: photo.jpg has status 404. What does that mean? [PAUSE]",
                "Not found — the server could not find the file at that path. "
                "Before beat 3: the grey bar on index.html is longer than on style.css. "
                "What does that mean? [PAUSE]",
                "index.html had a longer wait for the server's first byte — slower TTFB.",
            ],
        },
    },

    "d-26": {  # Variable scope
        "guide": {
            "auditory": [
                "Scope is the area of a program where a variable is visible. "
                "A variable declared at the top level — outside every function — "
                "is visible everywhere in that file. "
                "We call that the global scope.",
                "A variable declared inside a function "
                "is visible only inside that function. "
                "It does not exist outside. "
                "We call that local scope.",
                "Inner functions can see variables from their outer scope. "
                "An inner function reading a variable from outside it — "
                "that is called a closure.",
                "The reverse is not true: "
                "outer code cannot read variables from inner scopes. "
                "The inner variable is hidden.",
            ],
        },
        "challenger": {
            "visual": [
                "Four panels. Before beat 1: "
                "a variable is declared with const outside every function. "
                "In which panel is it visible? [PAUSE]",
                "All of them — global scope. "
                "Before beat 2: a variable is declared inside a function. "
                "Can code outside the function read it? [PAUSE]",
                "No — it throws ReferenceError. "
                "Before beat 3: an inner function reads a variable from its outer function. "
                "What is this called? [PAUSE]",
                "A closure.",
            ],
        },
    },

    "d-53": {  # Arrays
        "guide": {
            "auditory": [
                "An array is an ordered list. "
                "Values are stored in sequence and each one has an index — "
                "a position number. "
                "Counting starts at zero.",
                "To read a value, use the array name followed by the index in square brackets. "
                "arr[0] is the first item. arr[2] is the third.",
                "push adds an item to the end. "
                "pop removes the last item. "
                "unshift adds to the start. "
                "shift removes from the start.",
                "map creates a new array by applying a function to every item. "
                "It does not modify the original. "
                "It returns a new array the same length.",
            ],
        },
        "challenger": {
            "visual": [
                "Four panels. Before beat 1: "
                "arr = ['a','b','c']. What is arr[1]? [PAUSE]",
                "'b' — index 1, counting from zero. "
                "Before beat 2: arr.push('d'). What is arr.length now? [PAUSE]",
                "4. "
                "Before beat 3: arr.map(x => x.toUpperCase()). "
                "Does this modify arr? [PAUSE]",
                "No — map returns a new array. The original is unchanged.",
            ],
        },
    },

    "d-57": {  # Objects
        "guide": {
            "auditory": [
                "An object groups related values under named keys. "
                "Instead of three separate variables — name, age, city — "
                "you have one object with three properties.",
                "To read a property, use dot notation: obj.name. "
                "Or bracket notation: obj['name']. "
                "Bracket notation is required when the key is stored in a variable.",
                "const prevents reassigning the whole object. "
                "It does not prevent changing properties. "
                "obj.name = 'Beth' works even with const.",
                "Destructuring pulls properties into variables in one statement. "
                "const { name, age } = person. "
                "Cleaner than writing person.name and person.age separately.",
            ],
        },
        "challenger": {
            "visual": [
                "Four panels. Before beat 1: "
                "const user = {age: 25}. How do you read the age? [PAUSE]",
                "user.age or user['age']. "
                "Before beat 2: can you do user.age = 26 when user is const? [PAUSE]",
                "Yes — const prevents reassigning user itself, not its properties. "
                "Before beat 3: const { age } = user. What does this produce? [PAUSE]",
                "A variable called age with value 25.",
            ],
        },
    },

    "d-58": {  # Fetch and JSON
        "guide": {
            "auditory": [
                "fetch sends an HTTP request and returns a Promise. "
                "The Promise resolves to a Response object — "
                "not the data itself, but the HTTP response.",
                "A 404 or 500 does not reject the Promise. "
                "The Promise fulfils — but response.ok is false. "
                "Always check response.ok before calling response.json.",
                "response.json() reads the response body and parses it as JSON. "
                "It also returns a Promise — reading the body takes time too. "
                "Chain another .then to access the parsed data.",
                "Catch handles network failures — not 404 or 500. "
                "Network failures reject the Promise. "
                "HTTP error codes do not.",
            ],
        },
        "challenger": {
            "visual": [
                "Four panels. Before beat 1: "
                "fetch returns a Promise. What is its initial state? [PAUSE]",
                "Pending. "
                "Before beat 2: the server returns 404. "
                "Does the Promise reject? [PAUSE]",
                "No — it fulfils. response.ok is false. "
                "Before beat 3: when does .catch run? [PAUSE]",
                "On network failure — not on HTTP error codes. "
                "Before beat 4: response.json() returns what? [PAUSE]",
                "Another Promise — reading the body is also asynchronous.",
            ],
        },
    },

})

# ---------------------------------------------------------------------------
# BATCH 4 — CL03 Python: D-31, D-39, D-40, D-41, D-51, D-55, D-56, D-64
# ---------------------------------------------------------------------------

SCRIPTS.update({

    "d-31": {  # Python indentation
        "guide": {
            "auditory": [
                "Python uses indentation to define code blocks. "
                "Unlike JavaScript or C, there are no curly braces. "
                "The level of indentation tells Python "
                "which lines belong to which block.",
                "A colon at the end of a line signals that a block follows. "
                "if, for, while, def, class — all end with a colon. "
                "The next line must be indented.",
                "Lines at the same indent level belong to the same block. "
                "When you go back to the original indent, the block has ended.",
                "An IndentationError means Python found a line "
                "whose indentation does not match expectations. "
                "It stops the program before running anything.",
            ],
        },
        "kinesthetic": {
            "kinesthetic": [
                "In your Python file, write an if statement with a condition. "
                "Press Enter — Python expects the next line to be indented. "
                "Press Tab. VS Code indents by 4 spaces.",
                "Write a print inside the if block. "
                "Press Enter and go back to the original indent level. "
                "Write a second print — this is outside the block.",
                "Run the program with a condition that is false. "
                "Only the second print should run. "
                "Verify that indentation controls execution.",
                "Now deliberately mis-indent a line — "
                "add extra spaces to a line inside the block. "
                "Run. IndentationError appears. "
                "Fix it and run again.",
            ],
        },
    },

    "d-39": {  # Python notebook
        "guide": {
            "kinesthetic": [
                "Terminal visible with (.venv) prefix. "
                "That prefix confirms you are inside the virtual environment. "
                "Any package you install goes here, not into system Python.",
                "In the first cell, type a print statement and run it. "
                "The output appears directly below — no separate console needed.",
                "An expression without print displays its result automatically. "
                "2 + 3 * 4 evaluates to 14 — Python shows it.",
                "type() tells you what kind of object you have. "
                "type([1,2,3]) returns class list. "
                "Use it whenever you are unsure what a function returns.",
            ],
        },
        "challenger": {
            "kinesthetic": [
                "(.venv) confirmed. Before beat 1: "
                "type a cell with just the expression 10 / 3. "
                "Predict the output — integer or float? [PAUSE]",
                "3.3333... — float division in Python 3. "
                "Before beat 2: type type(10 / 3). What comes back? [PAUSE]",
                "float. "
                "Before beat 3: type a cell that raises a ZeroDivisionError. Run it. "
                "What does the traceback show? [PAUSE]",
                "File path, line number, and error message. "
                "The traceback is your map to the problem.",
            ],
        },
    },

    "d-40": {  # String slice ruler
        "guide": {
            "auditory": [
                "Every character in a Python string has an index — "
                "a position number starting at zero. "
                "C is at index 0. o is at index 1. And so on.",
                "A slice selects a range: text[start:stop]. "
                "Start is inclusive — the character at that index is included. "
                "Stop is exclusive — the character at that index is not included.",
                "Negative indices count from the right. "
                "Index minus-1 is the last character. "
                "Index minus-2 is second-to-last.",
                "text[2:7] starts at index 2 and stops before index 7. "
                "That gives you five characters: d, e, L, a, u.",
            ],
        },
        "challenger": {
            "visual": [
                "String and ruler visible. Before beat 1: "
                "what is the index of the letter L in CodeLaunch? [PAUSE]",
                "4. "
                "Before beat 2: text[-1] returns which character? [PAUSE]",
                "h — the last character. "
                "Before beat 3: text[0:4] returns which substring? [PAUSE]",
                "Code. "
                "Before beat 4: text[4:] returns which substring? [PAUSE]",
                "Launch — from index 4 to the end.",
            ],
        },
    },

    "d-41": {  # Try/except/finally
        "guide": {
            "auditory": [
                "try runs code that might fail. "
                "If no exception is raised, the success path runs. "
                "If any line in try raises an exception, Python immediately jumps to except. "
                "The remaining try lines do not run.",
                "except catches a specific exception type. "
                "You name the type after except — ZeroDivisionError, FileNotFoundError, ValueError. "
                "A bare except catches everything — use it only as a last resort.",
                "finally runs regardless. "
                "After the success path and after the error path. "
                "Use it for cleanup — close files, release connections, free resources.",
                "A common pattern: try the risky operation, "
                "except the specific errors you can handle, "
                "finally close the resource. "
                "This is how every robust Python program handles failure.",
            ],
        },
        "challenger": {
            "visual": [
                "Three blocks. Before beat 1: "
                "line 2 raises ZeroDivisionError. Which lines from try still run? [PAUSE]",
                "Only lines 1 and 2 — line 3 is skipped. "
                "Before beat 2: does finally run if line 2 raises an exception? [PAUSE]",
                "Yes — always. "
                "Before beat 3: what is the difference between bare except and except ValueError? [PAUSE]",
                "Bare except catches every exception including system exits. "
                "except ValueError catches only that specific type. "
                "Always catch specific types.",
            ],
        },
    },

    "d-51": {  # Lists and tuples
        "guide": {
            "auditory": [
                "Python has two ordered sequence types: list and tuple. "
                "They look similar — both hold items in order. "
                "The key difference is mutability. "
                "Lists can be changed. Tuples cannot.",
                "A list uses square brackets. "
                "You can append, remove, and change items. "
                "Lists are for collections that grow or change over time.",
                "A tuple uses parentheses. "
                "Once created, it cannot be modified. "
                "Tuples are for fixed groups of related values — coordinates, RGB colours, settings.",
                "Tuples are slightly faster than lists for read operations. "
                "They also signal intent: this data should not change. "
                "Use tuples for fixed data, lists for data that changes.",
            ],
        },
        "challenger": {
            "visual": [
                "List and tuple side by side. Before beat 1: "
                "which uses square brackets — list or tuple? [PAUSE]",
                "List uses square brackets. Tuple uses parentheses. "
                "Before beat 2: scores = [7,3,9]. scores.append(4) — does this work? [PAUSE]",
                "Yes — lists are mutable. "
                "Before beat 3: point = (7,3). point.append(4) — does this work? [PAUSE]",
                "AttributeError — tuples have no append method. "
                "Before beat 4: when would you choose a tuple over a list? [PAUSE]",
                "When the values should not change — coordinates, settings, return values.",
            ],
        },
    },

    "d-55": {  # Dictionaries
        "guide": {
            "auditory": [
                "A dictionary stores key-value pairs. "
                "Every key is unique. "
                "Keys are usually strings, but they can be any hashable type.",
                "Python hashes the key to find the slot in constant time. "
                "Looking up user['age'] takes the same time whether the dict has 3 items or 300.",
                "dict[key] raises KeyError if the key does not exist. "
                "dict.get(key) returns None instead of raising an error. "
                "dict.get(key, default) returns the default if the key is missing.",
                "Iterate with .items() to get key-value pairs, "
                ".keys() for keys only, .values() for values only.",
            ],
        },
        "challenger": {
            "visual": [
                "Dict table visible. Before beat 1: "
                "user = {'name':'Ama','age':19}. "
                "What does user['phone'] return? [PAUSE]",
                "KeyError. "
                "Before beat 2: user.get('phone') returns what? [PAUSE]",
                "None — no error. "
                "Before beat 3: user.get('phone', 'n/a') returns what? [PAUSE]",
                "'n/a' — the default. "
                "Before beat 4: how do you iterate over all key-value pairs? [PAUSE]",
                "for k, v in user.items(): — unpacks each pair.",
            ],
        },
    },

    "d-56": {  # Reading and writing files
        "guide": {
            "auditory": [
                "open() returns a file object. "
                "The mode string controls what you can do: "
                "r reads, w writes and replaces, a appends.",
                "The with statement ensures the file is closed automatically — "
                "even if an exception occurs inside the block. "
                "Always use with open instead of calling open and close manually.",
                "read() returns the entire file contents as a string. "
                "readlines() returns a list of lines. "
                "readline() returns one line at a time.",
                "Specify encoding='utf-8' to handle accented characters and emoji correctly. "
                "Without it, Python uses the system default — which varies by platform.",
            ],
        },
        "challenger": {
            "visual": [
                "Four panels. Before beat 1: "
                "open('data.txt', 'w') — what happens if data.txt already exists? [PAUSE]",
                "It is overwritten — all existing content is lost. "
                "Before beat 2: use 'a' mode. Now what happens to existing content? [PAUSE]",
                "New content is appended after existing content. "
                "Before beat 3: open('nope.txt') — file does not exist. What happens? [PAUSE]",
                "FileNotFoundError. "
                "Before beat 4: why use with open instead of open and close separately? [PAUSE]",
                "with guarantees the file is closed even if an exception occurs.",
            ],
        },
    },

    "d-64": {  # Virtual environment bubbles
        "guide": {
            "visual": [
                "The grey outer container is system Python — installed once on your machine. "
                "Every project shares it by default.",
                "The first bubble forms. "
                "python -m venv .venv creates an isolated space inside the project folder. "
                "Packages you install here stay here.",
                "The bubble has its own pip, its own Python version, its own packages. "
                "Installing requests 2.28 in this project does not affect any other project.",
                "A second bubble — a different project. "
                "It can have a completely different version of requests. "
                "Same machine, no conflicts.",
                "The membrane is real — packages cannot cross it. "
                "That is what isolation means.",
                "source .venv/bin/activate enters the bubble. "
                "The (.venv) prefix confirms you are inside. "
                "pip install now puts packages inside the bubble, not into system Python.",
                "pip freeze writes the exact package list to requirements.txt. "
                "Anyone can recreate your bubble exactly with pip install -r requirements.txt.",
            ],
            "auditory": [
                "Without virtual environments, every Python project on your computer "
                "shares the same package drawer. "
                "Project A needs requests 2.28. Project B needs requests 2.31. "
                "They cannot both be in the same drawer.",
                "A virtual environment gives each project its own drawer. "
                "It is a copy of Python and pip isolated inside the project folder.",
                "To create it: python -m venv .venv "
                "The dot means it is a hidden folder — out of sight, out of mind. "
                "The name .venv is a convention — you could call it anything.",
                "To enter it on Mac and Linux: source .venv/bin/activate "
                "On Windows: .venv\\Scripts\\activate "
                "The (.venv) prefix confirms you are inside.",
                "Every pip install now goes into the bubble. "
                "Every python command now uses the bubble's Python.",
                "pip freeze lists every installed package with exact versions. "
                "Redirect that into requirements.txt: pip freeze > requirements.txt "
                "Commit requirements.txt. "
                "Your teammates recreate the same bubble: pip install -r requirements.txt.",
                "One bubble per project. One requirements.txt per project. "
                "No conflicts. Reproducible environments. "
                "This is professional Python development.",
            ],
        },
        "storyteller": {
            "auditory": [
                "Two chefs, one kitchen. Both need flour. "
                "One needs gluten-free flour. "
                "One needs wheat flour. "
                "They cannot share the same bag.",
                "Virtual environments give each chef their own pantry. "
                "Chef A's pantry has gluten-free flour. "
                "Chef B's pantry has wheat flour. "
                "Same kitchen — different pantries.",
                "python -m venv .venv is ordering your own pantry. "
                "It arrives inside your project folder.",
                "source .venv/bin/activate unlocks your pantry. "
                "The (.venv) prefix is the key hanging on your belt.",
                "pip install puts ingredients into your pantry only. "
                "Chef B's pantry is unaffected.",
                "pip freeze > requirements.txt writes a shopping list of everything in your pantry. "
                "Any other chef can order the same ingredients: pip install -r requirements.txt.",
                "One rule: always check the (.venv) prefix before installing anything. "
                "If it is not there, you are cooking in someone else's kitchen.",
            ],
        },
    },

})

# ---------------------------------------------------------------------------
# BATCH 5 — CL04 Backend: D-25, D-28, D-32, D-33, D-34, D-35, D-36, D-60, D-61, D-62, D-65, D-66
# ---------------------------------------------------------------------------

SCRIPTS.update({

    "d-25": {  # SQL query to result grid
        "guide": {
            "auditory": [
                "SQL describes what data you want, not how to find it. "
                "SELECT says which columns. FROM says which table. "
                "WHERE filters which rows. ORDER BY sorts the result.",
                "SELECT and FROM are required. "
                "WHERE and ORDER BY are optional — "
                "without WHERE, every row is returned.",
                "Press run. The database executes the query. "
                "The result is a grid — rows and columns matching your specification.",
                "NULL appears when a cell has no value. "
                "It is not zero, not empty string — it is the absence of a value. "
                "NULL has special comparison rules: "
                "NULL equals NULL is false in SQL. Use IS NULL to check for it.",
                "The timing footer shows how long the query took. "
                "On a large table, a slow query means a missing index — "
                "that is covered in L076.",
            ],
        },
        "challenger": {
            "visual": [
                "Query editor visible. Before beat 1: "
                "which clause is required in every SELECT statement? [PAUSE]",
                "FROM — you must name the table. "
                "Before beat 2: WHERE age > 18 — name two rows that would be excluded. [PAUSE]",
                "Any user with age 18 or below. "
                "Before beat 3: a cell shows NULL. What does that mean? [PAUSE]",
                "The value is unknown — not zero, not empty string. "
                "Before beat 4: how do you check for NULL in a WHERE clause? [PAUSE]",
                "IS NULL or IS NOT NULL — not = NULL.",
            ],
        },
        "storyteller": {
            "auditory": [
                "SQL is like writing a question on a form at a government office. "
                "You fill in: columns I want — SELECT. "
                "Table I am asking about — FROM. "
                "Conditions the rows must meet — WHERE. "
                "How to sort the answer — ORDER BY. "
                "Hand it to the clerk — press Run.",
                "The clerk goes into the filing room — the database — "
                "pulls out the relevant files, filters by your conditions, "
                "sorts them, and brings back a stack. "
                "That stack is the result grid.",
                "NULL is a file with a blank in one field. "
                "The field exists — it just has no value filled in.",
                "ORDER BY is telling the clerk how to stack the files before returning. "
                "ASC is alphabetical from A. DESC is reverse.",
                "The timing footer is how long the clerk took. "
                "Long times mean the clerk searched every file — no index. "
                "An index is a shortcut list in the corner of the room.",
            ],
        },
    },

    "d-28": {  # Auth flow sequence
        "guide": {
            "auditory": [
                "Authentication is proving who you are. "
                "Every login flow follows six steps — "
                "and each step has a security concern.",
                "The login form sends credentials over HTTPS. "
                "HTTPS encrypts the transmission — the password never travels in plain text.",
                "The server hashes the submitted password with the same salt "
                "and compares it to the stored hash. "
                "If they match, the identity is confirmed.",
                "The server signs a JWT — a JSON Web Token. "
                "The payload is readable but cannot be forged "
                "without the server's secret key.",
                "The browser stores the token in localStorage or a cookie. "
                "Every subsequent request attaches the token in the Authorization header.",
                "The server validates the token signature on every request. "
                "A valid token returns the requested resource. "
                "An expired or invalid token returns 401 — the client must log in again.",
            ],
        },
        "mapper": {
            "visual": [
                "Six panels — the complete authentication journey. "
                "This map covers L071 through L073 and reappears in L094.",
                "Panel 1: the login form. "
                "Security concern: always send over HTTPS — never HTTP.",
                "Panel 2: bcrypt check. "
                "This is L071 — password hashing. "
                "The server never reads your password — it hashes your attempt and compares.",
                "Panel 3: JWT. "
                "Three segments. The signature is the security guarantee. "
                "Without the server's secret, the signature cannot be forged.",
                "Panel 4 and 5: token storage and transmission. "
                "Authorization Bearer is the standard header. "
                "localStorage is convenient but vulnerable to XSS — "
                "httpOnly cookies are safer.",
                "Panel 6: 200 or 401. "
                "Every API endpoint validates the token. "
                "This is L073 — authorisation. "
                "Authentication says who you are. "
                "Authorisation says what you may do.",
            ],
        },
    },

    "d-32": {  # ERD
        "guide": {
            "auditory": [
                "An entity-relationship diagram is the blueprint of your database. "
                "Before writing any SQL, you draw the tables and their relationships. "
                "This prevents data duplication and design errors.",
                "Each box is a table. Each row in a box is a column. "
                "PK marks the primary key — the unique identifier for each row. "
                "FK marks a foreign key — a reference to another table's primary key.",
                "The line connecting the tables shows the relationship. "
                "The crow's-foot symbol at the project end means: "
                "one user can have many projects — a one-to-many relationship.",
                "The foreign key owner_id in the project table "
                "stores the id of the user who owns that project. "
                "It is a pointer from the project to its user.",
                "Normalisation means splitting data across tables "
                "to avoid storing the same information twice. "
                "If the user's name changes, you change it in one place — the user table.",
            ],
        },
        "challenger": {
            "visual": [
                "Two tables, one line. Before beat 1: "
                "which column is the primary key in the user table? [PAUSE]",
                "id — BIGSERIAL, unique for every row. "
                "Before beat 2: where does the foreign key live — in user or in project? [PAUSE]",
                "In project — owner_id references user.id. "
                "Before beat 3: the crow's-foot is on the project side. "
                "What does that mean in English? [PAUSE]",
                "One user can have many projects. "
                "Before beat 4: I delete a user. What should happen to their projects? [PAUSE]",
                "The database enforces referential integrity — "
                "options are CASCADE delete or restrict deletion.",
            ],
        },
    },

    "d-33": {  # JOIN Venn
        "guide": {
            "auditory": [
                "A SQL JOIN combines columns from two tables "
                "based on a matching condition. "
                "The result is a wider table — columns from both sides.",
                "The ON clause specifies which columns match. "
                "users.id equals orders.user_id — "
                "this is the foreign key relationship from the ERD.",
                "INNER JOIN returns only rows that have a match on both sides. "
                "Users with no orders are excluded. "
                "Orders with no matching user are excluded.",
                "LEFT JOIN returns all rows from the left table "
                "plus matching rows from the right. "
                "Users with no orders appear with NULL in the order columns.",
            ],
        },
        "challenger": {
            "visual": [
                "Venn diagram. Before beat 1: "
                "INNER JOIN — which part of the Venn does it return? [PAUSE]",
                "Only the overlap. "
                "Before beat 2: LEFT JOIN — which part does it return? [PAUSE]",
                "The full left circle plus the overlap. "
                "Before beat 3: Kofi has no orders. "
                "Does he appear in an INNER JOIN result? [PAUSE]",
                "No — he has no match in the orders table. "
                "Before beat 4: in the LEFT JOIN result, "
                "what appears in Kofi's item and total columns? [PAUSE]",
                "NULL.",
            ],
        },
    },

    "d-34": {  # Hashing
        "guide": {
            "auditory": [
                "Passwords must never be stored in plaintext. "
                "If the database is breached, plaintext passwords expose every user. "
                "Hashing transforms the password into a fixed-length string "
                "that cannot be reversed.",
                "bcrypt is a deliberately slow hashing algorithm. "
                "The slowness is intentional — it makes brute-force attacks expensive. "
                "It also adds a unique salt to each hash, "
                "so the same password produces a different hash each time.",
                "The database stores only the hash — never the password. "
                "On login, bcrypt hashes the submitted password with the same salt "
                "and compares the result to the stored hash.",
                "The arrow with the blocked reverse is the key insight: "
                "you cannot go backwards. "
                "Given the hash, you cannot recover the original password. "
                "That is what one-way means.",
            ],
        },
        "challenger": {
            "visual": [
                "Machine and blocked reverse arrow. Before beat 1: "
                "what does bcrypt add to the password before hashing? [PAUSE]",
                "A salt — a random value unique to each hash. "
                "Before beat 2: why is bcrypt deliberately slow? [PAUSE]",
                "To make brute-force attacks computationally expensive. "
                "Before beat 3: at login, the submitted password is re-hashed. "
                "Why not compare passwords directly? [PAUSE]",
                "The database never stores the plaintext — only the hash. "
                "Before beat 4: two users have the same password. "
                "Will their stored hashes be the same? [PAUSE]",
                "No — different salts produce different hashes.",
            ],
        },
    },

    "d-35": {  # RBAC
        "guide": {
            "auditory": [
                "Role-based access control assigns permissions to roles, "
                "not to individual users. "
                "A user has a role. The role has permissions. "
                "Changing a role affects every user with that role.",
                "The matrix shows three roles across four actions. "
                "Admin can do everything. "
                "Editor can read and write but not delete. "
                "Viewer can only read.",
                "Every permission check happens on the server. "
                "Hiding a button in the UI is not a security control — "
                "anyone can send an API request directly.",
                "The server checks the token, finds the role, checks the matrix. "
                "If the action is not permitted for that role, it returns 403 Forbidden.",
            ],
        },
        "challenger": {
            "visual": [
                "Matrix visible. Before beat 1: "
                "an Editor sends DELETE /projects/7. What status code returns? [PAUSE]",
                "403 Forbidden. "
                "Before beat 2: a Viewer calls GET /projects. What status code returns? [PAUSE]",
                "200 — Viewers can read. "
                "Before beat 3: you hide the Delete button for Editors in the React UI. "
                "Is this sufficient security? [PAUSE]",
                "No — the server must enforce the check. "
                "Client-side controls can be bypassed with curl or DevTools.",
            ],
        },
    },

    "d-36": {  # Index scan
        "guide": {
            "auditory": [
                "Without an index, the database must check every row in the table "
                "to find the ones that match your WHERE clause. "
                "On a table with one million rows, that is one million comparisons.",
                "An index is a separate data structure — usually a B-tree — "
                "that the database maintains alongside the table. "
                "It sorts the indexed column and stores pointers to the rows.",
                "With the index, the database halves the search space at each step. "
                "One million rows requires about 20 comparisons. "
                "That is the difference between a full scan and an index lookup.",
                "Indexes make reads faster but writes slower — "
                "every INSERT, UPDATE, and DELETE must also update the index. "
                "Add indexes to columns you filter frequently. "
                "Do not index every column.",
            ],
        },
        "challenger": {
            "visual": [
                "Two panels. Before beat 1: "
                "1000 rows, no index. How many rows does the database read "
                "to find WHERE customer_id = 7? [PAUSE]",
                "Up to 1000 — it reads every row. "
                "Before beat 2: with an index, approximately how many comparisons? [PAUSE]",
                "About 10 — log base 2 of 1000. "
                "Before beat 3: you add an index to every column. "
                "What is the cost? [PAUSE]",
                "Slower writes — every change must update every index. "
                "More storage. Index only the columns you query frequently.",
            ],
        },
    },

    "d-60": {  # 3-tier architecture
        "guide": {
            "visual": [
                "Three tiers, stacked vertically. "
                "Browser on top — that is the client. "
                "FastAPI in the middle — that is the application server. "
                "PostgreSQL at the bottom — that is the database.",
                "HTTP and JSON connect tier 1 to tier 2. "
                "The browser sends requests. The API returns JSON responses.",
                "SQL connects tier 2 to tier 3. "
                "The API sends queries. The database returns rows.",
                "The browser never touches the database directly. "
                "All data access goes through the API — "
                "which enforces authentication and authorisation.",
                "Every professional web application follows this pattern. "
                "CL05 is tier 1. CL04 is tiers 2 and 3.",
            ],
        },
        "mapper": {
            "visual": [
                "This diagram is the map for every lesson in CL04 and CL05. "
                "Three tiers: React frontend, FastAPI backend, PostgreSQL database.",
                "Tier 1 — browser: "
                "L082 to L105 live here. React components, routing, state, effects.",
                "Tier 2 — API: "
                "L061 to L080 live here. FastAPI, routes, models, auth, validation.",
                "Tier 3 — database: "
                "L063 to L076 live here. Tables, queries, joins, indexes, transactions.",
                "The arrows show the only allowed communication paths. "
                "The browser cannot query the database directly. "
                "That restriction is a security boundary.",
            ],
        },
    },

    "d-61": {  # Transactions
        "guide": {
            "auditory": [
                "A transaction groups multiple database operations into one unit. "
                "Either all of them succeed — COMMIT — or none of them do — ROLLBACK.",
                "Here, two UPDATE statements move money between accounts. "
                "If the first UPDATE succeeds but the second fails, "
                "account A has less money but account B has not received it. "
                "That is data corruption.",
                "With a transaction, the database holds both changes in memory "
                "until COMMIT is called. "
                "If anything fails before COMMIT, ROLLBACK reverses everything. "
                "Account A stays at 500. Account B stays at 200.",
                "Transactions enforce the ACID properties: "
                "Atomicity — all or nothing. "
                "Consistency — data always meets constraints. "
                "Isolation — concurrent transactions do not see each other's uncommitted changes. "
                "Durability — committed changes survive a crash.",
            ],
        },
        "challenger": {
            "visual": [
                "BEGIN, two UPDATEs, COMMIT/ROLLBACK. Before beat 1: "
                "the first UPDATE runs. The second fails. "
                "What does the database do? [PAUSE]",
                "ROLLBACK — the first UPDATE is reversed. "
                "Before beat 2: what does COMMIT do? [PAUSE]",
                "Saves all changes in the transaction permanently to disk. "
                "Before beat 3: what do the initials ACID stand for? [PAUSE]",
                "Atomicity, Consistency, Isolation, Durability.",
            ],
        },
    },

    "d-62": {  # SQL injection
        "guide": {
            "auditory": [
                "SQL injection happens when user input is treated as SQL code "
                "instead of data. "
                "If you build a query by joining strings, "
                "an attacker can craft input that rewrites the query.",
                "The hostile input closes the string early with a quote, "
                "then adds SQL code — OR 1 equals 1 — "
                "that is always true. "
                "The WHERE clause matches every row. "
                "The attacker receives every user record.",
                "A parameterised query sends the input value separately from the SQL text. "
                "The database treats it as a data value, never as SQL code. "
                "The hostile input is searched for literally — no user is named that string.",
                "This is the most important SQL security rule: "
                "never build SQL from user input. "
                "Always use parameterised queries. "
                "Every database library supports them.",
            ],
        },
        "challenger": {
            "visual": [
                "Unsafe and safe panels. Before beat 1: "
                "name = ' OR '1'='1 is submitted. "
                "What does the WHERE clause evaluate to? [PAUSE]",
                "Always true — returns every user. "
                "Before beat 2: with a parameterised query, "
                "the same input is submitted. "
                "What does the database search for? [PAUSE]",
                "A user literally named ' OR '1'='1 — none found. "
                "Before beat 3: what is the Python syntax for a parameterised query? [PAUSE]",
                "cursor.execute('SELECT...WHERE name = %s', (name,))",
            ],
        },
    },

    "d-65": {  # JOIN Venn with result
        "guide": {
            "auditory": [
                "Two circles — users on the left, orders on the right. "
                "The overlap holds rows where the join condition matches.",
                "INNER JOIN returns only the overlap. "
                "Users with no orders — the left-only zone — are excluded. "
                "Orders with no matching user — the right-only zone — are excluded.",
                "LEFT JOIN returns the full left circle plus the overlap. "
                "Users without orders appear — but their order columns are NULL.",
                "In the result table, Kofi appears in the LEFT JOIN result "
                "with NULL in item and total. "
                "He was in the left circle but not the overlap.",
                "The ON clause is the join condition — "
                "it defines what overlap means. "
                "users.id = orders.user_id links the two tables via the foreign key.",
                "LEFT JOIN preserves the full left table — "
                "useful when you need every record from one side "
                "regardless of whether a match exists.",
            ],
        },
        "challenger": {
            "visual": [
                "Two circles. Before beat 1: "
                "which zone does INNER JOIN return? [PAUSE]",
                "Only the overlap — matching rows from both tables. "
                "Before beat 2: LEFT JOIN — Kofi has no orders. "
                "Does he appear in the result? [PAUSE]",
                "Yes — with NULL in the order columns. "
                "Before beat 3: RIGHT JOIN. "
                "Which circle is fully returned? [PAUSE]",
                "The right circle — all orders, with NULL for unmatched users. "
                "Before beat 4: how many rows does INNER JOIN return for this dataset? [PAUSE]",
                "Three — only the matched rows: two for Ama, one for Esi.",
            ],
        },
    },

    "d-66": {  # Network waterfall
        "guide": {
            "auditory": [
                "The Network tab in DevTools shows every HTTP request the page made. "
                "Each row is one request. The waterfall bar on the right "
                "shows when it started and how long each phase took.",
                "Purple is DNS lookup — finding the server's IP address. "
                "Blue is TCP connect — establishing the connection. "
                "Grey is waiting for the server's first byte — this is called TTFB. "
                "Amber is downloading the response body.",
                "A long grey bar means the server took time to process the request. "
                "That is the most common performance bottleneck — "
                "fix it with better server code, caching, or a CDN.",
                "photo.jpg returned 404. Its bar is short and ends after the grey segment — "
                "the server responded with an error but sent no file body. "
                "No amber segment means no download.",
                "The summary row at the bottom shows total requests, "
                "total bytes transferred, and load time. "
                "Use these numbers to measure the impact of optimisations.",
            ],
        },
        "challenger": {
            "visual": [
                "Three rows. Before beat 1: "
                "index.html has a long grey segment. "
                "What does that segment represent? [PAUSE]",
                "Waiting for the server's first byte — TTFB. "
                "Before beat 2: style.css has no purple or blue segments. "
                "Why? [PAUSE]",
                "The connection was reused — DNS and TCP already done from the first request. "
                "Before beat 3: photo.jpg returned 404. "
                "Why is there no amber download segment? [PAUSE]",
                "No file was returned — the server sent an error with no body. "
                "Before beat 4: how do you fix a long grey TTFB? [PAUSE]",
                "Faster server code, caching responses, or moving the server closer to users with a CDN.",
            ],
        },
    },

})

# ---------------------------------------------------------------------------
# BATCH 6 — CL05 React / Full-Stack: D-27, D-37, D-38, D-43, D-44, D-63
# ---------------------------------------------------------------------------

SCRIPTS.update({

    "d-27": {  # React re-render
        "guide": {
            "auditory": [
                "In React, the UI is a function of state. "
                "When state changes, React re-renders the component "
                "and updates only what changed in the DOM.",
                "Clicking the plus button calls setCount. "
                "setCount updates the state. "
                "React schedules a re-render of the Counter component.",
                "React runs the component function again. "
                "It produces new JSX. "
                "React compares the new output to the previous one — this is diffing.",
                "The diff finds only one change: the number inside the span. "
                "React patches only that one DOM node. "
                "The Header and ProjectCards are untouched — "
                "their DOM nodes are not re-created.",
                "One DOM operation. "
                "Zero layout recalculations for the unchanged components. "
                "This selective updating is the entire point of React.",
            ],
        },
        "challenger": {
            "visual": [
                "App with counter. Before beat 1: "
                "click plus. Which component re-renders? [PAUSE]",
                "Counter — it owns the state. "
                "Before beat 2: does Header re-render? [PAUSE]",
                "No — its props and parent state did not change. "
                "Before beat 3: React performs a diff. "
                "What is the minimum DOM change needed? [PAUSE]",
                "One textContent update — the counter number. "
                "Before beat 4: what would force Header to re-render? [PAUSE]",
                "Changing App's state, or passing new props to Header.",
            ],
        },
    },

    "d-37": {  # Component tree
        "guide": {
            "visual": [
                "Left: the component tree. "
                "App is the root. It renders Header and ProjectList. "
                "ProjectList renders two ProjectCard components.",
                "Right: the rendered UI. "
                "Each coloured region corresponds to one component in the tree.",
                "The sync lines connect tree nodes to rendered regions. "
                "Header maps to the header bar. "
                "Each ProjectCard maps to one card in the list.",
                "This mapping is what React DevTools shows. "
                "Hover a component in the tree — the region highlights. "
                "Click a region in the browser — the tree selects the component.",
            ],
        },
        "mapper": {
            "visual": [
                "Component tree and rendered UI — the master map for every React lesson. "
                "This structure appears in L082 through L105.",
                "Every component is a function that returns JSX. "
                "JSX describes one region of the UI. "
                "Nesting components creates nesting in the UI.",
                "Props flow down: App passes data to ProjectList, "
                "ProjectList passes data to each ProjectCard. "
                "Events flow up: a click in ProjectCard calls a function from App.",
                "The sync lines are the data-flow model. "
                "Understanding which component owns which region "
                "is the foundation of React architecture.",
            ],
        },
    },

    "d-38": {  # Loading, error, empty states
        "guide": {
            "auditory": [
                "Every data-fetching component needs to handle four states. "
                "Missing any one of them creates a broken user experience.",
                "Loading: data is in-flight. Show a spinner or skeleton. "
                "Never show stale or empty UI while waiting.",
                "Error: the fetch failed. "
                "Show a message and a recovery action. "
                "An unhandled error is a blank or frozen screen.",
                "Empty: data arrived but the collection is empty. "
                "Show a helpful message and a call to action. "
                "An empty list with no explanation looks broken.",
                "Success: data arrived and the collection is populated. "
                "Render the content.",
            ],
        },
        "challenger": {
            "visual": [
                "Four cards. Before beat 1: "
                "fetch() is called. Data is in-flight. Which state? [PAUSE]",
                "Loading. "
                "Before beat 2: network times out. Which state? [PAUSE]",
                "Error. "
                "Before beat 3: fetch succeeds, response is an empty array. "
                "Which state? [PAUSE]",
                "Empty — not error, not success with data. "
                "Before beat 4: I skip the loading state. "
                "What does the user see while data loads? [PAUSE]",
                "Either a blank screen or stale data from a previous fetch.",
            ],
        },
    },

    "d-43": {  # CSR / SSR / SSG
        "guide": {
            "auditory": [
                "Three rendering strategies, one goal: show the user content as fast as possible. "
                "The difference is when and where the HTML is built.",
                "Client-side rendering builds HTML in the browser using JavaScript. "
                "The first response is nearly empty. "
                "Users see a blank page until JavaScript downloads and executes.",
                "Server-side rendering builds HTML on the server for each request. "
                "The first response is a full page. "
                "Users see content immediately — then JavaScript activates it.",
                "Static generation builds HTML at deploy time. "
                "The CDN serves pre-built HTML instantly. "
                "Fastest first paint — but content is stale until rebuild.",
                "Choose: CSR for personalised dashboards, SSR for frequently changing data, "
                "SSG for content that rarely changes — blogs, documentation, marketing pages.",
            ],
        },
        "challenger": {
            "visual": [
                "Three strategies. Before beat 1: "
                "which strategy results in a blank first response? [PAUSE]",
                "CSR — the HTML has only an empty div until JavaScript runs. "
                "Before beat 2: SSR. When does the server generate the HTML? [PAUSE]",
                "On every request — fresh data each time. "
                "Before beat 3: SSG. When is the HTML built? [PAUSE]",
                "At deploy time — once, then served from CDN. "
                "Before beat 4: your site is a news homepage updated every hour. "
                "Which strategy? [PAUSE]",
                "SSR or SSG with revalidation — not CSR, because SEO needs pre-rendered content.",
            ],
        },
    },

    "d-44": {  # Next.js server/client boundary
        "guide": {
            "auditory": [
                "In Next.js, every component is a server component by default. "
                "It runs on the server — before the response is sent. "
                "It can query the database, read secrets, and fetch data. "
                "It cannot use browser APIs, state, or event handlers.",
                "Client components run in the browser. "
                "They can use useState, useEffect, and event handlers. "
                "They cannot access the database or server secrets.",
                "The 'use client' directive at the top of a file "
                "marks everything in that file as a client component. "
                "Move the boundary only when you need browser-specific behaviour.",
                "By default, make components server components. "
                "Add 'use client' only for interactivity — forms, buttons, real-time updates. "
                "This reduces the JavaScript sent to the browser.",
            ],
        },
        "challenger": {
            "visual": [
                "Server and client worlds. Before beat 1: "
                "DataTable queries the database. Server or client component? [PAUSE]",
                "Server — database access is not available in the browser. "
                "Before beat 2: SearchInput uses useState. Server or client? [PAUSE]",
                "Client — useState is a browser-only hook. "
                "Before beat 3: you put useState in a server component. What happens? [PAUSE]",
                "Build error — React hooks cannot be used in server components. "
                "Before beat 4: what is the directive that marks a client component? [PAUSE]",
                "'use client' on the first line of the file.",
            ],
        },
    },

    "d-63": {  # useEffect timeline
        "guide": {
            "auditory": [
                "useEffect synchronises a component with an external system. "
                "It runs after the component renders — not during.",
                "The dependency array controls when the effect re-runs. "
                "An empty array means: run once after mount, never again. "
                "Omitting the array means: run after every render.",
                "When a dependency changes, React runs cleanup first, "
                "then runs the effect again with the new value. "
                "Cleanup cancels any in-flight operations from the previous run.",
                "On unmount, React runs cleanup one final time. "
                "Without cleanup, event listeners, timers, and subscriptions leak. "
                "They keep running even after the component is gone.",
                "The console panel shows the lifecycle in real output. "
                "Every effect and cleanup is logged with its userId. "
                "Match the console lines to the timeline events.",
                "The golden rule: "
                "if your effect starts something, return a function that stops it.",
            ],
        },
        "challenger": {
            "visual": [
                "Timeline and console. Before beat 1: "
                "dependency array is empty []. When does the effect run? [PAUSE]",
                "Once — after mount only. "
                "Before beat 2: userId changes from 1 to 2. "
                "What runs before the new effect? [PAUSE]",
                "Cleanup from the previous effect — controller.abort(). "
                "Before beat 3: the component unmounts. "
                "Does cleanup run? [PAUSE]",
                "Yes — always on unmount. "
                "Before beat 4: I forget to return the cleanup function. "
                "What is the consequence? [PAUSE]",
                "Memory leak — the fetch or subscription from the previous render keeps running.",
            ],
        },
    },

})

# ---------------------------------------------------------------------------
# BATCH 7 — CL06 Professional: D-29, D-30, D-46, D-47, D-48, D-49, D-52
# ---------------------------------------------------------------------------

SCRIPTS.update({

    "d-29": {  # Docker build/run
        "guide": {
            "auditory": [
                "A Dockerfile is a recipe. "
                "Each line is one instruction that creates one layer of the image. "
                "Every layer is cached — if the instruction has not changed, "
                "the cache is reused.",
                "docker build runs each instruction in order. "
                "FROM pulls the base image. "
                "COPY copies files from your machine into the image. "
                "RUN executes a command inside the image.",
                "Layers 1, 2, and 3 are cached — the base image, package spec, and install step "
                "have not changed. "
                "Only layers 4 and 5 rebuild — the source code changed.",
                "docker run starts a container from the image. "
                "The -p flag maps a port on your machine to a port inside the container. "
                "8080 on your machine forwards to port 80 inside the container.",
                "The app is now running in an isolated environment. "
                "It behaves identically on any machine that has Docker installed.",
            ],
        },
        "mapper": {
            "visual": [
                "Build log and topology — the two phases of containerisation. "
                "This design connects L117 CI/CD, L118 GitHub Actions, "
                "L119 containers, and L120 deployment.",
                "Phase 1: docker build. Each line creates a layer. "
                "Cached layers appear in green — the build is incremental. "
                "Only changed layers and those after them rebuild.",
                "Phase 2: docker run. The image runs as a container. "
                "The port bridge maps your laptop to the container's internal port. "
                "localhost:8080 reaches the app.",
                "In production, the container runs on a cloud server instead of your laptop. "
                "The port bridge maps to the server's public port. "
                "Same Dockerfile, same image, different host.",
            ],
        },
    },

    "d-30": {  # Merge conflict
        "guide": {
            "auditory": [
                "A merge conflict happens when two branches changed the same line differently. "
                "Git cannot decide which version is correct — "
                "so it marks both versions in the file and pauses.",
                "The conflict markers show both versions. "
                "Less-than-less-than-less-than HEAD marks your version. "
                "The equals row is the separator. "
                "Greater-than-greater-than-greater-than feature marks the incoming branch.",
                "You choose which version to keep — or write a new version that combines both. "
                "Remove all three marker lines. "
                "Save the file. "
                "git add the resolved file. "
                "git commit to complete the merge.",
                "A merge commit records that two branches were joined. "
                "It has two parents — both branch tips. "
                "Main now contains the feature.",
            ],
        },
        "challenger": {
            "visual": [
                "Three panels. Before beat 1: "
                "which side does HEAD mark in a conflict? [PAUSE]",
                "Your current branch — the branch you are merging into. "
                "Before beat 2: you want to keep the incoming version. "
                "What do you do? [PAUSE]",
                "Delete your version and all three marker lines. "
                "Keep only the incoming version. "
                "Before beat 3: after resolving, what two git commands complete the merge? [PAUSE]",
                "git add the resolved file, then git commit.",
            ],
        },
    },

    "d-46": {  # CI/CD pipeline
        "guide": {
            "auditory": [
                "A CI/CD pipeline automates the journey from code push to production deployment. "
                "Every push triggers the pipeline. "
                "Each stage must pass before the next stage begins.",
                "The passing run shows all five stages in green. "
                "Tests, lint, build, staging, production — "
                "each one verified before the next runs.",
                "The failing run shows tests failing at stage one. "
                "The pipeline halts. "
                "Lint, build, staging, and production are all blocked. "
                "Broken code cannot reach production.",
                "The developer is notified — Slack, email, and a failed PR check. "
                "They fix the failing test, push again, "
                "and the pipeline restarts from the beginning.",
                "Only a fully green pipeline reaches production. "
                "That guarantee is the value of CI/CD.",
            ],
        },
        "challenger": {
            "visual": [
                "Two runs. Before beat 1: "
                "Run 213 is green. How many stages passed? [PAUSE]",
                "Five — all of them. "
                "Before beat 2: Run 214 fails at Tests. "
                "Which stages are skipped? [PAUSE]",
                "Lint, Build, Staging, and Production. "
                "Before beat 3: what is the purpose of the staging stage? [PAUSE]",
                "A production-like environment for final testing before real users are affected. "
                "Before beat 4: a developer skips tests to deploy faster. "
                "What is the risk? [PAUSE]",
                "Broken code reaches production — users are affected before the bug is caught.",
            ],
        },
    },

    "d-47": {  # Container vs VM
        "guide": {
            "auditory": [
                "A virtual machine packages a full operating system. "
                "The guest OS, the application, and all dependencies "
                "sit above a hypervisor that emulates hardware. "
                "Each VM is two gigabytes or more and takes thirty to sixty seconds to boot.",
                "A container shares the host operating system kernel. "
                "It packages only the application and its dependencies — "
                "not an entire OS. "
                "Containers start in milliseconds and consume megabytes.",
                "The difference: a VM is a whole house. "
                "A container is a furnished room in a shared building. "
                "Same security boundary, far less overhead.",
            ],
        },
        "challenger": {
            "visual": [
                "Two stacks. Before beat 1: "
                "which layer does a VM have that a container does not? [PAUSE]",
                "A guest operating system and a hypervisor. "
                "Before beat 2: containers start in milliseconds. "
                "What enables that? [PAUSE]",
                "They share the host kernel — no OS boot needed. "
                "Before beat 3: when would you choose a VM over a container? [PAUSE]",
                "When you need a different OS kernel — "
                "or for stronger isolation between untrusted workloads.",
            ],
        },
    },

    "d-48": {  # Docker layer cache
        "guide": {
            "auditory": [
                "Docker builds images in layers. "
                "Each Dockerfile instruction creates one layer. "
                "Docker caches each layer. "
                "On rebuild, it reuses layers that have not changed.",
                "When you change a file, Docker invalidates that layer "
                "and every layer after it. "
                "Layers before the change are still served from cache.",
                "Here, source code changed at layer 4. "
                "Layers 1, 2, and 3 are cached — base image, package spec, install. "
                "Only layers 4 and 5 rebuild.",
                "Order layers least-often-changed first. "
                "Copy the package.json before copying the source code. "
                "npm ci runs only when dependencies change — not on every code change. "
                "Cold build 63 seconds becomes a rebuild of 4 seconds.",
            ],
        },
        "challenger": {
            "visual": [
                "Five layers. Before beat 1: "
                "you change src/app.js. Which layers rebuild? [PAUSE]",
                "Layers 4 and 5 — COPY . . and RUN npm build. "
                "Before beat 2: you add a new dependency to package.json. "
                "Which layers rebuild? [PAUSE]",
                "Layers 2, 3, 4, and 5 — the cache is invalidated at COPY package.json. "
                "Before beat 3: why do you copy package.json before the source code? [PAUSE]",
                "So npm ci is cached when only source code changes — "
                "not invalidated on every file edit.",
            ],
        },
    },

    "d-49": {  # Observability
        "guide": {
            "auditory": [
                "Observability means being able to understand what your system is doing "
                "from the outside, without modifying it. "
                "Three types of signal: metrics, logs, and traces.",
                "Metrics are numbers over time. "
                "Response time, error rate, request count. "
                "A spike in a metric is the first signal that something is wrong.",
                "Logs are records of what happened. "
                "Timestamps, error messages, request IDs. "
                "When a metric alerts, you pivot to logs "
                "to find the specific event that caused the spike.",
                "Traces follow one request through every service it touched. "
                "A waterfall chart shows each step and its duration. "
                "The slow step — the database query — is immediately visible.",
            ],
        },
        "challenger": {
            "visual": [
                "Three panels. Before beat 1: "
                "p95 latency spikes. Which signal do you look at first? [PAUSE]",
                "Metrics — the spike tells you something is wrong. "
                "Before beat 2: metrics show a problem at 09:41. "
                "What do you look at next? [PAUSE]",
                "Logs — to find the specific request or error at that time. "
                "Before beat 3: the log shows a trace ID. "
                "What does the trace show? [PAUSE]",
                "Every step of one request with timing — "
                "the database query took 1.62 seconds, which explains the spike.",
            ],
        },
    },

    "d-52": {  # Branch + PR + merge
        "guide": {
            "auditory": [
                "Feature branches keep work-in-progress off the main branch. "
                "Main stays deployable at all times. "
                "The feature branch is a safe space to experiment.",
                "When the feature is ready, a pull request opens. "
                "PR is not just a merge request — it is a code review. "
                "Teammates read the diff, comment, suggest changes.",
                "After approval, the branch merges into main. "
                "Main now contains the feature. "
                "The branch can be deleted — its history is preserved in the merge commit.",
                "This workflow is used in every professional engineering team. "
                "No one pushes directly to main. "
                "Every change goes through a branch and a review.",
            ],
        },
        "challenger": {
            "visual": [
                "Branch graph with PR. Before beat 1: "
                "why do teams use feature branches instead of pushing to main? [PAUSE]",
                "To keep main stable and deployable at all times. "
                "Before beat 2: a PR is open. "
                "What must happen before it can merge? [PAUSE]",
                "All CI checks pass and at least one approving review. "
                "Before beat 3: the branch is merged and deleted. "
                "Is the commit history lost? [PAUSE]",
                "No — the commits are preserved in the merge commit. "
                "git log on main shows the full history.",
            ],
        },
    },

    # ------------------------------------------------------------------
    # d-42  Python virtual environment bubbles  (4 beats)
    # ------------------------------------------------------------------
    "d-42": {
        "guide": {
            "visual": [
                "Think of a virtual environment as a lunchbox — "
                "it carries exactly the food this project needs, "
                "and doesn't share with anyone else's lunchbox.",
                "We run python -m venv .venv. "
                "Watch the new folder appear — that's our private lunchbox.",
                "source .venv/bin/activate on Mac/Linux, "
                "or .venv\\Scripts\\activate on Windows. "
                "The prompt prefix tells you the lunchbox is open.",
                "pip install puts packages inside this lunchbox only. "
                "pip freeze > requirements.txt seals the lid "
                "so anyone can recreate it exactly.",
            ],
            "auditory": [
                "Imagine every project has its own lunchbox. "
                "Packages go in, packages stay there — "
                "they never mix with another project's lunchbox.",
                "python -m venv .venv creates the lunchbox folder. "
                "Notice the .venv directory in your project root.",
                "Activate it. The terminal prefix confirms "
                "you are now eating from this lunchbox.",
                "Install what you need. pip freeze records the contents. "
                "requirements.txt is the packing list anyone can follow.",
            ],
            "kinesthetic": [
                "Let's build the lunchbox together. "
                "Type: python -m venv .venv",
                "Activate it now. "
                "Mac/Linux: source .venv/bin/activate  "
                "Windows: .venv\\Scripts\\activate",
                "Install a package: pip install requests  "
                "Now only this project has it.",
                "Seal the lid: pip freeze > requirements.txt  "
                "Open that file — every package and its version is listed.",
            ],
            "reading": [
                "A virtual environment isolates project dependencies. "
                "Create: python -m venv .venv",
                "Activate: source .venv/bin/activate (Mac/Linux) "
                "or .venv\\Scripts\\activate (Windows).",
                "Install packages freely. They land inside .venv, "
                "not in your global Python installation.",
                "Export: pip freeze > requirements.txt  "
                "Recreate: pip install -r requirements.txt",
            ],
        },
        "mapper": {
            "auditory": [
                "Virtual environments slot into the full Python workflow: "
                "d-39 covers notebooks, d-41 covers exceptions, "
                "here we handle dependency isolation. "
                "Every professional Python project uses one.",
                "python -m venv .venv — the venv module is in the standard library. "
                "No install required.",
                "Activate. From here, pip targets the local site-packages, "
                "not the system interpreter.",
                "Freeze to requirements.txt. "
                "The deploy target runs pip install -r requirements.txt "
                "to build an identical environment.",
            ],
        },
        "challenger": {
            "visual": [
                "Here's a virtual environment diagram. "
                "Before we activate: what goes wrong if two projects "
                "share the same global Python installation? [PAUSE]",
                "Package version conflicts — project A needs requests 2.28, "
                "project B needs 2.31. They can't coexist globally. "
                "Virtual envs solve that. Activate now.",
                "Now install a package. Before the install: "
                "where does pip put the files? [PAUSE]",
                "Inside .venv/lib/pythonX.Y/site-packages — "
                "completely separate from the system Python. "
                "pip freeze proves it.",
            ],
        },
        "coach": {
            "kinesthetic": [
                "Create .venv right now: python -m venv .venv  "
                "Done? Activate it. Ready?",
                "Activate. See the prefix? Good. "
                "Quick check: which python should print the .venv path.",
                "Install requests. Run: pip show requests  "
                "What's the Location field showing?",
                "Freeze it: pip freeze > requirements.txt  "
                "Open that file — every package and version is there. "
                "You just made your project reproducible.",
            ],
        },
        "storyteller": {
            "auditory": [
                "Maria is a freelancer. She has three clients. "
                "Client A needs an old version of a library; "
                "client C needs the new one. "
                "Without virtual environments, her laptop is a war zone. "
                "With them: three lunchboxes, three clean projects.",
                "She creates the environment for each project: "
                "python -m venv .venv. Done in seconds.",
                "She activates the right one before working. "
                "The prompt reminds her which project she's in.",
                "She freezes requirements before sending code to the client. "
                "The client runs one command and gets the identical setup. "
                "No surprises. That's professional Python.",
            ],
        },
    },

    # ------------------------------------------------------------------
    # d-59  SQL SELECT / FROM / WHERE / ORDER BY  (6 beats)
    # ------------------------------------------------------------------
    "d-59": {
        "guide": {
            "visual": [
                "Think of a SQL query as a request to a librarian: "
                "'I want these columns, from that shelf, "
                "only books matching this filter, sorted by title.'",
                "SELECT names the columns — the librarian grabs only those fields.",
                "FROM names the table — the shelf the librarian walks to.",
                "WHERE is the filter — she checks every row "
                "and only keeps the ones where this condition is true.",
                "ORDER BY sorts the survivors — ascending by default.",
                "Watch the row count drop as WHERE filters, "
                "then the remaining rows reorder. "
                "That sequence — filter then sort — always runs in that order.",
            ],
            "auditory": [
                "SQL reads like a request: select these columns, "
                "from this table, where this is true, "
                "in this order. Four keywords, one idea.",
                "SELECT picks the columns. * means all of them.",
                "FROM tells the engine which table to scan.",
                "WHERE filters. Only rows where the condition is true survive.",
                "ORDER BY sorts survivors. ASC is the default; DESC reverses it.",
                "Together: SELECT → FROM → WHERE → ORDER BY. "
                "The database runs them in that internal order "
                "even though you write SELECT first.",
            ],
            "kinesthetic": [
                "Let's write one live. Start with: SELECT name, score",
                "Add: FROM students",
                "Add: WHERE score > 70  — run it. "
                "Notice fewer rows come back.",
                "Add: ORDER BY score DESC  — run again. "
                "The highest scores are now on top.",
                "Now try: SELECT * FROM students WHERE score = 100  "
                "What comes back?",
                "Remove the WHERE clause. "
                "Compare the row counts. "
                "WHERE is the gatekeeper between full table and your result.",
            ],
            "reading": [
                "SELECT col1, col2 FROM table WHERE condition ORDER BY col ASC|DESC",
                "SELECT: list the columns to return. * returns all.",
                "FROM: identifies the table.",
                "WHERE: boolean filter — only TRUE rows pass.",
                "ORDER BY: sorts the result set. Default ASC.",
                "Execution order (internal): FROM → WHERE → SELECT → ORDER BY. "
                "Write order differs from execution order.",
            ],
        },
        "mapper": {
            "auditory": [
                "This query maps to the full SQL arc: "
                "d-25 showed query-to-grid, d-33 showed JOINs, "
                "d-62 showed injection. "
                "SELECT / WHERE / ORDER BY is the foundation for all of them.",
                "SELECT chooses columns. In production queries, "
                "avoid SELECT * — name exactly what you need.",
                "FROM names the table. Schemas prefix it: schema.table.",
                "WHERE runs against every row before SELECT resolves. "
                "Index the WHERE columns for performance.",
                "ORDER BY sorts the final result. "
                "Without it, row order is undefined — "
                "never rely on insertion order.",
                "Together these four clauses build every reporting query "
                "you will ever write.",
            ],
        },
        "challenger": {
            "visual": [
                "SQL query diagram. "
                "Before we look at the keywords: "
                "SQL was designed to read like English — "
                "can you guess what SELECT, FROM, WHERE, and ORDER BY do "
                "just from the words? [PAUSE]",
                "SELECT picks the columns. How many columns does SELECT * return? [PAUSE]",
                "FROM names the table. "
                "WHERE filters. "
                "Before the next beat: "
                "does WHERE run before or after SELECT resolves? [PAUSE]",
                "WHERE runs first internally — "
                "the engine filters the rows before deciding which column values to return. "
                "ORDER BY: ascending or descending? [PAUSE]",
                "ASC is the default. DESC reverses. "
                "Before beat 5: if you ORDER BY without a WHERE, "
                "what does the result set contain? [PAUSE]",
                "Every row in the table, sorted. "
                "WHERE is optional — without it, nothing is filtered out.",
            ],
        },
        "coach": {
            "kinesthetic": [
                "Open your SQL editor. "
                "Type: SELECT * FROM customers  — run it. "
                "How many rows?",
                "Now add: WHERE country = 'Ghana'  — run again. "
                "Fewer rows? Good. WHERE is working.",
                "Replace * with: name, email  — run. "
                "Notice you're only seeing those two columns now.",
                "Add: ORDER BY name ASC  — run. "
                "Names are alphabetical.",
                "Change ASC to DESC — run. "
                "Reversed. Same data, different sort.",
                "Final challenge: write a query that returns "
                "the top 5 customers by order_total. "
                "Hint: you need WHERE (optional), ORDER BY, and LIMIT.",
            ],
        },
        "storyteller": {
            "auditory": [
                "Kwame runs a small online shop. "
                "He wants to know which customers in Accra "
                "spent more than 500 cedis, sorted by most recent order. "
                "He writes one SQL query and gets the answer in milliseconds.",
                "SELECT name, total — he only needs the name and the total.",
                "FROM orders — the shelf holding every order record.",
                "WHERE city = 'Accra' AND total > 500 — "
                "only Accra customers who crossed the threshold.",
                "ORDER BY order_date DESC — most recent first.",
                "He runs it. Twenty-three rows. "
                "He now knows exactly who to call "
                "for his loyalty promotion. "
                "Four keywords, one business question answered.",
                "That's what SQL does: "
                "it turns a business question into a precise, "
                "reproducible question you ask the database.",
            ],
        },
    },

    # ------------------------------------------------------------------
    # dNN  Generic placeholder  (1 beat)
    # ------------------------------------------------------------------
    "dNN": {
        "guide": {
            "visual": [
                "This concept is coming in a future design. "
                "Watch this space.",
            ],
        },
    },

})

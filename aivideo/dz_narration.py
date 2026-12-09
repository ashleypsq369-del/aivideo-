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

"""Real-world connection scene generator.

Produces a "you've seen this in real life" scene for each lesson that
shows how the concepts connect to actual websites, tools, or career paths.

The scene uses lesson_studio.html's split-panel demo card to show:
  - Left panel:  "You just learned..." with concept summary
  - Right panel: "Real sites use this:" with named examples
  - Career connection footer

The generator draws from a topic-matched catalog of real-world examples
covering the full 130-lesson CodeLaunch curriculum topics.

Usage
-----
    from aivideo.realworld import make_realworld_scene
    scene = make_realworld_scene(
        topic    = "HTML document structure",
        concepts = ["DOCTYPE", "head", "body", "title"],
        lesson_id= "L001",
    )
    # Returns a Scene ready for the pipeline
"""

from __future__ import annotations

from aivideo.models import Scene

# ---------------------------------------------------------------------------
# Catalog: topic keywords → (site_name, what_they_use, career_note)
# Covers the six CodeLaunch course blocks (CL01-CL06)
# ---------------------------------------------------------------------------

_CATALOG: list[tuple[tuple[str, ...], list[tuple[str, str]], str]] = [
    # HTML fundamentals
    (("html", "doctype", "document", "structure", "head", "body", "tag"),
     [("Wikipedia",  "Every article page is one HTML document with head and body"),
      ("GitHub",     "README files are converted to HTML with the same tag structure"),
      ("BBC News",   "Each story uses semantic HTML tags — header, main, article, footer")],
     "HTML knowledge is required in every front-end and full-stack job posting"),

    # CSS & layout
    (("css", "selector", "flexbox", "grid", "layout", "responsive", "media", "cascade"),
     [("Airbnb",    "Uses CSS Grid for its card layouts across all screen sizes"),
      ("Twitter/X", "Flexbox positions every tweet, button, and sidebar"),
      ("Spotify",   "Media queries switch between mobile and desktop layouts")],
     "CSS is listed in 90 % of front-end developer roles on LinkedIn"),

    # JavaScript fundamentals
    (("javascript", "variable", "function", "loop", "array", "event", "dom"),
     [("Google Search", "Autocomplete predictions are powered by JavaScript events"),
      ("YouTube",       "Video player controls — play, pause, seek — are all JS functions"),
      ("Amazon",        "Add-to-cart button runs a JavaScript event listener")],
     "JavaScript is the most-used programming language on GitHub for 10+ years"),

    # Terminal & CLI
    (("terminal", "command", "mkdir", "cd ", "git", "npm", "bash", "shell", "cli"),
     [("GitHub Actions", "Every CI/CD pipeline runs shell commands in a terminal"),
      ("Heroku / Railway", "Deployments are triggered with git push from the terminal"),
      ("VS Code",          "Built-in terminal runs the same commands you just learned")],
     "Command-line skills separate junior developers from mid-level candidates"),

    # Git & version control
    (("git", "commit", "branch", "merge", "repository", "version"),
     [("Linux kernel",  "Managed in Git with 800,000+ commits across 30 years"),
      ("React",         "Every change to React goes through a Git pull request"),
      ("Your own code", "Every professional project uses git to avoid losing work")],
     "Git is listed as a requirement in virtually every software job description"),

    # HTTP & the web
    (("http", "request", "response", "server", "client", "fetch", "api", "rest"),
     [("Weather apps",  "Fetch current temperature via an HTTP GET to a weather API"),
      ("Google Maps",   "Every map tile is an HTTP request to Google's servers"),
      ("Stripe",        "Payment processing sends HTTP POST requests with card data")],
     "Every web and mobile developer works with HTTP requests daily"),

    # Python
    (("python", "def ", "list", "dict", "loop", "import", "script", "class"),
     [("Instagram", "Back-end built in Python/Django — serving 2 billion users"),
      ("Netflix",   "Uses Python for its recommendation engine and data pipelines"),
      ("NASA",      "Scientists write Python scripts to process spacecraft data")],
     "Python tops the TIOBE index and is the entry language for most data roles"),

    # Databases
    (("database", "sql", "query", "table", "schema", "select", "insert", "join"),
     [("LinkedIn",  "Profile data, connections, messages stored in relational databases"),
      ("Spotify",   "Song metadata and playlists managed in SQL and NoSQL databases"),
      ("NHS",       "Patient records stored and queried using SQL databases")],
     "SQL is the most demanded technical skill in data analyst job postings"),

    # React / components
    (("react", "component", "props", "state", "hook", "jsx"),
     [("Facebook",    "React was invented at Facebook — the whole UI is components"),
      ("Airbnb",      "Rebuilt their front-end in React — faster development cycles"),
      ("Atlassian",   "Jira and Trello UIs are built entirely with React components")],
     "React is the most popular front-end framework — used in 40 % of web apps"),

    # Deployment & DevOps
    (("deploy", "ci", "cd", "pipeline", "docker", "cloud", "aws", "heroku"),
     [("GitHub",    "GitHub Actions runs automated tests and deployments on every push"),
      ("Vercel",    "Deploys front-end apps globally in seconds from a git push"),
      ("Netflix",   "Deploys code hundreds of times per day using CI/CD pipelines")],
     "DevOps and CI/CD skills command a 20-30 % salary premium"),

    # Security
    (("security", "authentication", "password", "token", "jwt", "https", "xss", "csrf"),
     [("Banks",       "Every online banking session uses HTTPS and token authentication"),
      ("Google",      "OAuth tokens let you sign into apps without sharing your password"),
      ("HaveIBeenPwned", "Shows how many times unsecured passwords have been leaked")],
     "Security-aware developers are in demand across every sector"),

    # Data & APIs
    (("data", "json", "api", "endpoint", "axios", "fetch"),
     [("OpenWeatherMap", "Free weather API returns JSON data to millions of apps"),
      ("GitHub API",     "Powers thousands of developer tools with JSON responses"),
      ("Twitter API",    "Every third-party Twitter client uses the JSON REST API")],
     "API integration is listed in over 60 % of developer job descriptions"),
]

_DEFAULT_EXAMPLES = [
    ("Real websites", "Use these same concepts across millions of pages"),
    ("Your portfolio", "Will demonstrate this skill to future employers"),
    ("Open source",    "Every popular open-source project relies on this"),
]
_DEFAULT_CAREER = "This skill appears in real developer job descriptions worldwide"


def _match(topic: str, concepts: list[str]) -> tuple:
    combined = (topic + " " + " ".join(concepts)).lower()
    best_score, best_entry = 0, None
    for keywords, examples, career in _CATALOG:
        score = sum(1 for k in keywords if k in combined)
        if score > best_score:
            best_score, best_entry = score, (examples, career)
    if best_entry:
        return best_entry
    return _DEFAULT_EXAMPLES, _DEFAULT_CAREER


def make_realworld_scene(
    topic:    str,
    concepts: list[str] | None = None,
    lesson_id: str = "L001",
) -> Scene:
    """Return a Scene that shows real-world usage of the lesson concepts.

    The scene uses the demo card (panels=[left,right]) layout in
    lesson_studio.html so it renders as a side-by-side comparison.
    """
    concepts = concepts or []
    examples, career_note = _match(topic, concepts)

    # Build narration
    site_names = ", ".join(e[0] for e in examples[:2])
    narration = (
        f"Every website you've visited uses {topic}. "
        f"Sites like {site_names} rely on exactly what you just learned. "
        f"{career_note}. "
        f"You just took your first step."
    )

    # Left panel: concept summary
    left_lines = [f"You learned: {topic}"]
    for c in concepts[:4]:
        left_lines.append(f"  · {c}")

    # Right panel: real examples
    right_lines = ["Real sites use this:"]
    for site, usage in examples[:3]:
        right_lines.append(f"  {site}")
        right_lines.append(f"    {usage[:55]}")

    left  = "\n".join(left_lines)
    right = "\n".join(right_lines)

    return Scene(
        kind         = "bullets",
        title        = f"Real World: {topic}"[:60],
        bullets      = [
            f"{e[0]}: {e[1][:60]}" for e in examples[:3]
        ] + [career_note[:70]],
        narration    = narration,
        icon         = "globe",
        takeaway     = career_note,
        teaching_role = "transfer",
        visual       = {
            "type":          "demo",
            "panels":        [left, right],
            "panel_headings": ["What you learned", "Where it's used"],
            "realworld":     True,
            "career_note":   career_note,
        },
    )


def inject_realworld_scenes(plan, lesson_id: str = "L001"):
    """Inject one real-world connection scene into a plan.

    Placed before the final summary/recap scene so it appears as the
    natural penultimate moment of the lesson.
    """
    # Gather concepts from bullet scenes
    concepts = []
    for s in plan.scenes:
        if s.kind in ("bullets", "title"):
            concepts.extend(s.bullets[:2])
            concepts.append(s.title)

    rw_scene = make_realworld_scene(
        topic    = plan.topic,
        concepts = concepts[:8],
        lesson_id= lesson_id,
    )

    # Insert before the last summary scene
    scenes = list(plan.scenes)
    insert_at = len(scenes)
    for i in range(len(scenes) - 1, -1, -1):
        if scenes[i].kind in ("summary", "flashcard"):
            insert_at = i
            break
    scenes.insert(insert_at, rw_scene)
    plan.scenes = scenes
    return plan

"""Everything a recruiter reads on the site.

Edit this file, not the template. Swapping a project means replacing one dict
in PROJECTS; adding an award link means filling in that award's `href`.
"""

PROFILE = {
    "name": "Bekzat Uraimov",
    "headline": "Software Engineer",
    "subhead": "Backend and systems",
    # printed as HTML, so links work
    "lede": [
        "Hi! I'm Bek, currently pursuing my BS in CS at Bellevue College. I'm working on the backend for ONER, "
        "a filmmaking course platform for Central Asia, and contributing to open source.",
        "Previously I interned at Akyldoo, where I integrated external LLMs into the platform and built the LangGraph orchestration.",
    ],
    "status": "I'm looking for a software engineering internship or entry level role. Let's connect!",
    "location": "Seattle, WA",
    "email": "bkzturaimov@gmail.com",
    "github": "https://github.com/bekzat-uraimov",
    "linkedin": "https://www.linkedin.com/in/bekzat-uraimov/",
    "leetcode": "https://leetcode.com/u/bekzat_uraimov/",
    "resume": "/static/Bekzat_Uraimov_Resume.pdf",
}

# Shown under the lede in the hero.
HERO_CHIPS = [
    "Seattle, WA. Authorized to work in the US, no sponsorship required",
    "Python, C++, Java, FastAPI, PostgreSQL, Docker",
]

# Filter pills above the project grid. The key matches a project's `filter`.
PROJECT_TABS = [
    ("all", "All"),
    ("backend", "Backend"),
    ("ai", "AI"),
]

# Projects shown on the site. Do not load from GitHub API.
# `art` is a drawing in templates/art, made by tools/draw_art.py. `steps` are the
# captions of its animation, so their count has to match the steps in the drawing.
# `highlights` match the resume word for word, except ThinkCoder. They are printed as HTML, so <b> works.
PROJECTS = [
    {
        "title": "ONER",
        "category": "Backend Engineer, May 2026 to present",
        "description": (
            "An online filmmaking course platform for Central Asia, in closed testing with 10 users. "
            "I built the backend: payments, course access and video protection."
        ),
        "technologies": [
            "FastAPI", "PostgreSQL", "Docker",
            "Cloudflare R2", "Kinescope", "FreedomPay",
        ],
        "highlights": [
            "Built the FastAPI and PostgreSQL backend of an online filmmaking course platform for Central Asia, shipping <b>41</b> API endpoints covered by <b>363</b> automated tests in CI (in closed testing with 10 users)",
            "Engineered an idempotent payment webhook that verifies the signature, amount and duplicates before granting a course, blocking double charges and forged payments across <b>66</b> payment and refund tests",
            "Debugged a PostgreSQL race condition where two concurrent requests could grant the same course twice, and eliminated it with a unique constraint",
            "Secured paid content by enforcing JWT login and ownership checks on every lesson, video and file request, issuing short-lived DRM video tokens and file links that expire in <b>60 seconds</b>",
        ],
        "github": "https://github.com/bekzat-uraimov/oner-platform",
        "demo": "https://oner-web-eta.vercel.app",
        "filter": "backend",
        "art": "oner",
        "steps": [
            ("The student presses buy", "POST /checkout saves a pending purchase. A second click returns the same order, not a second charge."),
            ("The student pays", "The payment itself happens on FreedomPay."),
            ("The webhook is checked", "Signature, amount and duplicates. FreedomPay can send the same webhook again and nothing changes."),
            ("Access is granted, exactly once", "The entitlement is written to PostgreSQL one time."),
            ("The owner gets a video token", "It is a short-lived DRM token, and only course owners get one."),
            ("Every play is checked", "Kinescope asks the API on every play, so a lesson opens only for its owner."),
        ],
        "badge": "Closed testing",
    },
    {
        "title": "Fault-Tolerant LLM Inference Service",
        "category": "llm-failover, October 2026",
        "description": (
            "When an LLM server crashes, the answer it was writing is lost and the user has to start over. "
            "Here another worker finishes it. The workload is a tiny LLM, built on top of llama2.c."
        ),
        "technologies": ["C++", "Python", "TCP"],
        "highlights": [
            "Built an inference service in C++ and Python where a second worker finishes a killed worker's answer byte for byte, verified with SHA-256 checks in CI on Linux and macOS",
            "Reduced recovery state about <b>3,500x</b> (a 1 KB token log vs a 3.5 MB KV cache) by replaying logged tokens and the sampler's random state instead of copying the cache",
            "Designed a TCP protocol with heartbeats and epoch numbers that detects a frozen worker in about <b>600 ms</b> and drops stale messages from workers that come back late",
            "Measured <b>1.9x</b> throughput with 2 workers (281 vs 148 tokens/sec) and a <b>422 ms</b> pause after a crash",
        ],
        "github": "https://github.com/bekzat-uraimov/llm-failover",
        "demo": None,
        "filter": "backend ai",
        "art": "failover",
        "steps": [
            ("A prompt comes in", "The client sends a prompt and seed 42 to the router."),
            ("Worker A streams the answer", "The router logs each token first, then the client sees it."),
            ("Worker A is killed", "It dies mid sentence, and its KV cache is gone with it."),
            ("The router replays its log", "Worker B gets the tokens and the RNG state, about 1 KB, and rebuilds the cache."),
            ("Worker B continues", "Same story, from token 7."),
            ("Same bytes as no crash", "The SHA-256 matches a run where nothing failed."),
        ],
    },
    {
        "title": "ThinkCoder",
        "category": "AI Engineer Intern at Akyldoo, March to May 2026",
        "description": (
            "The AI coding assistant inside Akyldoo's coding practice platform. "
            "I built the pipeline that writes the code, checks it, and retries when the check fails."
        ),
        "technologies": ["Python", "LangGraph", "LiteLLM", "Ollama"],
        "highlights": [
            "Engineered the Python orchestration layer of ThinkCoder in LangGraph, reducing estimated model API spend by about <b>40%</b>",
            "Built two model layers through LiteLLM: a free local model (Qwen2.5-Coder on Ollama) answers first, and a paid cloud model runs only when that answer fails",
            "Added a validation step that catches broken syntax, cut-off output and code that doesn't match the request, then retries on the stronger model",
            "Kept one session per problem with its full history, so a follow-up message builds on the code before it",
        ],
        "links": [
            ("Akyldoo", "https://akyldoo.ai"),
        ],
        "github": None,
        "demo": None,
        "filter": "ai",
        "art": "thinkcoder",
        "steps": [
            ("A request comes in", "Each problem has its own LangGraph session, so the history comes along."),
            ("The local model writes first", "LiteLLM calls Qwen2.5-Coder on Ollama, which is free."),
            ("The code gets checked", "Syntax, cut-off output, and whether it matches the request. A pass goes straight to save. This one fails."),
            ("Retry on a stronger model", "LiteLLM sends the same history to Gemini, so only failed answers need the paid model."),
            ("The answer is saved", "It joins the session, and the next message builds on it."),
        ],
    },
    {
        "title": "Heart Disease Models",
        "category": "Machine learning model comparison, Python",
        "description": (
            "A machine learning study on 297 patients. I trained Logistic Regression and XGBoost to predict heart disease, "
            "then checked what L2 regularization does to accuracy and to the model's coefficients."
        ),
        "technologies": ["Python", "scikit-learn", "XGBoost", "pandas", "matplotlib"],
        "highlights": [
            "Got the best test accuracy, <b>90.0%</b>, from Logistic Regression with stronger L2 regularization (C=0.1). It scored lower on training data than the default model and higher on new patients",
            "Caught XGBoost overfitting. It scored <b>100%</b> on training data but only <b>85.0%</b> on the 60 test patients, the worst of the three",
            "Fit the scaler on the training split only, so nothing from the test patients leaked into training",
            "Wrote down the limits. C was picked with the test set and 60 patients is a small sample, so the next step is cross-validation",
        ],
        "github": "https://github.com/bekzat-uraimov/heart-disease-classification-model-comparison",
        "demo": None,
        "filter": "ai",
        "art": "heart",
        "steps": [
            ("60 patients held out", "The models train on the other 237 and never see these."),
            ("Logistic Regression, C=1", "52 of 60 right. Train and test accuracy are close."),
            ("Stronger L2, C=0.1", "54 of 60 right, 2 more than the default model."),
            ("XGBoost", "51 of 60 right, after scoring 100% on its training data."),
            ("Less fit, better on new patients", "The model that scored lower on training data did best on test."),
        ],
        "badge": "ML study",
    },
]

# Awards shown on the site
AWARDS = [
    {
        "art": "duck",
        "event": "QuackHacks 2025, University of Oregon",
        "award": "Polymarket Track, winner",
        "note": "Poly Predictor Kit. Led a team of 6 to build a Chrome extension that uses Gemini to sum up any Polymarket event and its risks, and rates its comments as emotional or rational. I built the comment collector that feeds our model.",
        "links": [
            ("Devpost", "https://devpost.com/software/poly-predictor-kit"),
            ("Code", "https://github.com/bekzat-uraimov/Poly_Predictor_Kit"),
        ],
    },
    {
        "art": "novel",
        "event": "CodeDay Fall 2025, Seattle",
        "award": "Best Use of AI, winner",
        "note": "AI Visual Novel Creator. With my team of 6, built a game that turns one prompt into a playable visual novel, using Gemini. I built the Ren'Py game loop.",
        "links": [
            ("CodeDay showcase", "https://showcase.codeday.org/project/cmhgqspw91903j5my04z26yk6"),
            ("Code", "https://github.com/bekzat-uraimov/AI_Visual_Novel_Creator"),
        ],
    },
]

TIMELINE = [
    {"when": "Now", "title": "ONER, Backend Engineer", "detail": "Course platform backend, since May 2026"},
    {"when": "2026", "title": "Akyldoo, AI Engineer Intern", "detail": "LangGraph pipeline for ThinkCoder, March to May 2026"},
    {"when": "In progress", "title": "Bellevue College", "detail": "BS in Computer Science, expected June 2028. Data Structures (C++), Object-Oriented Programming (Java), Python for Data Science, Programming Languages, Computer Architecture I, Cloud Computing"},
    {"when": "2025 to 2026", "title": "Cascadia College", "detail": "Associate degree (DTA), GPA 3.51"},
    {"when": "2021 to 2023", "title": "Antares and Mostcreative Agency, Video Editor and Colorist", "detail": "Led shoots with crews of 6 to 9 people and planned each commercial with the client, from idea to final color grade. Trained junior editors and delivered client projects on deadline through feedback and revision rounds"},
]

SKILLS = [
    ("Languages", "Python, C++, Java, SQL"),
    ("Backend", "FastAPI, Flask, PostgreSQL, SQLModel, Alembic, REST APIs, JWT auth, pytest"),
    ("AI/ML", "LiteLLM, Ollama, scikit-learn, XGBoost, pandas"),
    ("Tools", "Docker, GitHub Actions, Git, TCP sockets, Cloudflare R2"),
]

CONTACT_BLURB = "Email is the best way to reach me."

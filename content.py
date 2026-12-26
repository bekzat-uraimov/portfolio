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
        "Hi! I'm Bek, a CS student at Bellevue College. I build backends in Python and systems in C++.",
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
# A still drawing has a `caption` instead.
# `highlights` are two bullets from the resume, ThinkCoder has its own. They are printed as HTML, so <b> works.
PROJECTS = [
    {
        "title": "Fault-Tolerant LLM Inference Service",
        "category": "llm-failover, October 2026",
        "description": (
            "When an LLM server crashes, the answer it was writing is lost and the user has to start over. "
            "Here another worker finishes it. The workload is a tiny LLM, built on top of llama2.c."
        ),
        "technologies": ["C++", "Python", "TCP"],
        "highlights": [
            "Reduced recovery state about <b>3,500x</b> (a 1 KB token log vs a 3.5 MB KV cache) by replaying logged tokens and the sampler's random state instead of copying the cache",
            "Designed a TCP protocol with heartbeats and epoch numbers that detects a frozen worker in about <b>600 ms</b> and drops stale messages from workers that come back late",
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
        "title": "ONER",
        "category": "Software Engineer, May to December 2026",
        "description": (
            "An online filmmaking course platform for Central Asia, tested with 10 users in a closed beta. "
            "I built the backend: 41 API endpoints covered by 363 automated tests."
        ),
        "technologies": [
            "FastAPI", "PostgreSQL", "Docker",
            "Cloudflare R2", "Kinescope", "FreedomPay",
        ],
        "highlights": [
            "Engineered an idempotent payment webhook that verifies the signature, amount and duplicates before granting a course, blocking double charges and forged payments across <b>66</b> payment and refund tests",
            "Debugged a PostgreSQL race condition where two concurrent requests could grant the same course twice, and eliminated it with a unique constraint",
        ],
        "github": "https://github.com/bekzat-uraimov/oner-platform",
        "demo": None,
        "filter": "backend",
        "art": "oner",
        "caption": "Every payment and every video play goes through the same API. A repeated click or webhook changes nothing.",
    },
    {
        "title": "Text-to-SQL Fine-Tuning",
        "category": "text-to-sql-lora, December 2026",
        "description": (
            "Ask a database a question in plain English and get the answer back as rows. "
            "I fine-tuned a small open model to write the SQL."
        ),
        "technologies": ["Python", "PyTorch", "Hugging Face", "SQLite"],
        "highlights": [
            "Fine-tuned Qwen2.5-Coder (0.5B) with LoRA and added one retry on errors, raising correct answers from <b>50.0%</b> to <b>60.3%</b> on <b>40</b> databases it had never seen",
            "Compared prompts, fine-tuning and retries on a separate validation set, then scored the <b>2,147</b> test questions only once, by running each query and checking the rows it returns",
        ],
        "github": "https://github.com/bekzat-uraimov/text-to-sql-lora",
        "demo": None,
        "filter": "ai",
        "art": "text2sql",
        "caption": "If the query crashes, the model sees the error and tries once more. The bars show correct answers on 2,147 test questions.",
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
            "Added a validation step that catches broken syntax, cut-off output and code that doesn't match the request, then retries on the stronger model",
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
]

# Smaller cards under the projects. `art` here is a still drawing.
SMALL_PROJECTS = [
    {
        "title": "Heart Disease Models",
        "category": "Machine learning study",
        "note": "Compared Logistic Regression and XGBoost on 297 patients and caught XGBoost overfitting: 100% on its training data, 85% on the 60 patients it had never seen. Next step is cross-validation, because 60 is a small test set.",
        "filter": "ai",
        "art": "heart",
        "links": [
            ("Source", "https://github.com/bekzat-uraimov/heart-disease-classification-model-comparison"),
        ],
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
    {"when": "Now", "title": "Bellevue College, BS in Computer Science", "detail": "GPA 3.65, expected June 2028. Data Structures (C++), Object-Oriented Programming (Java), Python for Data Science, Programming Languages, Computer Architecture I, Cloud Computing"},
    {"when": "May to December 2026", "title": "ONER, Software Engineer", "detail": "Backend of a filmmaking course platform"},
    {"when": "March to May 2026", "title": "Akyldoo, AI Engineer Intern", "detail": "LangGraph pipeline for ThinkCoder"},
    {"when": "2021 to 2023", "title": "Antares and Mostcreative Agency, Video Editor and Colorist", "detail": "Led shoots with crews of 6 to 9 people and planned each commercial with the client, from idea to final color grade. Trained junior editors and delivered client projects on deadline through feedback and revision rounds"},
]

SKILLS = [
    ("Languages", "Python, C++, Java, SQL"),
    ("Backend", "FastAPI, Flask, PostgreSQL, SQLModel, Alembic, REST APIs, JWT auth, pytest"),
    ("AI/ML", "PyTorch, Hugging Face, LiteLLM, Ollama, scikit-learn, pandas"),
    ("Tools", "Docker, GitHub Actions, Git, TCP sockets, Cloudflare R2"),
]

CONTACT_BLURB = "Email is the best way to reach me."

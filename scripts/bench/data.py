"""Everything the profile says, in one place.

To change the page, edit this file and run `python3 scripts/build.py`.

Where the words come from:
- Lines marked CV come from my résumé (client work, so there is no public
  page to check them against).
- Every number about a public project is listed in CLAIMS further down, with
  the repository whose README states it. `scripts/verify.py` reads those
  READMEs and checks that each number is still there.
"""
from __future__ import annotations

LOGIN = "AbhimanyuBhagwati"
GH = f"https://github.com/{LOGIN}"

LINKS = {
    "portfolio": "https://abhimanyubhagwati.github.io/",
    "linkedin": "https://www.linkedin.com/in/abhimanyubhagwati/",
    "email": "mailto:abhiwati97@gmail.com",
    "repos": f"{GH}?tab=repositories",
}

# -- the main console ------------------------------------------------------------

NAME = ["Abhimanyu", "Bhagwati"]
HERO_TITLE = "Abhimanyu Bhagwati, applied AI engineer"
HERO_DESC = (
    "Abhimanyu Bhagwati. Applied AI engineer in the Washington, DC area, open to roles. "
    "I build multi-agent LLM systems for enterprise clients, and the evals that show they work. "
    "Field results from client work: pipeline stages 17 times faster after a rewrite in Rust, "
    "93% answer accuracy on a client RAG agent, 35% fewer hallucinated table names from a SQL agent, "
    "and 60% lower ReAct token use. A patch bay shows the path of one request: a query goes to a "
    "router, which sends it by intent to a SQL agent, a RAG agent or a tool-calling agent; "
    "the result passes through evals to the answer."
)

# CV: "shipping LLM agents into enterprise production ... multi-agent orchestration, RAG,
# Text-to-SQL, fine-tuning, and the evaluation that shows it works."
STATEMENT_WIDE = ["I build multi-agent LLM systems for enterprise clients,",
                  "and the evals that show they work."]
STATEMENT_NARROW = ["I build multi-agent LLM systems",
                    "for enterprise clients, and the",
                    "evals that show they work."]

# CV summary, CV projects, CV education.
STATUS_LINES = [
    "4 YEARS IN SOFTWARE \u00b7 THE LAST 2+ SHIPPING LLM AGENTS",
    "3 AGENT TOOLS ON PYPI \u00b7 EASYLOOPS \u00b7 TRACEFORGE \u00b7 ORBIT-CLI",
    "M.ENG. COMPUTER SCIENCE AND APPLICATIONS \u00b7 VIRGINIA TECH \u00b7 2025",
]

# CV, 22nd Century Technologies. value is drawn in seven-segment digits.
FIELD_RESULTS = [
    {"value": "17", "unit": "x", "hue": "amber", "caption": "faster in Rust (PyO3)",
     "sub": "pipeline stages, same load", "caption_n": "faster in Rust (PyO3)"},
    {"value": "93", "unit": "%", "hue": "amber", "caption": "RAG answer accuracy",
     "sub": "client's ground-truth set", "caption_n": "RAG answer accuracy"},
    {"value": "-35", "unit": "%", "hue": "amber", "caption": "hallucinated table names",
     "sub": "SQL agent, schema via MCP", "caption_n": "hallucinated tables"},
    {"value": "-60", "unit": "%", "hue": "amber", "caption": "ReAct token use",
     "sub": "compact JSON action schema", "caption_n": "ReAct token use"},
]

# The plate at the foot of the page.
FOOTER_LINES = [
    "Every panel is an SVG drawn by scripts/build.py from one content file. No trackers, no outside images.",
    "Figures about my projects are quoted from their READMEs and re-checked every day by scripts/verify.py.",
]

# The three routes the patch bay plays, four seconds each.
ROUTES = [
    {"lcd": "TEXT-TO-SQL", "hue": "amber"},
    {"lcd": "RAG", "hue": "blue"},
    {"lcd": "TOOLS (MCP)", "hue": "green"},
]

# Patch bay, wide layout. x positions are inside the bay. `lamp` lists the
# seconds at which light arrives at a station.
STATIONS_WIDE = [
    {"key": "q", "name": "Query", "sub": "plain English", "cx": 46, "jacks": [46], "hue": "orange", "lamp": [0.0, 4.0, 8.0]},
    {"key": "r", "name": "Router", "sub": "by intent, LangGraph", "cx": 194, "jacks": [150, 190, 214, 238], "hue": "orange", "lamp": [1.0, 5.0, 9.0]},
    {"key": "s", "name": "SQL agent", "sub": "schema via MCP", "cx": 330, "jacks": [318, 342], "hue": "amber", "lamp": [2.2]},
    {"key": "g", "name": "RAG agent", "sub": "hybrid + rerank", "cx": 438, "jacks": [426, 450], "hue": "blue", "lamp": [6.2]},
    {"key": "t", "name": "Tools", "sub": "ReAct, MCP", "cx": 546, "jacks": [534, 558], "hue": "green", "lamp": [10.2]},
    {"key": "e", "name": "Evals", "sub": "RAGAS, trace replay", "cx": 678, "jacks": [634, 658, 682, 722], "hue": "violet", "lamp": [3.4, 7.4, 11.4]},
    {"key": "a", "name": "Answer", "sub": "human review", "cx": 770, "jacks": [770], "hue": "white", "lamp": [3.95, 7.95, 11.95]},
]
CABLES_WIDE = [
    {"cls": "p1", "a": 46, "b": 150, "hue": "orange", "sag": 30, "period": 4, "windows": [(0.0, 1.0)]},
    {"cls": "p2", "a": 190, "b": 318, "hue": "amber", "sag": 42, "period": 12, "windows": [(1.0, 2.2)]},
    {"cls": "p3", "a": 214, "b": 426, "hue": "blue", "sag": 62, "period": 12, "windows": [(5.0, 6.2)]},
    {"cls": "p4", "a": 238, "b": 534, "hue": "green", "sag": 88, "period": 12, "windows": [(9.0, 10.2)]},
    {"cls": "p5", "a": 342, "b": 634, "hue": "amber", "sag": 72, "period": 12, "windows": [(2.2, 3.4)]},
    {"cls": "p6", "a": 450, "b": 658, "hue": "blue", "sag": 52, "period": 12, "windows": [(6.2, 7.4)]},
    {"cls": "p7", "a": 558, "b": 682, "hue": "green", "sag": 36, "period": 12, "windows": [(10.2, 11.4)]},
    {"cls": "p8", "a": 722, "b": 770, "hue": "violet", "sag": 24, "period": 4, "windows": [(3.4, 3.95)]},
]

# Patch bay, narrow layout: three rows; labels sit left of their sockets.
STATIONS_NARROW = [
    {"row": 0, "name": "Query", "label_end": 64, "jacks": [78]},
    {"row": 0, "name": "Router", "label_end": 182, "jacks": [196, 236, 260, 284]},
    {"row": 1, "name": "SQL", "label_end": 40, "jacks": [54, 78]},
    {"row": 1, "name": "RAG", "label_end": 146, "jacks": [160, 184]},
    {"row": 1, "name": "Tools", "label_end": 262, "jacks": [276, 300]},
    {"row": 2, "name": "Evals", "label_end": 56, "jacks": [70, 94, 118, 158]},
    {"row": 2, "name": "Answer", "label_end": 270, "jacks": [284]},
]
CABLES_NARROW = [
    {"cls": "p1", "a": (78, 0), "b": (196, 0), "hue": "orange", "sag": 30, "period": 4, "windows": [(0.0, 1.0)]},
    {"cls": "p2", "a": (236, 0), "b": (54, 1), "hue": "amber", "sag": 16, "period": 12, "windows": [(1.0, 2.2)]},
    {"cls": "p3", "a": (260, 0), "b": (160, 1), "hue": "blue", "sag": 12, "period": 12, "windows": [(5.0, 6.2)]},
    {"cls": "p4", "a": (284, 0), "b": (276, 1), "hue": "green", "sag": 8, "period": 12, "windows": [(9.0, 10.2)]},
    {"cls": "p5", "a": (78, 1), "b": (70, 2), "hue": "amber", "sag": 8, "period": 12, "windows": [(2.2, 3.4)]},
    {"cls": "p6", "a": (184, 1), "b": (94, 2), "hue": "blue", "sag": 12, "period": 12, "windows": [(6.2, 7.4)]},
    {"cls": "p7", "a": (300, 1), "b": (118, 2), "hue": "green", "sag": 16, "period": 12, "windows": [(10.2, 11.4)]},
    {"cls": "p8", "a": (158, 2), "b": (284, 2), "hue": "violet", "sag": 30, "period": 4, "windows": [(3.4, 3.95)]},
]

# -- link keys ---------------------------------------------------------------------

KEYS = [
    {"key": "portfolio", "label": "Portfolio", "sub": "abhimanyubhagwati.github.io", "hue": "orange", "url": LINKS["portfolio"]},
    {"key": "linkedin", "label": "LinkedIn", "sub": "in/abhimanyubhagwati", "hue": None, "url": LINKS["linkedin"]},
    {"key": "email", "label": "Email", "sub": "abhiwati97@gmail.com", "hue": None, "url": LINKS["email"]},
]

# -- section label plates ------------------------------------------------------------

SECTIONS = {
    "tools": {"n": "01", "title": "Agent tools", "note": "open source, three on PyPI"},
    "rust": {"n": "02", "title": "RAG in Rust", "note": "five projects, one comparison, one course"},
    "builds": {"n": "03", "title": "More builds", "note": "side projects"},
    "experience": {"n": "04", "title": "Experience", "note": "four roles, two degrees"},
    "toolkit": {"n": "05", "title": "Toolkit", "note": "what I work with"},
    "live": {"n": "06", "title": "Live", "note": "refreshed daily by a GitHub Action"},
}

# -- agent tools -----------------------------------------------------------------------
# Versions on PyPI, checked 2026-12-23. scripts/live.py reads the current ones every day.
PYPI = {"easyloops": "0.2.2", "traceforge": "0.2.0", "orbit-cli": "0.1.0"}

TOOLS = {
    # README: "You give it a question before bed. It plans, searches, reads, reflects, loops ..."
    # README: "Every finding's supporting quote is re-read against the document it cites. From one
    # six-hour run - 429 papers, 1,863 findings: exact 1,279 (69%), reformatted 569 (31%), not supported 15 (1%)"
    "deepr": {
        "tag": "DR-1", "kind": "Deep-research agent", "name": "deepr", "repo": "deepr",
        "status": "Local-first", "status_hue": "green",
        "blurb": "Ask a question before bed. It plans, searches, reads and reflects for hours, "
                 "then re-reads every quote against its source.",
        "chips": ["LangGraph", "SQLite", "LanceDB"],
        "audit": {"hours": 6, "papers": 429, "findings": 1863,
                  "parts": [{"name": "exact", "count": 1279, "pct": 69, "hue": "green",
                             "means": "the quote appears verbatim in the source"},
                            {"name": "reformatted", "count": 569, "pct": 31, "hue": "amber",
                             "means": "same numbers and words, rewritten"},
                            {"name": "not supported", "count": 15, "pct": 1, "hue": "red",
                             "means": "listed by name in the report"}]},
        "alt": "deepr, a long-running deep-research agent. Ask a question before bed; it plans, searches, reads "
               "and reflects for hours, then re-reads every quote against the document it cites. One six-hour run: "
               "429 papers, 1,863 findings, of which 1,279 quotes were exact (69%), 569 reformatted (31%) and "
               "15 not supported (1%). Built with LangGraph, SQLite and LanceDB.",
    },
    # README: "The agent harness for whatever open model you have." "Zero dependencies."
    # README table "Measured example (M3 Max, 36 GB)" and the welcome box
    # "plan qwen3:30b-instruct · work qwen3:4b-instruct".
    "easyloops": {
        "tag": "EL-2", "kind": "Agent harness", "name": "easyloops", "repo": "easyloops", "pypi": "easyloops",
        "status_hue": "green",
        "blurb": "The agent harness for whatever open model you have. It measures what your local models "
                 "can do, then routes the work by the scores.",
        "chips": ["Zero dependencies", "Ollama", "OpenAI-compatible"],
        "heads_narrow": {"tools": "tools", "plan JSON": "plan", "code repair": "repair"},   # column heads on a phone
        "bench": {
            "machine": "M3 Max, 36 GB",
            "cols": ["tools", "plan JSON", "code repair"],
            # model, tools, plan JSON, code repair, tokens per second, note
            "rows": [("qwen3:4b-instruct", 1.0, 1.0, 1.0, 151, "5.3s"),
                     ("qwen3:30b-instruct", 1.0, 1.0, 1.0, 128, "7.2s"),
                     ("gemma4", 1.0, 1.0, 1.0, 103, "17.2s"),
                     ("qwen2.5:14b", 1.0, 1.0, 1.0, 54, "26.6s"),
                     ("qwen2.5:7b", 1.0, 1.0, 0.7, 103, "2 attempts"),
                     ("llama3:8b", 0.0, 1.0, 0.0, 94, "no tool support")],
            "plan": "qwen3:30b-instruct", "work": "qwen3:4b-instruct",
        },
        "alt": "easyloops, the agent harness for whatever open model you have, on PyPI, with zero dependencies. "
               "Its bench measures each local model on tool use, plan JSON and code repair, then routes work by "
               "the scores. Measured on an M3 Max: qwen3:4b-instruct scored 1.0 on all three at 151 tokens per "
               "second, and llama3:8b turned out to have no tool support.",
    },
    # README: "A test harness for AI agents that call tools." "183 tests, runs in about a second."
    # "10 built-in expectation types". Mode lines are the README's quick-start commands and its
    # "How it works" diagram.
    "traceforge": {
        "tag": "TF-3", "kind": "Agent test harness", "name": "TraceForge", "repo": "TraceForge", "pypi": "traceforge",
        "status_hue": "green",
        "blurb": "A test harness for AI agents that call tools. Record a run once as a trace, then replay, "
                 "fuzz and shrink it from the recording.",
        "chips": ["183 tests", "10 expectation types", "SHA-256 traces"],
        "modes": [
            {"key": "run", "label": "Run", "cmd": "traceforge run ./scenarios/ --runs 10", "does": "record every step as a trace", "rec": True},
            {"key": "replay", "label": "Replay", "cmd": "traceforge replay <trace-id>", "does": "re-evaluate offline, no model needed"},
            {"key": "fuzz", "label": "Fuzz", "cmd": "traceforge fuzz ./examples/scenarios/", "does": "break tool responses, find fragility"},
            {"key": "minrepro", "label": "MinRepro", "cmd": "traceforge minrepro <failing-trace-id>", "does": "shrink failing trace to minimal case"},
            {"key": "mine", "label": "Mine", "cmd": "traceforge mine calculator_agent -v", "does": "discover behavioral rules from traces"},
            {"key": "attribute", "label": "Attribute", "cmd": "traceforge attribute <failing-trace-id>", "does": "counterfactual analysis of failures"},
        ],
        "alt": "TraceForge, a test harness for AI agents that call tools, on PyPI. It records every agent run as a "
               "content-addressed trace, then works from the recording: replay, fuzz, minimal repro, rule mining and "
               "failure attribution. 10 expectation types, and 183 tests that run in about a second.",
    },
    # README: "173 hand-crafted regex patterns classify every command into four tiers", the tier table,
    # "the LLM never decides what's safe", "300 tests. All passing."
    "orbit": {
        "tag": "OC-4", "kind": "DevOps CLI agent", "name": "orbit-cli", "repo": "orbit-cli", "pypi": "orbit-cli",
        "status_hue": "green",
        "blurb": "A local-first DevOps agent. 173 regex patterns sort every command into four risk tiers, "
                 "so the LLM never decides what is safe.",
        "chips": ["173 patterns", "300 tests", "No LLM in the safety path"],
        "rules": {"how": "Regex only", "order": "Checked nuclear first",
                  "unknown": ("Unrecognized", "Caution")},
        "tiers": [
            {"name": "safe", "hue": "green", "then": "runs silently", "cmd": "git log"},
            {"name": "caution", "hue": "amber", "then": "single confirmation", "cmd": "git push"},
            {"name": "destructive", "hue": "orange", "then": "impact analysis + double confirm", "cmd": "kubectl delete pod"},
            {"name": "nuclear", "hue": "red", "then": 'type "i am sure" + 3s cooldown', "cmd": "rm -rf /"},
        ],
        "alt": "orbit-cli, a local-first DevOps CLI agent, on PyPI. 173 regex patterns sort every command into four "
               "risk tiers: safe runs silently, caution asks once, destructive asks twice after an impact analysis, "
               "and nuclear makes you type 'i am sure' and wait three seconds. The LLM never decides what is safe. "
               "300 tests.",
    },
}
TOOL_ORDER = ["deepr", "easyloops", "traceforge", "orbit"]

# -- RAG in Rust -----------------------------------------------------------------------
# One tile per repository. Every figure is from the Results table of that repository's README.
# rows: (label, value as drawn, unit, value as a number). `good` is the hue of the second bar.
RUST = [
    {"key": "table-aware-chunker", "tag": "RR-1",
     "what": "Cuts annual reports into pieces for AI search without separating a number from its year, unit or footnote.",
     "metric": "table numbers that keep all their context",
     "rows": [("common splitter", "61", "%", 61.0), ("this chunker", "99.9", "%", 99.9)], "scale": 100.0, "good": "green",
     "foot": "55 real company reports. Parse and cut 284 MB: Rust 1.6 s, Python 19.8 s."},
    {"key": "insurance-clause-search", "tag": "RR-2",
     "what": "Finds the right policy clause from everyday words.",
     "metric": "right clause in the top five, everyday words",
     "rows": [("embeddings", "59", "%", 59.0), ("embeddings + this matrix", "75", "%", 75.0)], "scale": 100.0, "good": "green",
     "foot": "One 576 KB matrix, trained in four seconds. Tested on 381 unseen situations."},
    {"key": "permission-aware-vector-search", "tag": "RR-3",
     "what": "Searches a million documents and returns only what the person asking may read.",
     "metric": "correct results found, when the user may read 1%",
     "rows": [("search, then filter", "9", "%", 9.0), ("this index", "99", "%", 99.0)], "scale": 100.0, "good": "green",
     "foot": "0.69 ms median. None of 3.8 million returned results was forbidden."},
    {"key": "resume-ranker-audit", "tag": "RR-4",
     "what": "Does an AI judge whether a person fits a job, or does it only recognize resumes?",
     "metric": "usual score, NDCG@10",
     "rows": [("language model (4B)", "0.69", "", 0.69), ("lookup table, no job ad", "0.74", "", 0.74)], "scale": 1.0, "good": "red",
     "foot": "476 of the 477 test resumes were also in the training data."},
    {"key": "rag-release-gate", "tag": "RR-5",
     "what": "One command that blocks a chatbot update if it makes answers worse.",
     "metric": "nothing changed: blocked by mistake",
     "rows": [("block on any drop", "36", "%", 36.0), ("this gate", "0.8", "%", 0.8)], "scale": 40.0, "good": "green",
     "foot": "Still catches 95% when 10% of the documents go missing. 4,000 simulated releases."},
    {"key": "rust-next-to-python", "tag": "RR-6",
     "what": "The same programs in both languages, checked to give the same answers, then measured.",
     "metric": "visible text of 55 reports (284 MB), one core",
     "rows": [("Python, tuned", "3.7", "s", 3.7), ("Rust", "0.43", "s", 0.43)], "scale": 4.0, "good": "green",
     "foot": "And where Python wins: scanning 1M float vectors, NumPy 15 ms, Rust 23 ms."},
]

# rag-in-rust-course README: "46 videos, about five and a half hours, and a 23-page handbook."
# `reel` is the Kind column of every video in the README's own order, one letter each:
# L 3D lesson, I Ideas, S Story, C Inside the code, R Recap, V Side by side.
COURSE = {
    "repo": "rag-in-rust-course",
    # the status paraphrases the course README: "You need to know nothing about AI."
    "tag": "RR-7", "label": "Video course", "status": "No AI background needed",
    "title": "How AI search works, from zero to the code",
    "facts": [("46", "videos"), ("5.5", "hours"), ("23", "page handbook")],
    "line": "46 videos, about five and a half hours, and a 23-page handbook.",
    "reel": "L IIIII SIICCCCR SIICCCR SIICCR SICR SICCR CII VVVVVVV",
    "topics": ["Start", "The basics", "Chunking", "Embeddings", "Permissions", "Reranking", "Evals", "Together", "Rust and Python"],
    "kinds": [("L", "3D lesson", "orange"), ("S", "Story", "violet"), ("I", "Ideas", "amber"),
              ("C", "Inside the code", "blue"), ("R", "Recap", "green"), ("V", "Side by side", "cyan")],
    "alt": "How AI search works, from zero to the code: a course of 46 videos, about five and a half hours, with a "
           "23-page handbook. 1 3D lesson, 15 on ideas, 5 stories, 13 inside the code, 5 recaps and 7 side by side "
           "with Python, built on five small Rust projects.",
}

# -- more builds -------------------------------------------------------------------------
# value is drawn in seven-segment digits; every figure is from that repository's README.
BUILDS = [
    {"key": "quest-display", "value": "15-35", "unit": "ms", "cap": "Mac screen to headset", "hue": "cyan",
     "what": "Use a Meta Quest 3 as monitors for a Mac, over a USB-C cable. No Wi-Fi, no account."},
    {"key": "modeldex", "value": "06:17", "unit": "UTC", "cap": "daily sync of every card", "hue": "violet",
     "what": "Every AI model from the major labs as a collectible card, with benchmarks and prices."},
    {"key": "jarvis", "value": "16", "unit": "", "cap": "local-model failure modes found and fixed", "hue": "amber",
     "what": "A local-first personal AI assistant for the Mac. It talks, listens, sees, remembers and acts."},
    {"key": "blender-video-skills", "value": "3", "unit": "skills", "cap": "app tour, product film, lesson", "hue": "orange",
     "what": "Claude Code skills that make real videos in Blender from Python scripts."},
    {"key": "swarm-control", "value": "2.0", "unit": "s", "cap": "to notice a dead agent's heartbeat", "hue": "red",
     "what": "Fault-tolerant orchestration for swarms of AI agents, with chaos engineering built in."},
    {"key": "macpad", "value": "3", "unit": "in 1", "cap": "trackpad, keyboard, voice remote", "hue": "blue",
     "what": "Turns an iPhone into a trackpad, keyboard and voice remote for a Mac, over Wi-Fi."},
    {"key": "bitewing", "value": "4", "unit": "B", "cap": "MedGemma 1.5 4B, on your own machine", "hue": "green",
     "what": "On-device clinical AI for dentistry. It reads a dental X-ray and writes the report. Research demo only."},
    {"key": "servicing-agent-demo", "value": "97", "unit": "%", "cap": "Apex code coverage, 71 tests", "hue": "blue",
     "what": "An AI agent for customer servicing on Salesforce Agentforce: one router, eight subagents."},
]

# -- experience (all from my CV) ------------------------------------------------------------

EXPERIENCE = [
    {"key": "eng", "clip": ("22nd Century Technologies", "AI/ML Software Engineer"),
     "role": "AI/ML Software Engineer", "org": "22nd Century Technologies", "place": "McLean, VA",
     "start": (2025, 5), "end": None, "dates": "May 2025 \u2013 Present", "hue": "orange",
     "short": ["Production multi-agent system: a LangGraph orchestrator routes each query to a Text-to-SQL or RAG sub-agent",
               "Hallucinated table names \u221235%",
               "Proposal agent cut manual drafting 40%",
               "Pipeline stages in Rust (PyO3), 17\u00d7 faster"],
     "bullets": [
         "Built and deployed a production multi-agent system with an enterprise client\u2019s CTO and solution architect, from workflow discovery through rollout: a LangGraph orchestrator that routes each query by intent to a Text-to-SQL or RAG sub-agent. It calls Claude and other foundation models through Amazon Bedrock, over S3 documents indexed in OpenSearch.",
         "Cut the SQL agent\u2019s hallucinated table names 35% through context engineering (MCP-based dynamic schema context) and by fine-tuning a 12B model with NVIDIA NeMo on the client\u2019s schemas, within their PII-masking and data-leakage rules.",
         "Delivered a proposal-drafting agent end to end (Gemini 1.5 Pro, Milvus RAG, React/TypeScript/Next.js UI) that cut a client team\u2019s manual drafting effort 40%. When the team feared it would replace them, redesigned it as a human-in-the-loop assistant and phased features in; they now use it daily.",
         "Rewrote pipeline stages in Rust (PyO3) to meet a client throughput SLA: 17x faster than Python on the same workload."]},
    {"key": "intern", "clip": ("22nd Century", "Intern (co-op)"),
     "role": "AI Software Engineer Intern (co-op)", "org": "22nd Century Technologies", "place": "McLean, VA",
     "start": (2024, 8), "end": (2025, 5), "dates": "Aug 2024 \u2013 May 2025", "hue": "amber",
     "short": ["Evaluation framework for a client RAG agent (RAGAS)",
               "Shipped at 93% answer accuracy",
               "ReAct token use \u221260% with a compact JSON schema"],
     "bullets": [
         "Built the evaluation framework for a client RAG agent (RAGAS Faithfulness and Context Precision, the client\u2019s ground-truth set) and shipped the agent at 93% answer accuracy: hybrid BM25 + dense retrieval on Milvus, IBM Granite reranker.",
         "Designed a compact JSON action/observation schema that cut ReAct token use 60% to fit a client cost ceiling, and set up pytest and GitHub Actions CI for the agent services."]},
    {"key": "cci", "clip": ("CCI", "Intern"),
     "role": "Cloud Research Intern", "org": "Commonwealth Cyber Initiative", "place": "Arlington, VA",
     "start": (2024, 4), "end": (2024, 8), "dates": "Apr 2024 \u2013 Aug 2024", "hue": "blue",
     "short": ["Telemetry and REST middleware for 72+ edge devices on a 5G testbed",
               "Sub-100 ms latency, 99.7% data quality"],
     "bullets": [
         "Built Python telemetry and REST middleware for 72+ edge devices on a 5G testbed: sub-100 ms latency, 99.7% data quality."]},
    {"key": "rakuten", "clip": ("Rakuten Symphony", "Software Development Engineer"),
     "role": "Software Development Engineer", "team": "Customer Engineering", "org": "Rakuten Symphony", "place": "Bengaluru, India",
     "start": (2021, 12), "end": (2023, 6), "dates": "Dec 2021 \u2013 Jun 2023", "hue": "violet",
     "short": ["2 telecom-operator integrations",
               "Deployment errors \u221260%, pipeline throughput +40%",
               "Observability over 2M+ daily events"],
     "bullets": [
         "Delivered 2 telecom-operator integrations as part of the customer engineering team: joined operator calls with the team lead and a senior engineer, helped turn requirements into technical scope, then built and integrated the solution.",
         "Cut deployment errors 60% across customer environments with reusable Azure DevOps and Jenkins CI/CD rollout patterns, and contributed Kubernetes performance tuning at customer sites that raised pipeline throughput 40%.",
         "Set up Prometheus and Grafana observability (SLIs, SLOs, alerting) over 2M+ daily events. Rolled back a failed release with the team, traced the cause in logs, fixed it with the customer\u2019s experts, and added monitoring for that failure class."]},
]
EDUCATION = [
    {"key": "vt", "degree": "M.Eng., Computer Science and Applications", "school": "Virginia Tech",
     "start": (2023, 8), "end": (2025, 5), "dates": "Aug 2023 \u2013 May 2025", "hue": "green"},
    {"key": "cu", "degree": "B.Tech., Computer Science and Engineering", "school": "Chandigarh University",
     "start": (2016, 8), "end": (2020, 7), "dates": "Aug 2016 \u2013 Jul 2020", "hue": "green"},
]
NOW = (2026, 12)   # the month the timeline is drawn up to; scripts/build.py moves it forward

# -- toolkit (the Skills section of my CV, word for word) --------------------------------------

TOOLKIT = [
    {"name": "Agents and LLMs", "hue": "orange",
     "items": ["LangGraph", "LangChain", "MCP", "tool calling", "multi-agent orchestration", "context engineering",
               "RAG (hybrid retrieval, reranking)", "Text-to-SQL", "prompt engineering", "fine-tuning (LoRA, NeMo)",
               "Claude", "Gemini", "Claude Code"]},
    {"name": "Evaluation", "hue": "violet",
     "items": ["RAGAS", "ground-truth eval sets", "A/B prompt testing", "agent trace replay",
               "deterministic guardrails", "human-in-the-loop"]},
    {"name": "Languages", "hue": "blue",
     "items": ["Python (asyncio, FastAPI, pytest)", "TypeScript (React, Next.js)", "SQL (PostgreSQL, Snowflake)", "Rust (PyO3)"]},
    {"name": "Cloud", "hue": "green",
     "items": ["AWS (Bedrock, S3, OpenSearch)", "Azure", "vector databases (Milvus, ChromaDB)", "Docker", "Kubernetes", "CI/CD"]},
]

# -- live figures ------------------------------------------------------------------------------

def live() -> dict:
    """What scripts/live.py last fetched (activity, latest pushes, PyPI versions), or {} before its first run."""
    import json
    from pathlib import Path
    p = Path(__file__).resolve().parents[2] / "data" / "live.json"
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def selftest() -> dict:
    """The last result of scripts/verify.py, or {} before its first run."""
    import json
    from pathlib import Path
    p = Path(__file__).resolve().parents[2] / "data" / "selftest.json"
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}

# -- the self-test -------------------------------------------------------------------------------
# Every figure this page shows about a public project, as the exact words of that project's README.
# scripts/verify.py downloads each README once a day and looks for every line below. If one is gone,
# the lamp on the Live panel turns red and the workflow fails, so I hear about it.
CLAIMS = {
    "deepr": [
        "six-hour run", "429 papers", "1,863 findings", "1,279 (69%)", "569 (31%)", "15 (1%)",
    ],
    "easyloops": [
        "The agent harness for whatever open model you have", "Zero dependencies", "M3 Max, 36 GB",
        "| qwen3:4b-instruct | 1.0 | 1.0 | 1.0 (5.3s) | **151** |",
        "| qwen3:30b-instruct | 1.0 | 1.0 | 1.0 (7.2s) | 128 |",
        "| gemma4 | 1.0 | 1.0 | 1.0 (17.2s) | 103 |",
        "| qwen2.5:14b | 1.0 | 1.0 | 1.0 (26.6s) | 54 |",
        "| qwen2.5:7b | 1.0 | 1.0 | 0.7 (2 attempts) | 103 |",
        "| llama3:8b | **0.0 \u2014 no tool support** | 1.0 | 0.0 | 94 |",
        "plan qwen3:30b-instruct \u00b7 work qwen3:4b-instruct",
    ],
    "TraceForge": [
        "A test harness for AI agents that call tools", "183 tests", "10 built-in expectation types", "SHA-256",
        "Everything after `run` works on stored traces",
        "traceforge run ./scenarios/ --runs 10", "traceforge replay <trace-id>", "traceforge fuzz ./examples/scenarios/",
        "traceforge minrepro <failing-trace-id>", "traceforge mine calculator_agent -v",
        "traceforge attribute <failing-trace-id>",
    ],
    "orbit-cli": [
        "173 hand-crafted regex patterns classify every command into four tiers", "300 tests",
        "the LLM never decides what's safe",
        "Patterns are checked in order (nuclear first), first match wins.",
        "Unrecognized commands default to **caution, never safe**.",
        "**regex-only safety system**",
        "| **safe** | Runs silently | `ls`, `cat`, `kubectl get`, `docker ps`, `git log` |",
        "| **caution** | Single confirmation | `git push`,",
        "| **destructive** | Impact analysis + double confirm | `rm`, `kubectl delete pod`,",
        '| **nuclear** | Type "i am sure" + 3s cooldown | `rm -rf /`,',
    ],
    "table-aware-chunker": [
        "| Table numbers that keep all their context (512 tokens) | 61% | **99.9%** |",
        "55 real company reports", "| Parse and cut 284 MB, one core | Python: 19.8 s | **Rust: 1.6 s** |",
    ],
    "insurance-clause-search": [
        "| Embeddings (bge-small) | 90% | 59% |", "| **Embeddings + this matrix** | **94%** | **75%** |",
        "576 KB", "trained in four seconds", "381 situations",
    ],
    "permission-aware-vector-search": [
        "One million Wikipedia passages", "| 1% | 9% | **99%** | 0.69 ms |",
        "None of the 3.8 million returned results was forbidden",
    ],
    "resume-ranker-audit": [
        "| Language model (4B) | 0.69 |", "| **Lookup table, no job ad** | **0.74** |",
        "476 of the 477 test resumes also appear in the training data",
    ],
    "rag-release-gate": [
        "4,000 simulated releases", "| Block on any drop | 36% | 99% |",
        "| **This gate: up to five passes** | **0.8%** (1.6%) | **95%** |",
    ],
    "rust-next-to-python": [
        "| Visible text of 55 reports (284 MB) | 3.7 s tuned, 6.0 s plain | **0.43 s** |",
        "| Scan 1M float vectors | **NumPy: 15 ms** | 23 ms | Python wins |",
    ],
    "rag-in-rust-course": [
        "46 videos, about five and a half hours, and a 23-page handbook", "five small Rust projects",
    ],
    "quest-display": ["Meta Quest 3", "USB-C", "about 15\u201335 ms", "No Wi-Fi, no account"],
    "modeldex": ["as a collectible card", "06:17 UTC"],
    "jarvis": ["16 local-model failure modes found and fixed", "local-first personal AI assistant"],
    "blender-video-skills": ["skills for making real videos in Blender from Python scripts",
                             "blender-app-tour", "blender-product-film", "blender-lesson-video"],
    "swarm-control": ["with chaos engineering built in", "(default **2.0s**)"],
    "macpad": ["trackpad, keyboard and voice remote"],
    "bitewing": ["On-device clinical AI for dentistry", "MedGemma 1.5 4B", "Research and demonstration only"],
    "servicing-agent-demo": ["Salesforce Agentforce", "The 71 tests passed", "code coverage 97%",
                             "one Agent Router and eight subagents"],
}

# backend/config_icap.py

# 💡 (NLI) 語意描述
ICAP_MAPPING = {
    "building on ideas, debating, or asking guiding questions based on student input": "Interactive",
    "generating new explanations, justifying reasoning, or proposing original solutions": "Constructive",
    "quoting rules, summarizing facts, or selecting options without deep explanation": "Active",
    "minimal response, passive listening, or simple acknowledgement": "Passive"
}

ICAP_CANDIDATES = list(ICAP_MAPPING.keys())

# 💡 擴充 high-yield 特徵片語以提高 Rule-Based 命中率
HC_ICAP_KEYWORDS = {
    "Interactive": [
        "what do you think", "how would you", "do you agree", "why do you believe",
        "let's discuss", "what if we", "could you explain why", "build on", "your perspective"
    ],
    "Constructive": [
        "because", "i think the reason", "my proposal is", "we can design",
        "for example", "in my opinion", "to solve this", "i suggest that", "this means that"
    ],
    "Active": [
        "according to", "as mentioned", "the rule says", "summary", "topic:",
        "student level:", "challenger:", "let me repeat", "step 1", "referring to"
    ],
    "Passive": [
        "i see", "okay", "understand", "got it", "no problem",
        "sure", "all right", "fine", "just listening"
    ]
}

ICAP_DUMMY = "off-topic, administrative, or simply chatting"

# 💡 配合 NLI 的 Hypothesis Template
ICAP_ZS_TEMPLATE = "In this simulation where a Teaching Assistant interacts with a challenging student, the TA's behavior is {}."
ICAP_THRESHOLD = 0.35

# 💡 套用方案一 (Directive) 的完整 Prompt
ICAP_LLM_PROMPT = """You are an educational psychology expert. Below is a conversation log between a Teaching Assistant (TA) and an AI simulator acting as a "challenging student."
Task: Classify their cognitive engagement level into the single most appropriate category according to the ICAP framework.

[Category Definitions]
- Interactive: Debating, negotiating, or asking guiding questions that build on the student's input.
- Constructive: Justifying decisions, explaining rationales, or generating new examples.
- Active: Quoting rules, summarizing, or repeating information without deep explanation.
- Passive: Minimal acknowledgement (e.g., "I see") or dismissing the challenge.
- Unidentified: Unrelated topic, casual greeting, or random chatter.

[TA Statement]
{text}

Return ONLY the category name."""
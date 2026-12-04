# backend/config_srl.py

# 💡 (NLI) 語意描述
SRL_MAPPING = {
    "setting learning goals, planning strategies, or analyzing student needs": "Forethought",
    "executing teaching strategies, monitoring real-time interaction, or guiding tasks": "Performance",
    "evaluating response outcomes, reflecting on teaching mistakes, or reviewing feedback": "Reflection"
}

SRL_CANDIDATES = list(SRL_MAPPING.keys())

HC_SRL_KEYWORDS = {
    "Forethought": [
        "plan to", "my goal", "first i will", "prepare for", "outline",
        "strategy is", "before starting", "i want to achieve"
    ],
    "Performance": [
        "let's do", "try this", "execute", "apply the", "now we can",
        "here is how", "follow these steps", "implement"
    ],
    "Reflection": [
        "i realized", "my mistake", "improve next time", "feedback shows",
        "looking back", "evaluating the result", "worked well", "could be better"
    ]
}

SRL_DUMMY = "making a general comment, asking an administrative question, or showing unclear behavior"

# 💡 配合 NLI 的 Hypothesis Template
SRL_ZS_TEMPLATE = "In this dialogue about learning professional teaching in higher education, the student's behavior represents {}."
SRL_THRESHOLD = 0.25

# 💡 套用方案一 (Directive) 的完整 Prompt
SRL_LLM_PROMPT = """You are a behavioral analysis expert. Below is a conversation log between a Teaching Assistant (TA) and an AI simulator acting as a "challenging student."
Task: Classify the TA's statement into the single most appropriate phase according to the Self-Regulated Learning (SRL) framework.

[Category Definitions]
- Forethought: Analyzing student intent, setting goals, or planning response strategies.
- Performance: Executing guiding strategies, self-monitoring, or adjusting communication in real-time.
- Reflection: Evaluating response effectiveness, reflecting on personal strengths/weaknesses, or summarizing the experience.
- Unidentified: Unrelated topic, casual greeting, or random chatter.

[TA Statement]
{text}

Return ONLY the category name."""
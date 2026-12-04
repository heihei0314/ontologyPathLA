# backend/config_course.py

# ==========================================
# 1. NLI 語意描述對照表 (供 Zero-Shot 分類器使用)
# ==========================================
# 💡 Hardcode MAPPING (排除 Others 以便交由 Dummy 處理)
CONCEPT_MAPPING = {
    "lesson planning, outcome-based learning, constructive alignment, intended learning outcomes, Bloom's Taxonomy, and the ABCD method, 5E model, Bookend model": "Lesson Planning",
    "active learning, learner-centered environment, facilitation skills, and strategies to handle classroom challenges": "Active Learning",
    "presentation skills, making good visual aids, Mayer's principles, and using educational technology tools": "Presentation and Facilitation",
    "rubrics, formative and summative assessments, inter-rater reliability, grading practices, and the RISE feedback model": "Constructive and Actionable Feedback",
    "General inquiry, course schedule, instructor information, grading policy, or administration": "Course Admin & Policy"
}
CONCEPT_CANDIDATES = list(CONCEPT_MAPPING.keys())

# 💡 Hardcode MAPPING (取用純文字標籤)
TAXONOMY_MAPPING = {
    "designing, planning, producing, creating new content, or generating ideas": "Creating",
    "judging, critiquing, evaluating, or assessing based on criteria and rubrics": "Evaluating",
    "comparing, analyzing, differentiating, or determining how parts relate to one another": "Analyzing",
    "simulating, applying, implementing, executing, or practicing a skill in a given situation": "Applying",
    "explaining, discussing, summarizing, classifying, or constructing meaning": "Understanding",
    "recalling facts, listing, defining, identifying, or recognizing basic information": "Remembering"
}
TAXONOMY_CANDIDATES = list(TAXONOMY_MAPPING.keys())

# ==========================================
# 2. Rule-Based 關鍵字對照表 (供規則分類器使用)
# ==========================================
HC_CONCEPT_KEYWORDS = {
    "Lesson Planning": ["lesson planning", "outcome-based learning", "constructive alignment", "intended learning outcomes", "bloom's taxonomy", "the abcd method", "5e model", "bookend model"],
    "Active Learning": ["active learning", "learner-centered environment", "facilitation skills", "strategies to handle classroom challenges"],
    "Presentation and Facilitation": ["presentation skills", "making good visual aids", "mayer's principles", "using educational technology tools"],
    "Constructive and Actionable Feedback": ["rubrics", "formative and summative assessments", "inter-rater reliability", "grading practices", "the rise feedback model"],
    "Course Admin & Policy": ["general inquiry", "course schedule", "instructor information", "grading policy", "administration"]
}

HC_TAXONOMY_KEYWORDS = {
    "Creating": ["designing", "planning", "producing", "creating new content", "generating ideas"],
    "Evaluating": ["judging", "critiquing", "evaluating", "assessing based on criteria and rubrics"],
    "Analyzing": ["comparing", "analyzing", "differentiating", "determining how parts relate to one another"],
    "Applying": ["simulating", "applying", "implementing", "executing", "practicing a skill in a given situation"],
    "Understanding": ["explaining", "discussing", "summarizing", "classifying", "constructing meaning"],
    "Remembering": ["recalling facts", "listing", "defining", "identifying", "recognizing basic information"]
}

# ==========================================
# 4. 模型推論參數與樣板 (Dummy, Prompts, Thresholds)
# ==========================================
CONCEPT_DUMMY = "unrelated topic, casual greeting, or random chatter"
CONCEPT_ZS_TEMPLATE = "In this dialogue about learning professional teaching in higher education, the student's behavior represents {}."
CONCEPT_LLM_PROMPT = """Identify the course concept for: {text}.
Options: Lesson Planning, Active Learning, Presentation and Facilitation, Constructive and Actionable Feedback, Course Admin & Policy, Others.
Return ONLY the exact category name."""
CONCEPT_THRESHOLD = 0.20

TAXONOMY_DUMMY = "unrelated topic, casual greeting, or random chatter"
TAXONOMY_ZS_TEMPLATE = "The student is {} in this paragraph about professional teaching and learning in higher education."
TAXONOMY_LLM_PROMPT = """Identify the Bloom's taxonomy level for: {text}. 
Options: Remembering, Understanding, Applying, Analyzing, Evaluating, Creating, Unidentified.
Return ONLY the exact category name."""
TAXONOMY_THRESHOLD = 0.20
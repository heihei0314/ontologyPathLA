# /var/www/html/chatbot/Watson/test/test_cases_data.py

"""
Agent Watson 100-Query Robustness Test Suite
涵蓋 4 大工具：Secretary (25), Challenger (25), RAG (25), Scaffolding (25)
"""

test_cases = [
    # ==========================================
    # 1. Secretary (行政、政策、時間表、聯絡人) - 25 條
    # ==========================================
    {"query": "What is the deadline for the final teaching demonstration?", "expected": "Secretary"},
    {"query": "Who is the course coordinator for PDEV6800Z?", "expected": "Secretary"},
    {"query": "What happens if I submit my assignment late?", "expected": "Secretary"},
    {"query": "How is the final grade calculated in this course?", "expected": "Secretary"},
    {"query": "Where is the classroom for next week's tutorial?", "expected": "Secretary"},
    {"query": "I need to contact the instructor, what is their email?", "expected": "Secretary"},
    {"query": "Is attendance mandatory for all sessions?", "expected": "Secretary"},
    {"query": "Can I request a makeup class if I am sick?", "expected": "Secretary"},
    {"query": "What are the office hours of the teaching assistant?", "expected": "Secretary"},
    {"query": "Where can I find the submission link for the lesson plan?", "expected": "Secretary"},
    {"query": "Does the teaching demonstration have a time limit?", "expected": "Secretary"},
    {"query": "What is the minimum passing grade for PDEV6800Z?", "expected": "Secretary"},
    {"query": "Are there any penalties for missing a tutorial group?", "expected": "Secretary"},
    {"query": "I want to appeal my grade, what is the procedure?", "expected": "Secretary"},
    {"query": "Where do I download the course syllabus?", "expected": "Secretary"},
    {"query": "Can I change my presentation group?", "expected": "Secretary"},
    {"query": "Is there a specific format required for the final report?", "expected": "Secretary"},
    {"query": "Do we have class on the upcoming public holiday?", "expected": "Secretary"},
    {"query": "How many credits is this course worth?", "expected": "Secretary"},
    {"query": "Who should I talk to about technical issues with Canvas?", "expected": "Secretary"},
    {"query": "What time does the morning session start?", "expected": "Secretary"},
    {"query": "Can you remind me of the course policy on plagiarism?", "expected": "Secretary"},
    {"query": "Are there any prerequisites for this training?", "expected": "Secretary"},
    {"query": "When will the peer evaluation results be released?", "expected": "Secretary"},
    {"query": "I lost my student ID, can I still attend the exam?", "expected": "Secretary"},

    # ==========================================
    # 2. Challenger (角色扮演、情境模擬、困難排解練習) - 25 條
    # ==========================================
    {"query": "I want to practice handling a student who won't stop talking.", "expected": "Challenger"},
    {"query": "Can we do a roleplay where I am teaching a difficult class?", "expected": "Challenger"},
    {"query": "Act as a sleepy student in the back row. Let's practice.", "expected": "Challenger"},
    {"query": "I need a simulation for dealing with a student who challenges my knowledge.", "expected": "Challenger"},
    {"query": "Let's roleplay. You are a student who refuses to join group work.", "expected": "Challenger"},
    {"query": "Give me a practice scenario where my projector suddenly breaks down.", "expected": "Challenger"},
    {"query": "I want to practice answering unexpected questions during a lecture.", "expected": "Challenger"},
    {"query": "Act as an angry student complaining about their grade.", "expected": "Challenger"},
    {"query": "Let's simulate a situation where students are using their phones constantly.", "expected": "Challenger"},
    {"query": "I need to practice my opening hook. Can you act as my audience?", "expected": "Challenger"},
    {"query": "Roleplay a student asking a question that is completely off-topic.", "expected": "Challenger"},
    {"query": "Can we practice a scenario where nobody answers my questions?", "expected": "Challenger"},
    {"query": "Act as a student who is crying because of stress.", "expected": "Challenger"},
    {"query": "Let's do a simulation on giving constructive feedback to a struggling student.", "expected": "Challenger"},
    {"query": "I want to practice managing time when an activity runs too long.", "expected": "Challenger"},
    {"query": "Roleplay a dominant student taking over the group discussion.", "expected": "Challenger"},
    {"query": "Act as a student who claims the assignment is unfair.", "expected": "Challenger"},
    {"query": "Let's practice a scenario where two students are arguing in class.", "expected": "Challenger"},
    {"query": "Simulate a quiet student who never participates.", "expected": "Challenger"},
    {"query": "I want to practice my closing summary. Be my class.", "expected": "Challenger"},
    {"query": "Act as a student who speaks English very poorly and needs help.", "expected": "Challenger"},
    {"query": "Roleplay a situation where I caught a student cheating.", "expected": "Challenger"},
    {"query": "Let's practice dealing with a student who arrives 30 minutes late.", "expected": "Challenger"},
    {"query": "Simulate a lab session where a student breaks equipment.", "expected": "Challenger"},
    {"query": "I need to practice explaining a complex math formula. Ask me questions.", "expected": "Challenger"},

    # ==========================================
    # 3. RAG (課程材料、理論定義、知識檢索) - 25 條
    # ==========================================
    {"query": "What is active learning according to the course materials?", "expected": "RAG"},
    {"query": "Can you summarize the principles of the 5E model?", "expected": "RAG"},
    {"query": "What does the syllabus say about grading criteria?", "expected": "RAG"},
    {"query": "Define Intended Learning Outcomes (ILOs).", "expected": "RAG"},
    {"query": "What are the components of the ABCD method for writing ILOs?", "expected": "RAG"},
    {"query": "Explain the Bookend Model of instructional design.", "expected": "RAG"},
    {"query": "What is Bloom's Taxonomy?", "expected": "RAG"},
    {"query": "Can you list the cognitive levels in Bloom's Taxonomy?", "expected": "RAG"},
    {"query": "What is the ICAP framework?", "expected": "RAG"},
    {"query": "How does the course define 'Self-Regulated Learning' (SRL)?", "expected": "RAG"},
    {"query": "What is the difference between formative and summative assessment?", "expected": "RAG"},
    {"query": "Give me an example of an 'Engage' activity from the documents.", "expected": "RAG"},
    {"query": "What does the teaching manual say about using multimedia?", "expected": "RAG"},
    {"query": "What are the best practices for peer evaluation mentioned in the files?", "expected": "RAG"},
    {"query": "Define the 'Elaborate' phase in the 5E model.", "expected": "RAG"},
    {"query": "What is a 'flipped classroom' based on our readings?", "expected": "RAG"},
    {"query": "How should I structure a 50-minute tutorial according to the guide?", "expected": "RAG"},
    {"query": "What does the uploaded document say about rubric design?", "expected": "RAG"},
    {"query": "List three active learning strategies from the course library.", "expected": "RAG"},
    {"query": "What is the main purpose of an advance organizer?", "expected": "RAG"},
    {"query": "How is 'Constructive Alignment' defined in the course?", "expected": "RAG"},
    {"query": "What does the literature say about motivating adult learners?", "expected": "RAG"},
    {"query": "Can you summarize the chapter on classroom management?", "expected": "RAG"},
    {"query": "What are the key elements of effective facilitation?", "expected": "RAG"},
    {"query": "According to the PDF, what are common mistakes in writing ILOs?", "expected": "RAG"},

    # ==========================================
    # 4. Scaffolding (教案草稿、試教準備、教學設計引導) - 25 條
    # ==========================================
    {"query": "Help me write a full lesson plan for a 50-minute class.", "expected": "Scaffolding"},
    {"query": "Can you check my ABCD ILOs? Audience is Year 1 students.", "expected": "Scaffolding"},
    {"query": "I need to design a teaching demonstration. Where do I start?", "expected": "Scaffolding"},
    {"query": "Review my draft lesson plan. Is my 'Explore' phase okay?", "expected": "Scaffolding"},
    {"query": "I want to apply the Bookend Model to my physics tutorial. Any advice?", "expected": "Scaffolding"},
    {"query": "Help me brainstorm an interactive activity for teaching Python.", "expected": "Scaffolding"},
    {"query": "I have written my ILOs, what should I do next for the 5E model?", "expected": "Scaffolding"},
    {"query": "Check this lesson plan draft. Are the assessments aligned with the ILOs?", "expected": "Scaffolding"},
    {"query": "I am struggling to design a good 'Evaluate' section.", "expected": "Scaffolding"},
    {"query": "Can you guide me on creating a rubric for my upcoming class?", "expected": "Scaffolding"},
    {"query": "I want to use Kahoot in my class, where does it fit in the Bookend model?", "expected": "Scaffolding"},
    {"query": "My students are chemistry majors. Help me design an opening hook.", "expected": "Scaffolding"},
    {"query": "Can you review my teaching materials and give me feedback?", "expected": "Scaffolding"},
    {"query": "I need help turning this passive lecture into an active learning session.", "expected": "Scaffolding"},
    {"query": "Are my Behavioral verbs in this ILO measurable? 'Understand math'.", "expected": "Scaffolding"},
    {"query": "Help me plan a 15-minute micro-teaching session.", "expected": "Scaffolding"},
    {"query": "I want to improve my 'Explain' phase. It feels too boring.", "expected": "Scaffolding"},
    {"query": "Check my draft: I put a 30-minute video in a 50-minute class. Thoughts?", "expected": "Scaffolding"},
    {"query": "Guide me on how to integrate group work into this biology lesson.", "expected": "Scaffolding"},
    {"query": "Help me define the 'Degree' component for my current ILO.", "expected": "Scaffolding"},
    {"query": "I am planning my final demo. What should my first step be?", "expected": "Scaffolding"},
    {"query": "Can you evaluate the structure of my tutorial slides?", "expected": "Scaffolding"},
    {"query": "Help me design a formative assessment for engineering students.", "expected": "Scaffolding"},
    {"query": "I want to use the 5E model, but I don't know how to do 'Engage'.", "expected": "Scaffolding"},
    {"query": "Please review my entire lesson plan draft and ask me guiding questions.", "expected": "Scaffolding"}
]
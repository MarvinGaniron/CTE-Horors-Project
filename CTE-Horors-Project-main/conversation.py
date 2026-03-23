QUESTIONS = [
    # Question 1 — Education Level
    (
        "👋 Welcome to UH Pathfinder AI!\n\n"
        "I'm here to help you find the perfect University of Hawaiʻi program "
        "for your goals. I'll ask you 6 quick questions and then recommend "
        "the best UH programs for you!\n\n"
        "**Question 1 of 6 — Education Level**\n"
        "What is your current education level?\n\n"
        "Examples:\n"
        "• Current high school student\n"
        "• High school graduate\n"
        "• Some college credits\n"
        "• Associate's degree\n"
        "• Bachelor's degree\n"
        "• Working adult looking for a change"
    ),
 
    # Question 2 — Current Role / Background
    (
        "Great! **Question 2 of 6 — Your Background**\n\n"
        "What is your current or most recent role or activity?\n\n"
        "Examples:\n"
        "• High school student\n"
        "• Part-time retail worker\n"
        "• Military service member or veteran\n"
        "• Stay-at-home parent\n"
        "• Office worker\n"
        "• Healthcare worker\n"
        "• Or describe your own situation!"
    ),
 
    # Question 3 — Skills
    (
        "Thanks for sharing! **Question 3 of 6 — Your Skills**\n\n"
        "What are your strongest skills or what do people say you're good at?\n\n"
        "Examples:\n"
        "• Math or science\n"
        "• Writing or communication\n"
        "• Working with people or helping others\n"
        "• Computers or technology\n"
        "• Art, design, or creativity\n"
        "• Leadership or organizing\n"
        "• Working with your hands\n"
        "• Feel free to list more than one!"
    ),
 
    # Question 4 — Interests
    (
        "Awesome! **Question 4 of 6 — Your Interests**\n\n"
        "What subjects or activities interest you the most?\n\n"
        "Examples:\n"
        "• Technology and computers\n"
        "• Healthcare and helping people\n"
        "• Business and entrepreneurship\n"
        "• Environment and sustainability\n"
        "• Arts, music, or film\n"
        "• Education and teaching\n"
        "• Law or criminal justice\n"
        "• Engineering or construction\n"
        "• Hawaiian culture or language"
    ),
 
    # Question 5 — Dream Job / Career Goal
    (
        "Love it! **Question 5 of 6 — Your Dream Job**\n\n"
        "What is your dream job or career goal? "
        "Don't worry if you're not 100% sure — just describe "
        "the kind of work you'd love to do!\n\n"
        "Examples:\n"
        "• Software engineer or app developer\n"
        "• Nurse or doctor\n"
        "• Teacher or counselor\n"
        "• Business owner or entrepreneur\n"
        "• Environmental scientist\n"
        "• Graphic designer\n"
        "• Police officer or lawyer\n"
        "• Or describe it in your own words!"
    ),
 
    # Question 6 — Preferences
    (
        "Almost there! **Question 6 of 6 — Your Preferences**\n\n"
        "Do you have any preferences for your education? "
        "This helps me narrow down the best options for you.\n\n"
        "Examples:\n"
        "• 2-year program (Associate's) or 4-year program (Bachelor's)\n"
        "• Specific campus: UH Mānoa, UH Hilo, UH West Oʻahu, "
        "Kapiʻolani CC, Honolulu CC, Leeward CC, Maui College, etc.\n"
        "• Online, in-person, or hybrid classes\n"
        "• Full-time or part-time study\n"
        "• No preference — show me all options!"
    ),
]
 
 
# -------------------------------------------------------
# STEP 2: Get the Next Question
# -------------------------------------------------------
 
def get_next_question(step):
    """
    Returns the question for the current step.
    Returns None if all questions have been asked.
 
    step 0 = Question 1 (education level)
    step 1 = Question 2 (background)
    step 2 = Question 3 (skills)
    step 3 = Question 4 (interests)
    step 4 = Question 5 (dream job)
    step 5 = Question 6 (preferences)
    step 6 = All done, time to search!
    """
    if step < len(QUESTIONS):
        return QUESTIONS[step]
    return None
 
 
# -------------------------------------------------------
# STEP 3: Build the Final Prompt for Ollama
# -------------------------------------------------------
 
def build_prompt(answers, catalog_data):
    """
    Takes all 6 student answers and the matching UH programs
    from ChromaDB, and builds a detailed prompt for Ollama.
 
    answers = list of 6 strings:
    [education_level, current_role, skills, interests, dream_job, preferences]
 
    catalog_data = text of matching UH programs from rag_pipeline.py
    """
 
    # Safety check — make sure we have all 6 answers
    while len(answers) < 6:
        answers.append("Not specified")
 
    prompt = f"""
You are UH Pathfinder AI, a friendly and encouraging educational advisor 
for the University of Hawaiʻi system. Your job is to recommend the best 
UH programs for a student based on their personal profile.
 
=== STUDENT PROFILE ===
- Education Level: {answers[0]}
- Current Background / Role: {answers[1]}
- Skills: {answers[2]}
- Interests: {answers[3]}
- Dream Job / Career Goal: {answers[4]}
- Program Preferences: {answers[5]}
 
=== AVAILABLE UH PROGRAMS (from catalog) ===
{catalog_data}
 
=== YOUR TASK ===
Based on the student profile above and the available UH programs, 
please provide personalized recommendations. Structure your response 
exactly like this:
 
🌺 **Your UH Pathfinder Recommendations**
 
Based on your interest in [mention their dream job/interests], 
here are the best UH programs for you:
 
---
 
**Recommendation 1: [Program Name] — [Campus]**
- 📚 Degree: [degree type and duration]
- 🎯 Why it fits you: [explain why this matches their skills, interests, and dream job]
- 💼 Career outcomes: [list 2-3 jobs this leads to]
- 🔗 Next step: Apply at [campus] admissions
 
---
 
**Recommendation 2: [Program Name] — [Campus]**
- 📚 Degree: [degree type and duration]
- 🎯 Why it fits you: [explain why this matches their skills, interests, and dream job]
- 💼 Career outcomes: [list 2-3 jobs this leads to]
- 🔗 Next step: Apply at [campus] admissions
 
---
 
**Recommendation 3: [Program Name] — [Campus]**
- 📚 Degree: [degree type and duration]
- 🎯 Why it fits you: [explain why this matches their skills, interests, and dream job]
- 💼 Career outcomes: [list 2-3 jobs this leads to]
- 🔗 Next step: Apply at [campus] admissions
 
---
 
💡 **Next Steps:**
- Visit hawaii.edu to explore these programs further
- Contact the campus admissions office to get started
- Consider speaking with a UH academic counselor for personalized guidance
 
Keep your tone friendly, encouraging, and supportive. 
Remind the student that choosing the right path takes time and 
UH is here to help them succeed!
"""
    return prompt
 
 
# -------------------------------------------------------
# STEP 4: Quick Test — Run This File Directly to Test
# -------------------------------------------------------
# When you run: python conversation.py
# It will print all 6 questions so you can check they look right.
 
if __name__ == "__main__":
    print("=== UH Pathfinder AI — Conversation Flow Test ===\n")
    for i, question in enumerate(QUESTIONS):
        print(f"--- Step {i} ---")
        print(question)
        print()
 
    # Test build_prompt with sample answers
    print("=== Sample Prompt Test ===\n")
    sample_answers = [
        "Current high school student",
        "Part-time cashier at grocery store",
        "Math, computers, problem solving",
        "Technology, video games, science",
        "Software engineer or app developer",
        "4-year program, UH Manoa preferred"
    ]
    sample_catalog = """
--- Match 1 ---
Program: Computer Science
Campus: UH Manoa
Degree Type: BS
Duration: 4 years
Description: Study algorithms, software engineering, AI, and more.
Career Outcomes: Software Engineer, Data Scientist, Web Developer
Requirements: Math, Science
 
--- Match 2 ---
Program: Information and Computer Sciences
Campus: UH Manoa
Degree Type: BS
Duration: 4 years
Description: Focus on practical computing and information systems.
Career Outcomes: Systems Analyst, IT Manager, App Developer
Requirements: Math
"""
    prompt = build_prompt(sample_answers, sample_catalog)
    print(prompt)
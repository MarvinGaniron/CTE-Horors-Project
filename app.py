import gradio as gr
from conversation import get_next_question, build_prompt, QUESTIONS
from rag_pipeline import search_programs, ask_ollama, build_vector_store
 
 
# Build the vector store when the app starts
 
# This loads your CSV into ChromaDB if it hasn't been done yet.
# If ChromaDB already has data it will skip this automatically.
print("Starting UH Pathfinder AI...")
try:
    build_vector_store()
    print("Vector store ready!")
except Exception as e:
    print(f"Error building vector store: {e}")
    print("Please ensure Ollama is running and the CSV file exists.")
    exit(1)
 
 
# main chat function
 
 
def chat(user_message, history, answers, step):
    """
    This function runs every time the student sends a message.
 
    Parameters:
    - user_message: what the student just typed
    - history: the full conversation so far (list of [student, AI] pairs)
    - answers: list of the student's answers collected so far
    - step: which question we are currently on (0 through 5)
 
    Returns:
    - "" : clears the text input box after sending
    - history: updated conversation
    - answers: updated list of answers
    - step: updated step number
    """
 
    # Don't process empty messages
    if not user_message.strip():
        return "", history, answers, step
 
    # Save the student's answer to our list
    answers = answers + [user_message]
    step = step + 1
 
    # Check if there are more questions to ask
    next_question = get_next_question(step)
 
    if next_question:
        # Still collecting answers — ask the next question
        response = next_question
        history = history + [
            {"role": "user", "content": user_message},
            {"role": "assistant", "content": response}
        ]
 
    elif step == len(QUESTIONS):
        # Just finished all 6 questions — give recommendation
        response = "Great! Let me search the UH catalog for the best programs for you... 🔍"
 
        # Add the "searching" message to history first
        history = history + [
            {"role": "user", "content": user_message},
            {"role": "assistant", "content": response}
        ]
 
        # Search ChromaDB for matching programs
        catalog_matches = search_programs(answers)
 
        # Build the full prompt with student profile + matching programs
        prompt = build_prompt(answers, catalog_matches)
 
        # Send to Ollama and get the recommendation
        recommendation = ask_ollama(prompt)
 
        # Replace the "searching" message with the actual recommendation
        history[-1]["content"] = recommendation
 
    else:
        # ✅ Follow up questions after recommendation
        # The student already got their recommendation and is asking more questions
        # We use their full profile as context so answers stay relevant
        follow_up_prompt = f"""
You are UH Pathfinder AI, a friendly educational advisor for the
University of Hawaiʻi system.
 
Here is the student's profile:
- Education Level: {answers[0]}
- Background: {answers[1]}
- Skills: {answers[2]}
- Interests: {answers[3]}
- Dream Job: {answers[4]}
- Preferences: {answers[5]}
 
The student already received UH program recommendations and now
has a follow up question. Please answer it helpfully and
encourage them on their educational journey.
 
Student follow up question: {user_message}
"""
        response = ask_ollama(follow_up_prompt)
        history = history + [
            {"role": "user", "content": user_message},
            {"role": "assistant", "content": response}
        ]
 
    return "", history, answers, step
 
 
# Reset function to start a new conversation
 
def reset_conversation():
    """
    Clears everything and starts the conversation over from Question 1.
    """
    initial_history = [{"role": "assistant", "content": get_next_question(0)}]
    return initial_history, [], 0
 
 
 
# Build the Gradio UI
 
with gr.Blocks(
    title="UH Pathfinder AI",
    
) as demo:
    theme = gr.themes.Soft(
        primary_hue="green",
        secondary_hue="emerald",
    )
    css = """
        /* Overall page background */
        .gradio-container {
            max-width: 800px !important;
            margin: auto !important;
        }
 
        /* Chat bubble styling */
        .message.user {
            background-color: #006400 !important;
            color: white !important;
            border-radius: 15px !important;
        }
 
        /* Start over button */
        #reset_btn {
            background-color: #006400 !important;
            color: white !important;
            border-radius: 10px !important;
        }
 
        /* Send button */
        #send_btn {
            background-color: #006400 !important;
            color: white !important;
            border-radius: 10px !important;
        }
 
        /* Header styling */
        .header-text {
            text-align: center;
            padding: 10px;
        }
    """
 
    # --- Header ---
    gr.Markdown(
        """
        <div class="header-text">
            <h1>UH Pathfinder AI</h1>
            <h3>Discover Your Educational Pathway at the University of Hawaiʻi</h3>
            <p>Answer a few questions and I'll recommend the best UH programs for your goals.</p>
        </div>
        """
    )
 
    # --- Chatbot display ---
    chatbot = gr.Chatbot(
        value=[{"role": "assistant", "content": get_next_question(0)}],
        label="UH Pathfinder",
        height=500,
        avatar_images=(
            None,
            "https://manoa.hawaii.edu/wp/wp-content/uploads/2020/08/UHM_Logo_RGB_Square.png"
        )
    )
 
    # --- Text input box ---
    msg = gr.Textbox(
        placeholder="Type your answer here and press Enter...",
        label="Your Answer",
        lines=1,
        max_lines=3
    )
 
    # --- Buttons row ---
    with gr.Row():
        send_btn = gr.Button("Send ➤", elem_id="send_btn", scale=3)
        reset_btn = gr.Button("🔄 Start Over", elem_id="reset_btn", scale=1)
 
    # --- Hidden state variables to track conversation ---
    answers_state = gr.State([])
    step_state = gr.State(0)
 
    # --- Progress indicator ---
    progress = gr.Markdown("**Step 1 of 6:** Tell me about your education level")
 
    def update_progress(step):
        steps = [
            "**Step 1 of 6:** Tell me about your education level",
            "**Step 2 of 6:** Tell me about your background",
            "**Step 3 of 6:** Tell me about your skills",
            "**Step 4 of 6:** Tell me about your interests",
            "**Step 5 of 6:** Tell me about your dream job",
            "**Step 6 of 6:** Tell me about your preferences",
            "✅ **Your recommendations are ready! Feel free to ask any follow up questions.**"
        ]
        if step < len(steps):
            return steps[step]
        # Stay on the last message for all follow up questions
        return "✅ **Your recommendations are ready! Feel free to ask any follow up questions.**"
 
    # --- Wire up the Send button ---
    send_btn.click(
        fn=chat,
        inputs=[msg, chatbot, answers_state, step_state],
        outputs=[msg, chatbot, answers_state, step_state]
    ).then(
        fn=lambda s: update_progress(s),
        inputs=[step_state],
        outputs=[progress]
    )
 
    # --- pressing Enter to also send ---
    msg.submit(
        fn=chat,
        inputs=[msg, chatbot, answers_state, step_state],
        outputs=[msg, chatbot, answers_state, step_state]
    ).then(
        fn=lambda s: update_progress(s),
        inputs=[step_state],
        outputs=[progress]
    )
 
    # --- Reset button ---
    reset_btn.click(
        fn=reset_conversation,
        inputs=[],
        outputs=[chatbot, answers_state, step_state]
    ).then(
        fn=lambda: update_progress(0),
        inputs=[],
        outputs=[progress]
    )
 
    # --- Footer ---
    gr.Markdown(
        """
        <div style="text-align:center; margin-top:20px; color:gray; font-size:0.85em;">
            Powered by University of Hawaiʻi catalog data and local AI
        </div>
        """
    )
 
if __name__ == "__main__":
    demo.launch(
        share=False,
        inbrowser=True,
        server_port=7860,
        theme=theme,
        css=css
    )
 
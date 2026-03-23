import csv
import os
import requests
import json
 
# --- ChromaDB for storing and searching catalog data ---
import chromadb
from chromadb.utils import embedding_functions
 
# -------------------------------------------------------
# STEP 1: Load UH Catalog Data from CSV
# -------------------------------------------------------
 
def load_catalog(filepath=None):
    """
    Reads the UH catalog CSV file and returns a list of program dictionaries.
    Each row in the CSV becomes one program entry.

    Expected CSV columns:
    program_name, campus, degree_type, description, career_outcomes, duration, requirements
    """
    if filepath is None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        filepath = os.path.join(base_dir, "data", "uh_catalog.csv")

    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Catalog file not found at '{filepath}'. Please add your uh_catalog.csv file to the data/ folder.")

    programs = []
    with open(filepath, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            if any((v or "").strip() for v in row.values()):
                programs.append(row)

    print(f"Loaded {len(programs)} programs from catalog: {filepath}")
    return programs

# -------------------------------------------------------
 
def format_program_as_text(program):
    """
    Converts a program dictionary into a readable text block.
    ChromaDB stores this text and searches through it.
    """
    return (
        f"Program: {program.get('program_name', 'N/A')}\n"
        f"Campus: {program.get('campus', 'N/A')}\n"
        f"Degree Type: {program.get('degree_type', 'N/A')}\n"
        f"Duration: {program.get('duration', 'N/A')}\n"
        f"Description: {program.get('description', 'N/A')}\n"
        f"Career Outcomes: {program.get('career_outcomes', 'N/A')}\n"
        f"Requirements: {program.get('requirements', 'N/A')}\n"
    )
 
 
# -------------------------------------------------------
# STEP 3: Set Up ChromaDB and Store the Catalog
# -------------------------------------------------------
 
# Create a ChromaDB client that saves data locally in a folder called 'chroma_db'
chroma_client = chromadb.PersistentClient(path="chroma_db")
 
# Use Ollama's local embeddings (nomic-embed-text model) to understand meaning of text
# This lets ChromaDB find programs that MEAN the same thing as what the student says
# even if the exact words don't match
embedding_fn = embedding_functions.OllamaEmbeddingFunction(
    url="http://localhost:11434/api/embeddings",
    model_name="nomic-embed-text"
)
 
# Create or load the collection (like a table in a database)
collection = chroma_client.get_or_create_collection(
    name="uh_programs",
    embedding_function=embedding_fn
)
 
 
def build_vector_store():
    """
    Loads the catalog CSV and stores all programs in ChromaDB.
    Only needs to be run once — ChromaDB saves the data locally.
    Call this when you first set up the app or update your CSV.
    """
    programs = load_catalog()

    if not programs:
        raise ValueError("No programs loaded from CSV. Check the file and ensure it has data.")
    
    existing = collection.count()
    if existing == len(programs):
        print(f"ChromaDB already has {existing} programs stored and matches CSV. Skipping rebuild.")
        return
    elif existing > 0:
        print(f"ChromaDB has {existing} programs, but CSV has {len(programs)}. Resetting and rebuilding...")
        collection.reset()
    
    # Test embedding to ensure Ollama is running
    try:
        test_embed = embedding_fn(["test"])
        if not test_embed or len(test_embed) == 0:
            raise ValueError("Embedding test failed")
    except Exception as e:
        raise ConnectionError(f"Error: Ollama not running or 'nomic-embed-text' model unavailable. Start Ollama and pull the model. Error: {e}")

    # Add each program to ChromaDB
    documents = []  # The text chunks ChromaDB will search
    ids = []        # Unique ID for each program

    for i, program in enumerate(programs):
        text = format_program_as_text(program)
        documents.append(text)
        ids.append(f"program_{i}")

    collection.add(documents=documents, ids=ids)
    print(f"Stored {len(documents)} programs in ChromaDB.")
 
 
# -------------------------------------------------------
# STEP 4: Search the Catalog Based on Student Profile
# -------------------------------------------------------
 
def search_programs(answers):
    """
    Takes the student's answers and searches ChromaDB for matching programs.
    Returns the top 3 most relevant programs as text.
 
    answers = list of 6 strings from the conversation:
    [education_level, current_role, skills, interests, dream_job, preferences]
    """
 
    # Combine all answers into one search query
    # This gives ChromaDB the full picture of the student
    query = (
        f"Student education: {answers[0]}. "
        f"Background: {answers[1]}. "
        f"Skills: {answers[2]}. "
        f"Interests: {answers[3]}. "
        f"Dream job: {answers[4]}. "
        f"Preferences: {answers[5]}."
    )
 
    # Search ChromaDB for the 3 most relevant programs
    results = collection.query(
        query_texts=[query],
        n_results=3  # Return top 3 matches
    )
 
    # Format the results into readable text to pass to Ollama
    matched_programs = results['documents'][0]  # List of matching program texts
 
    if not matched_programs:
        return "No matching programs found in the catalog."
 
    formatted = ""
    for i, program_text in enumerate(matched_programs):
        formatted += f"\n--- Match {i+1} ---\n{program_text}\n"
 
    return formatted
 
 
# -------------------------------------------------------
# STEP 5: Send the Prompt to Ollama and Get a Response
# -------------------------------------------------------
 
def ask_ollama(prompt, model="llama3"):
    """
    Sends a prompt to the locally running Ollama (llama3 model by default)
    and returns the AI's response as a string.
    """
    try:
        # Test if Ollama is responsive
        test_response = requests.get("http://localhost:11434/api/tags", timeout=10)
        if test_response.status_code != 200:
            return "Ollama is not running. Please start Ollama with 'ollama serve'."

        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": model,   # Change to "phi3" or "gemma2" if needed
                "prompt": prompt,
                "stream": False      # Wait for full response before returning
            },
            timeout=120  # Wait up to 2 minutes for a response
        )

        if response.status_code == 200:
            return response.json().get("response", "No response from Ollama.")
        else:
            return f"Ollama error: {response.status_code} - {response.text}"

    except requests.exceptions.ConnectionError:
        return (
            "Could not connect to Ollama. "
            "Please make sure Ollama is running by typing 'ollama serve' in your terminal."
        )
    except requests.exceptions.Timeout:
        return "Ollama took too long to respond. Try again."
 
 
# -------------------------------------------------------
# STEP 6: Run This File Directly to Build the Vector Store
# -------------------------------------------------------
# When you run: python rag_pipeline.py
# It will load your CSV and store it in ChromaDB ready to search.
 
if __name__ == "__main__":
    print("Building UH Pathfinder vector store...")
    build_vector_store()
    print("Done! You can now run app.py")
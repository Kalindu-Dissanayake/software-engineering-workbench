import json
import os
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def get_api_key():
    """Retrieves API Key from environment or raises error."""
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY not found in .env file")
    return api_key

def find_valid_model():
    """
    Dynamically asks Google which models are available to avoid 404 errors.
    """
    try:
        # List all models available to your API key
        available_models = [m for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
        
        # Preference list: Try to find the best model in this order
        preferred_order = ['gemini-1.5-pro', 'gemini-1.5-flash', 'gemini-pro']
        
        # 1. Check if any of our preferred ones exist in the available list
        for pref in preferred_order:
            for model in available_models:
                if pref in model.name:
                    return model.name
        
        # 2. If none of our favorites exist, just take the first valid "gemini" model
        for model in available_models:
            if 'gemini' in model.name:
                return model.name
                
        # 3. Fallback if search fails (rare)
        return 'gemini-1.5-flash'
        
    except Exception:
        # If list_models fails (e.g. connection issue), return a safe default
        return 'gemini-1.5-flash'

def call_ai_architect(user_requirements, scalability, security, budget, preferred_style):
    """
    Phase B: The AI Brain with Dynamic Model Selection.
    Note: No api_key argument needed anymore; it loads from env.
    """
    
    # 1. CONFIGURATION
    api_key = get_api_key()
    genai.configure(api_key=api_key)
    
    # 2. DYNAMIC MODEL SELECTION (Fixes 404)
    model_name = find_valid_model()
    # print(f"Selected Model: {model_name}") # Uncomment for debugging

    # 3. PROMPT ENGINEERING
    system_instruction = """
    You are a Senior Software Architect. Output strict JSON.
    
    STEPS:
    1. ANALYZE: Identify functional/non-functional requirements.
    2. PATTERN: Select style (Microservices, Monolithic, etc.).
    3. TECH: Choose stack (Frontend, Backend, DB, Cloud).
    4. REASONING: Brief trade-off analysis.
    5. DIAGRAM: Graphviz DOT code (no markdown, just the code).

    JSON STRUCTURE:
    {
        "analysis": { "functional": [], "non_functional": [] },
        "architecture_style": "string",
        "tech_stack": { "frontend": "", "backend": "", "database": "", "infrastructure": "" },
        "reasoning": ["point 1", "point 2"],
        "diagram_code": "digraph G { ... }"
    }
    """

    user_prompt = f"""
    Project Details:
    - Request: "{user_requirements}"
    - Constraints: Scalability {scalability}/10, Security {security}/10, Budget {budget}
    - Preferred Style: {preferred_style}
    
    Generate JSON.
    """

    # 4. EXECUTION
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(system_instruction + "\n\n" + user_prompt)
        ai_text = response.text
    except Exception as e:
        return {"error": f"AI Connection Failed using model '{model_name}'. Error: {str(e)}"}

    # 5. CLEANUP & PARSE
    clean_text = ai_text.replace("```json", "").replace("```", "").strip()
    
    # Fallback cleaner in case of "Here is the JSON:" prefix
    if "{" in clean_text:
        clean_text = clean_text[clean_text.find("{"):clean_text.rfind("}")+1]

    try:
        return json.loads(clean_text)
    except json.JSONDecodeError:
        return {"error": "Invalid JSON received from AI", "raw_text": ai_text}
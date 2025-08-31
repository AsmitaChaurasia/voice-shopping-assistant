import os
import json
from dotenv import load_dotenv
from groq import Groq
import re

try:
    load_dotenv()
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not found in environment variables.")
    
    client = Groq(api_key=api_key)
    print("[LLM HANDLER] Groq AI client created successfully.")

except Exception as e:
    print(f"[LLM HANDLER ERROR] Error during initialization: {e}")
    client = None

# --- This is the final, submission-ready prompt with all features ---
PROMPT_TEMPLATE = """
You are a shopping assistant AI. Your task is to analyze the user's command and extract structured information with extreme accuracy.

Respond ONLY with a valid JSON object. Do not include any other text or markdown formatting.

The possible intents are: 'ADD_ITEM', 'REMOVE_ITEM', 'CLEAR_CART', 'VIEW_CART', and 'SEARCH_ITEM'.
- If the user wants to find an item with a filter (like price), the intent is 'SEARCH_ITEM'.
- If the command is not in English, you MUST translate the 'item' to English and return it in an 'item_english' field.
- You MUST correctly extract quantities and price filters (min_price, max_price).

--- EXAMPLES ---
User command: "I need to buy two cartons of milk"
{
  "intent": "ADD_ITEM",
  "item": "milk",
  "quantity": 2
}

User command: "5kg ataa dedo"
{
  "intent": "ADD_ITEM",
  "item": "ataa",
  "item_english": "Aashirvaad Atta",
  "quantity": 5
}

User command: "find me toothpaste under 100 rupees"
{
  "intent": "SEARCH_ITEM",
  "item": "toothpaste",
  "item_english": "toothpaste",
  "max_price": 100
}

User command: "what's the weather like"
{
  "intent": "UNKNOWN"
}
--- END EXAMPLES ---

User command: "{user_text}"
"""

def ask_llm(user_text):
    if not client:
        return {"intent": "ERROR", "message": "Groq client not configured."}

    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": PROMPT_TEMPLATE},
                {"role": "user", "content": user_text},
            ],
            model="llama3-8b-8192",
            temperature=0.1,
            max_tokens=256
        )
        response_text = chat_completion.choices[0].message.content
        
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if not json_match:
            raise json.JSONDecodeError("No valid JSON object found in the response.", response_text, 0)
        
        clean_json_str = json_match.group(0)
        return json.loads(clean_json_str)

    except Exception as e:
        return {"intent": "ERROR", "message": f"An unexpected error occurred in ask_llm: {e}"}


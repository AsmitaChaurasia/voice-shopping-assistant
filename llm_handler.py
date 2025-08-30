import os
import json
from dotenv import load_dotenv
from groq import Groq
import re
import time

try:
    load_dotenv()
    # Switched to look for a GROQ_API_KEY in your .env file
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not found in environment variables.")
    
    # We only create a Groq client if the key is not for local testing
    if api_key != "FOR_LOCAL_TESTING":
        client = Groq(api_key=api_key)
        print("[LLM HANDLER] Groq AI client created successfully.")
    else:
        client = None # No client needed for local testing
        print("[LLM HANDLER] Running in LOCAL TEST mode. API calls will be mocked.")

except Exception as e:
    print(f"[LLM HANDLER ERROR] Error during initialization: {e}")
    api_key = None
    client = None

# This prompt now serves as the "system" message for the AI model.
SYSTEM_PROMPT = """
You are an expert shopping assistant AI. Your task is to analyze the user's command and extract structured information.

Respond ONLY with a valid JSON object. Your entire response must be a single JSON object and nothing else.

The possible intents are:
- 'ADD_ITEM': When the user wants to add one or more items to the cart.
- 'REMOVE_ITEM': When the user wants to remove an item from the cart.
- 'CLEAR_CART': When the user wants to empty the entire cart.
- 'VIEW_CART': When the user wants to know what's in the cart.
- 'SEARCH_PRODUCT': When the user is looking for a product, possibly with filters.
- 'UNKNOWN': If the user's intent is unclear or not related to shopping.

For 'ADD_ITEM' and 'REMOVE_ITEM', extract the 'item' and 'quantity'. Default quantity to 1 if not specified.
For 'SEARCH_PRODUCT', extract the 'item' and any price filters ('min_price', 'max_price').

--- EXAMPLES ---
User command: "I need to buy two cartons of milk and some bread"
{
  "intent": "ADD_ITEM",
  "item": "milk and bread",
  "quantity": 2
}

User command: "what do I have in my cart?"
{
  "intent": "VIEW_CART"
}
--- END EXAMPLES ---
"""

def ask_llm(user_text):
    """
    Sends the user's command to the Groq model to extract structured intent and entities.
    """
    # --- MOCKING LOGIC (for local testing without a key) ---
    if api_key == "FOR_LOCAL_TESTING":
        print("[ASK_LLM] MOCK MODE: Bypassing API call.")
        time.sleep(0.5) # Simulate network delay
        if "clear" in user_text.lower():
            return {"intent": "CLEAR_CART"}
        if "view" in user_text.lower() or "what's in" in user_text.lower():
            return {"intent": "VIEW_CART"}
        return {
            "intent": "ADD_ITEM",
            "item": user_text.replace("add", "").strip(),
            "quantity": 1
        }
        
    if not client:
        return {"intent": "ERROR", "message": "Groq client not configured."}

    # --- REAL API CALL LOGIC (for Groq) ---
    try:
        print("\n[ASK_LLM] Preparing to call Groq AI...")
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"User command: \"{user_text}\""}
            ],
            model="llama3-8b-8192",
            # This feature ensures the model's output is a valid JSON object
            response_format={"type": "json_object"},
            temperature=0.1 # Low temperature for reliable JSON output
        )
        
        response_text = chat_completion.choices[0].message.content
        print(f"[ASK_LLM] Clean JSON response from Groq: {response_text}")
        
        return json.loads(response_text)

    except Exception as e:
        error_message = f"An unexpected error occurred with the Groq API: {e}"
        print(f"[ASK_LLM ERROR] {error_message}")
        return {"intent": "ERROR", "message": error_message}


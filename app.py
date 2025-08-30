from flask import Flask, render_template, request, jsonify, session
from llm_handler import ask_llm
from catalog import search_product
from speech_utils import text_to_speech
# Import all the necessary functions from our new suggestions module
from suggestions import get_smart_suggestion, get_substitute_suggestion, load_products
import secrets

# --- App Initialization ---
app = Flask(__name__)
app.secret_key = secrets.token_hex(16)
# Load the product catalog once at startup for efficiency
PRODUCT_CATALOG = load_products()

# --- Routes and Logic ---
@app.route("/")
def home():
    """Renders the main page and clears the session for a new user."""
    session.clear()
    return render_template("index.html")

def hybrid_intent_logic(user_text, cart):
    """
    Handles the core logic for understanding commands, managing the cart,
    and generating smart suggestions.
    """
    llm_response = ask_llm(user_text)
    intent = llm_response.get('intent', 'UNKNOWN')
    response_text = ""
    suggestion = None # Initialize suggestion as None

    if intent == 'ADD_ITEM':
        item_name = llm_response.get('item')
        quantity = llm_response.get('quantity', 1)
        if item_name:
            found_products = search_product(item_name)
            if found_products:
                product_to_add = found_products[0]
                # Add the item, including its category, to the cart
                cart.append({
                    'id': product_to_add['id'], 'name': product_to_add['name'],
                    'price': product_to_add['price'], 'quantity': quantity,
                    'category': product_to_add.get('category', 'Uncategorized')
                })
                response_text = f"Added {quantity} {product_to_add['name']} to your cart."
                # After adding, get a smart suggestion (complementary or seasonal)
                suggestion = get_smart_suggestion(cart, PRODUCT_CATALOG)
            else:
                # --- UNAVAILABLE ITEM LOGIC ---
                # 1. First, try to find a substitute for the unavailable item.
                suggestion = get_substitute_suggestion(item_name, PRODUCT_CATALOG)
                if suggestion:
                    # If a substitute is found, let the user know via the suggestion bar.
                    response_text = f"I couldn't find {item_name} in our catalog."
                else:
                    # 2. If no substitute is found, add it as a custom item.
                    cart.append({
                        'id': None, 'name': item_name, 'price': 0, 'quantity': quantity,
                        'category': 'Custom'
                    })
                    response_text = f"I couldn't find {item_name}, but I've added it as a custom item."

    elif intent == 'REMOVE_ITEM':
        item_to_remove = llm_response.get('item')
        item_found = False
        if item_to_remove:
            for i in range(len(cart) - 1, -1, -1):
                if item_to_remove.lower() in cart[i]['name'].lower():
                    removed_item = cart.pop(i)
                    response_text = f"Removed {removed_item['name']} from your cart."
                    item_found = True
                    break
        if not item_found:
            response_text = f"I couldn't find {item_to_remove} in your cart."

    elif intent == 'VIEW_CART':
        if not cart:
            response_text = "Your cart is currently empty."
        else:
            item_names = [f"{item['quantity']} {item['name']}" for item in cart]
            response_text = "You have: " + ", ".join(item_names) + "."

    elif intent == 'CLEAR_CART':
        cart.clear()
        response_text = "I've cleared your cart."
    
    else: # Fallback for any other intent
        response_text = "Sorry, I'm not sure how to help with that."

    session.modified = True
    return response_text, cart, suggestion

@app.route("/process", methods=["POST"])
def process():
    """Handles the main processing of user commands from the frontend."""
    data = request.json
    user_text = data.get("text", "")
    lang = data.get("lang", "en-US")
    
    cart = session.get('cart', [])
    response_text, updated_cart, suggestion = hybrid_intent_logic(user_text, cart)
    session['cart'] = updated_cart
    
    audio_base64 = text_to_speech(response_text, lang=lang.split('-')[0])
    audio_url = f"data:audio/mp3;base64,{audio_base64}" if audio_base64 else None
    
    # --- Automatic Categorization ---
    # Group the final cart items by their category for display.
    categorized_cart = {}
    for item in session.get('cart', []):
        category = item.get('category', 'Uncategorized')
        if category not in categorized_cart:
            categorized_cart[category] = []
        categorized_cart[category].append(item)
        
    # --- Calculate Cart Total ---
    cart_total = 0
    for item in session.get('cart', []):
        price = item.get('price', 0) or 0
        quantity = item.get('quantity', 0) or 0
        cart_total += price * quantity

    # Prepare the final payload to send back to the frontend.
    response_payload = {
        'message': response_text,
        'cart': categorized_cart,
        'audioUrl': audio_url,
        'suggestion': suggestion,
        'cart_total': cart_total # Add the total to the payload
    }
    
    return jsonify(response_payload)

if __name__ == "__main__":
    app.run(debug=True, port=5000)


from flask import Flask, render_template, request, jsonify, session
from llm_handler import ask_llm
from catalog import search_product
from speech_utils import text_to_speech
from suggestions import get_smart_suggestion, get_substitute_suggestion, load_products
import secrets

# --- App Initialization ---
app = Flask(__name__)
app.secret_key = secrets.token_hex(16)
PRODUCT_CATALOG = load_products()

# --- Routes and Logic ---
@app.route("/")
def home():
    """Renders the main page and clears the session for a new user."""
    session.clear()
    return render_template("index.html")

def handle_intent(user_text, cart):
    """
    Handles the core logic for understanding all user commands via the LLM,
    managing the cart, and generating smart suggestions.
    """
    suggestion = None
    response_text = ""
    
    # All commands are sent to the LLM for consistent, advanced processing
    llm_response = ask_llm(user_text)
    intent = llm_response.get('intent', 'UNKNOWN')

    if intent == 'ADD_ITEM':
        original_item_name = llm_response.get('item')
        item_to_search = llm_response.get('item_english', original_item_name)
        quantity = llm_response.get('quantity', 1)
        
        if original_item_name:
            found_products = search_product(item_to_search)
            if found_products:
                product_to_add = found_products[0]
                cart.append({'id': product_to_add['id'], 'name': product_to_add['name'], 'price': product_to_add['price'], 'quantity': quantity, 'category': product_to_add.get('category', 'Uncategorized')})
                response_text = f"Added {quantity} {product_to_add['name']} to your cart."
                suggestion = get_smart_suggestion(cart, PRODUCT_CATALOG)
            else:
                suggestion = get_substitute_suggestion(item_to_search, PRODUCT_CATALOG)
                if suggestion:
                    response_text = f"I couldn't find {original_item_name} in our catalog."
                else:
                    cart.append({'id': None, 'name': original_item_name, 'price': 0, 'quantity': quantity, 'category': 'Custom'})
                    response_text = f"I couldn't find {original_item_name}, but I've added it as a custom item."

    elif intent == 'SEARCH_ITEM':
        item_to_search = llm_response.get('item_english', llm_response.get('item'))
        min_price = llm_response.get('min_price')
        max_price = llm_response.get('max_price')
        
        if item_to_search:
            found_products = search_product(item_to_search, min_price, max_price)
            if found_products:
                product_to_add = found_products[0]
                cart.append({'id': product_to_add['id'], 'name': product_to_add['name'], 'price': product_to_add['price'], 'quantity': 1, 'category': product_to_add.get('category', 'Uncategorized')})
                response_text = f"I found {product_to_add['name']} for ₹{product_to_add['price']} and added it to your cart."
                suggestion = get_smart_suggestion(cart, PRODUCT_CATALOG)
            else:
                response_text = f"Sorry, I couldn't find any {item_to_search} in that price range."

    elif intent == 'REMOVE_ITEM':
        item_to_remove_original = llm_response.get('item')
        item_to_remove_english = llm_response.get('item_english', item_to_remove_original)
        item_found = False
        if item_to_remove_original:
            for i in range(len(cart) - 1, -1, -1):
                if item_to_remove_english.lower() in cart[i]['name'].lower():
                    removed_item = cart.pop(i); response_text = f"Removed {removed_item['name']} from your cart."; item_found = True; break
        if not item_found:
            response_text = f"I couldn't find {item_to_remove_original} in your cart."

    elif intent == 'VIEW_CART':
        if not cart: response_text = "Your cart is currently empty."
        else: item_names = [f"{item['quantity']} {item['name']}" for item in cart]; response_text = "You have: " + ", ".join(item_names) + "."

    elif intent == 'CLEAR_CART':
        cart.clear(); response_text = "I've cleared your cart."
    
    else:
        response_text = "Sorry, I'm not sure how to help with that. Please try a shopping-related command."

    session.modified = True
    return response_text, cart, suggestion

@app.route("/process", methods=["POST"])
def process():
    data = request.json
    user_text = data.get("text", "")
    lang = data.get("lang", "en-US")
    
    cart = session.get('cart', [])
    response_text, updated_cart, suggestion = handle_intent(user_text, cart)
    session['cart'] = updated_cart
    
    audio_base64 = text_to_speech(response_text, lang=lang.split('-')[0])
    audio_url = f"data:audio/mp3;base64,{audio_base64}" if audio_base64 else None
    
    categorized_cart = {}
    cart_total = 0
    for item in session.get('cart', []):
        category = item.get('category', 'Uncategorized')
        if category not in categorized_cart: categorized_cart[category] = []
        categorized_cart[category].append(item)
        cart_total += (item.get('price', 0) * item.get('quantity', 0))

    response_payload = {'message': response_text, 'cart': categorized_cart, 'audioUrl': audio_url, 'suggestion': suggestion, 'cart_total': cart_total}
    
    return jsonify(response_payload)

if __name__ == "__main__":
    app.run(debug=True, port=5000)


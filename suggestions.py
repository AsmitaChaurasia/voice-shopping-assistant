import datetime
import json
import random

# A dictionary mapping product categories to a common complementary product.
# This helps in suggesting items that are frequently bought together.
COMPLEMENTARY_PRODUCTS = {
    "Pantry": "Onions",
    "Snacks": "Coca-Cola",
    "Beverages": "Parle-G Biscuits",
    "Produce": "Tomatoes",
    "Dairy": "Brown Bread",
    "Bakery": "Amul Butter",
    "Cleaning Supplies": "Paper Towels",
    "Personal Care": "Tissues"
}

def load_products(path="data/products.json"):
    """Loads the product catalog from the specified JSON file."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: Product catalog not found at {path}")
        return []

def get_current_season():
    """Determines the current season based on the month."""
    month = datetime.datetime.now().month
    if month in [3, 4, 5, 6]:
        return "Summer"
    if month in [7, 8, 9]:
        return "Monsoon"
    return "Winter"

def get_smart_suggestion(cart, product_catalog):
    """
    Generates a smart suggestion based on the last item added or the current season.
    It prioritizes complementary products first, then falls back to seasonal items.
    """
    if not cart:
        return None

    # 1. Try to find a complementary product suggestion.
    last_added_item_name = cart[-1].get('name')
    last_added_item = next((p for p in product_catalog if p['name'] == last_added_item_name), None)

    if last_added_item and last_added_item['category'] in COMPLEMENTARY_PRODUCTS:
        suggestion_name = COMPLEMENTARY_PRODUCTS[last_added_item['category']]
        # Check if the suggested item is already in the cart.
        if not any(item['name'] == suggestion_name for item in cart):
            return {
                "text": f"People who buy {last_added_item['name']} also buy {suggestion_name}. Would you like to add it?",
                "item_to_add": suggestion_name
            }

    # 2. If no complementary suggestion is found, try a seasonal suggestion.
    current_season = get_current_season()
    seasonal_items = [p for p in product_catalog if p.get('season') == current_season]
    
    # Find a seasonal item that is not already in the cart.
    for item in seasonal_items:
        if not any(cart_item['name'] == item['name'] for cart_item in cart):
            return {
                "text": f"It's {current_season}! How about some fresh {item['name']}?",
                "item_to_add": item['name']
            }
            
    return None # No suggestion found.

def get_substitute_suggestion(unavailable_item_name, product_catalog):
    """
    When an item is not found, this function searches the catalog to find a suitable substitute.
    It performs a reverse lookup, finding products that list the unavailable item as an alternative.
    """
    search_term = unavailable_item_name.lower()
    
    # Find all products that list the unavailable item as a potential substitute.
    possible_alternatives = []
    for product in product_catalog:
        if 'substitutes' in product and product['substitutes']:
            for substitute in product['substitutes']:
                if search_term in substitute.lower():
                    possible_alternatives.append(product['name'])
                    break # Move to the next product once a match is found.

    if possible_alternatives:
        # If multiple alternatives are found, pick one at random.
        chosen_substitute = random.choice(possible_alternatives)
        return {
            "text": f"Sorry, {unavailable_item_name} is not available. Would you like {chosen_substitute} instead?",
            "item_to_add": chosen_substitute
        }
        
    return None # No substitute found.


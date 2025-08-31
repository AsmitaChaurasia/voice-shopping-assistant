import json
from datetime import datetime
import random

def load_products(path="data/products.json"):
    """Loads the product catalog from a JSON file."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        # Return an empty list if the file doesn't exist or is invalid
        return []

def get_current_season():
    """Determines the current season based on the month for relevant suggestions."""
    month = datetime.now().month
    if month in [3, 4, 5]: return "Summer"
    if month in [6, 7, 8]: return "Monsoon"
    if month in [9, 10, 11]: return "Autumn"
    return "Winter" # Dec, Jan, Feb

def get_smart_suggestion(cart, catalog):
    """
    Provides a context-aware suggestion. It prioritizes complementary products
    and falls back to seasonal items if no complementary suggestion is found.
    """
    if not cart or not catalog:
        return None

    cart_ids = {item['id'] for item in cart if item['id'] is not None}

    # 1. Prioritize Complementary Product Suggestions
    last_item_added = next((p for p in catalog if p['id'] == cart[-1]['id']), None)
    if last_item_added:
        last_item_category = last_item_added.get("category")
        # Simple logic map for complementary categories
        complementary_map = {
            "Pantry": "Produce", "Produce": "Pantry",
            "Snacks": "Beverages", "Beverages": "Snacks",
            "Dairy": "Bakery"
        }
        if last_item_category in complementary_map:
            target_category = complementary_map[last_item_category]
            suggestions = [p for p in catalog if p.get("category") == target_category and p['id'] not in cart_ids]
            if suggestions:
                suggestion = random.choice(suggestions)
                return {
                    "text": f"People who buy {last_item_added['name']} also buy {suggestion['name']}. Would you like to add it?",
                    "item_to_add": suggestion['name']
                }

    # 2. Fallback to Seasonal Suggestions
    current_season = get_current_season()
    seasonal_suggestions = [p for p in catalog if p.get("season") == current_season and p['id'] not in cart_ids]
    if seasonal_suggestions:
        suggestion = random.choice(seasonal_suggestions)
        return {
            "text": f"It's {current_season}! How about some fresh {suggestion['name']}?",
            "item_to_add": suggestion['name']
        }

    return None

def get_substitute_suggestion(item_name, catalog):
    """
    Finds a substitute for an unavailable item by checking its pre-defined
    substitutes list in the product catalog.
    """
    # First, find the product that the user might have been referring to via an alias
    for product in catalog:
        if item_name.lower() in [alias.lower() for alias in product.get("aliases", [])]:
            # Now, find a substitute for that product
            substitute_ids = product.get("substitutes", [])
            if substitute_ids:
                # Get the first substitute ID and find the corresponding product
                substitute_product = next((p for p in catalog if p['id'] == substitute_ids[0]), None)
                if substitute_product:
                    return {
                        "text": f"We don't have {product['name']}, but we have {substitute_product['name']}. Add it instead?",
                        "item_to_add": substitute_product['name']
                    }
    return None


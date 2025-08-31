import json

def load_products(path="data/products.json"):
    """Loads the product catalog from a JSON file."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        # Return an empty list if the file doesn't exist or is invalid
        return []

# Load the catalog once when the module is imported for efficiency
CATALOG = load_products()

def search_product(query, min_price=None, max_price=None):
    """
    Searches the product catalog by query, now including a search of product aliases.
    Also supports filtering by a price range.
    The search is case-insensitive and prioritizes exact matches.
    """
    if not query:
        return []

    query = query.lower()
    results = []

    # --- Smart Search Logic ---
    # 1. Prioritize exact matches for higher accuracy
    for product in CATALOG:
        # Create a list of all possible names for the product, including aliases
        search_terms = [
            product.get("name", "").lower(),
            product.get("brand", "").lower()
        ] + [alias.lower() for alias in product.get("aliases", [])]
        
        if query in search_terms:
            # If an exact match is found, check if it fits the price range
            price = product.get("price")
            if (min_price is None or (price is not None and price >= min_price)) and \
               (max_price is None or (price is not None and price <= max_price)):
                results.append(product)

    # 2. If no exact matches are found, fall back to a partial match search
    if not results:
        for product in CATALOG:
            search_terms = [
                product.get("name", "").lower(),
                product.get("brand", "").lower()
            ] + [alias.lower() for alias in product.get("aliases", [])]

            if any(query in term for term in search_terms) and product not in results:
                price = product.get("price")
                if (min_price is None or (price is not None and price >= min_price)) and \
                   (max_price is None or (price is not None and price <= max_price)):
                    results.append(product)

    # Sort the final results by price to return the cheapest match first
    results.sort(key=lambda x: x.get("price", float('inf')))
    
    return results


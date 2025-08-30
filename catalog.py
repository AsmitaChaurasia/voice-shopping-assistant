import json

def load_products(path="data/products.json"):
    """
    Loads product data from a JSON file.
    Handles potential errors like the file not being found.
    """
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: The product catalog file was not found at {path}")
        return [] # Return an empty list to prevent crashes
    except json.JSONDecodeError:
        print(f"Error: The product catalog file at {path} is not a valid JSON.")
        return []

# Load the catalog once when the module is imported
CATALOG = load_products()

def search_product(query: str, min_price: float = None, max_price: float = None):
    """
    Searches the product catalog by keyword and optional price range.

    Args:
        query: The search term to match against product names and brands.
        min_price: The minimum price for filtering.
        max_price: The maximum price for filtering.

    Returns:
        A list of product dictionaries that match the criteria.
    """
    if not CATALOG:
        return [] # Return early if the catalog failed to load

    query = query.lower()
    results = []

    for product in CATALOG:
        # Check if the query matches the product name or brand
        name_match = query in product.get("name", "").lower()
        brand_match = query in product.get("brand", "").lower()

        if name_match or brand_match:
            price = product.get("price")
            
            # Price filtering logic
            price_match = True # Assume it matches by default
            if price is not None:
                if min_price is not None and price < min_price:
                    price_match = False
                if max_price is not None and price > max_price:
                    price_match = False
            
            if price_match:
                results.append(product)
                
    return results


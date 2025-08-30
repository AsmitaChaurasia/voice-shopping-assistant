cart = []

def add_to_cart(product, quantity=1):
    cart.append({"product": product, "quantity": quantity})

def view_cart():
    return cart

def clear_cart():
    cart.clear()

def cart_total():
    return sum(item["product"]["price"] * item["quantity"] for item in cart)

# core/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.models import User
from .models import FoodItem, CartItem, Order
import json # Used to store order items

# --- Authentication Views ---

def user_login(request):
    # --- ADDED: Check if user is already logged in ---
    if request.user.is_authenticated:
        # If logged in, send them straight to the menu
        return redirect('menu_list')
    # --- END ADDED BLOCK ---
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            # This redirect happens after a POST login
            return redirect('menu_list') 
        else:
            messages.error(request, "Invalid username or password.")
            
    # This renders the login form if the request is GET and the user is NOT authenticated
    return render(request, 'core/login.html')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('menu_list')  # Redirect to menu after login
        else:
            messages.error(request, "Invalid username or password.")
    return render(request, 'core/login.html')

@login_required
def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('user_login')

def user_register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        
        # Basic validation checks
        if password != password2:
            messages.error(request, "Passwords do not match.")
            return render(request, 'core/register.html', {'username': username})
        
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken.")
            return render(request, 'core/register.html', {'username': username})

        try:
            # Create the new user
            user = User.objects.create_user(username=username, password=password)
            user.save()
            
            # Log the user in immediately after successful registration
            login(request, user)
            messages.success(request, "Registration successful! Welcome to Smart Canteen.")
            return redirect('menu_list')
        
        except Exception as e:
            messages.error(request, f"An error occurred during registration: {e}")
            return render(request, 'core/register.html', {'username': username})
            
    return render(request, 'core/register.html')


# --- User Ordering Views ---

# 1. View Food Items (Menu)
def menu_list(request):
    # Filter by search query if present (Key Feature: View and search)
    query = request.GET.get('q')
    if query:
        food_items = FoodItem.objects.filter(name__icontains=query, is_available=True)
    else:
        food_items = FoodItem.objects.filter(is_available=True)
    
    return render(request, 'core/menu_list.html', {'food_items': food_items, 'query': query})

# 2. Add to Cart
@login_required
def add_to_cart(request, item_id):
    item = get_object_or_404(FoodItem, id=item_id)
    # Check if item is already in cart
    cart_item, created = CartItem.objects.get_or_create(
        user=request.user, 
        item=item,
        defaults={'quantity': 1}
    )
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    
    messages.success(request, f"'{item.name}' added to cart.")
    return redirect('menu_list')

# 3. View Cart and Checkout
@login_required
def view_cart(request):
    cart_items = CartItem.objects.filter(user=request.user)
    total = sum(item.get_total_price() for item in cart_items)
    return render(request, 'core/cart.html', {'cart_items': cart_items, 'total': total})

# 4. Place Order
@login_required
def place_order(request):
    cart_items = CartItem.objects.filter(user=request.user)
    if not cart_items:
        messages.error(request, "Your cart is empty.")
        return redirect('view_cart')

    # Prepare data for the Order model
    order_details = []
    total_amount = 0
    for item in cart_items:
        order_details.append({
            'name': item.item.name,
            'quantity': item.quantity,
            'price': float(item.item.price), # Convert Decimal to float for JSON
            'subtotal': float(item.get_total_price()),
        })
        total_amount += item.get_total_price()

    # Create the Order (Key Feature: Place order)
    new_order = Order.objects.create(
        user=request.user,
        items_json=json.dumps(order_details),
        total_amount=total_amount,
        status='Pending'
    )

    # Clear the cart
    cart_items.delete() 

    messages.success(request, f"Order #{new_order.id} placed successfully! Status: Pending.")
    return redirect('track_orders')

# 5. Track Orders (Key Feature: Track orders & Real-time updates)
@login_required
def track_orders(request):
    # Orders are ordered by most recent
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    
    # Simple logic for "real-time" update:
    # In a real system, you'd use Django Channels (WebSockets) for *true* real-time updates. 
    # Here, a user just refreshes to see the status change.

    # To display items, we must load the JSON
    for order in orders:
        order.parsed_items = json.loads(order.items_json)

    return render(request, 'core/track_orders.html', {'orders': orders})
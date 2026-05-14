import json
import uuid
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.db import models
from .models import User, Restaurant, FoodItem, Cart, Order, OrderItem, Category, ChatSession, ChatMessage
from .forms import UserRegistrationForm, RestaurantForm, FoodItemForm
from .decorators import role_required
from .chatbot import get_bot_response

# ---------- Helper ----------
def get_seller_restaurant(user):
    try:
        return Restaurant.objects.get(owner=user)
    except Restaurant.DoesNotExist:
        return None

# ---------- Auth ----------
def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password1'])
            user.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('menu')
    else:
        form = UserRegistrationForm()
    return render(request, 'register.html', {'form': form})

def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('menu')
        else:
            messages.error(request, 'Invalid credentials')
    return render(request, 'login.html')

def user_logout(request):
    logout(request)
    return redirect('login')

def home(request):
    return redirect('menu')

# ---------- Customer Views (only for customers) ----------
@login_required
def menu(request):
    # Redirect sellers and admins to their dashboards
    if request.user.role == 'seller':
        return redirect('seller_dashboard')
    if request.user.role == 'admin':
        return redirect('admin_dashboard')
    
    # For customers only
    restaurant = Restaurant.objects.first()
    if not restaurant:
        messages.error(request, 'Restaurant not configured. Contact admin.')
        return redirect('home')
    categories = Category.objects.all()
    items = restaurant.food_items.filter(is_available=True)
    category_id = request.GET.get('category')
    if category_id and category_id != 'all':
        items = items.filter(category_id=category_id)
    search_query = request.GET.get('q', '').strip()
    if search_query:
        items = items.filter(name__icontains=search_query)
    cart_count = Cart.objects.filter(user=request.user).aggregate(total=models.Sum('quantity'))['total'] or 0
    return render(request, 'customer/menu.html', {
        'items': items, 'categories': categories, 'selected_category': category_id,
        'search_query': search_query, 'delivery_time': 10, 'cart_count': cart_count
    })

@login_required
@role_required(['customer'])
def add_to_cart(request, item_id):
    item = get_object_or_404(FoodItem, id=item_id, is_available=True)
    cart_item, created = Cart.objects.get_or_create(user=request.user, food_item=item)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    messages.success(request, f'Added {item.name} to cart.')
    return redirect('menu')

@login_required
@role_required(['customer'])
def view_cart(request):
    cart_items = Cart.objects.filter(user=request.user)
    total = sum(item.total_price() for item in cart_items)
    return render(request, 'customer/cart.html', {'cart_items': cart_items, 'total': total, 'delivery_time': 10})

@login_required
@role_required(['customer'])
def update_cart(request, item_id):
    if request.method == 'POST':
        cart_item = get_object_or_404(Cart, id=item_id, user=request.user)
        qty = int(request.POST.get('quantity', 0))
        if qty > 0:
            cart_item.quantity = qty
            cart_item.save()
        else:
            cart_item.delete()
        return redirect('view_cart')

@login_required
@role_required(['customer'])
def checkout(request):
    cart_items = Cart.objects.filter(user=request.user)
    if not cart_items:
        return redirect('view_cart')
    total = sum(item.total_price() for item in cart_items)
    if request.method == 'POST':
        address = request.POST.get('address')
        payment_method = request.POST.get('payment_method')
        if not address:
            messages.error(request, 'Delivery address required.')
            return render(request, 'customer/checkout.html', {'cart_items': cart_items, 'total': total})
        restaurant = Restaurant.objects.first()
        payment_status = 'paid' if payment_method in ['card', 'upi'] else 'pending'
        order = Order.objects.create(
            user=request.user, restaurant=restaurant, total_amount=total,
            delivery_address=address, payment_method=payment_method,
            payment_status=payment_status,
            estimated_delivery_time=timezone.now() + timedelta(minutes=10)
        )
        for item in cart_items:
            OrderItem.objects.create(order=order, food_item=item.food_item,
                                     quantity=item.quantity, price=item.food_item.price)
        cart_items.delete()
        messages.success(request, f'Order placed! Estimated delivery in 10 min. Order #{order.id}')
        return redirect('order_history')
    return render(request, 'customer/checkout.html', {'cart_items': cart_items, 'total': total})

@login_required
@role_required(['customer'])
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'customer/order_history.html', {'orders': orders})

# ---------- Seller Views ----------
@login_required
@role_required(['seller'])
def seller_dashboard(request):
    restaurant = get_seller_restaurant(request.user)
    if not restaurant:
        return redirect('create_restaurant')
    orders = Order.objects.filter(restaurant=restaurant).order_by('-created_at')
    total_orders = orders.count()
    pending_orders = orders.filter(status='pending').count()
    return render(request, 'seller/dashboard.html', {
        'restaurant': restaurant, 'total_orders': total_orders,
        'pending_orders': pending_orders, 'orders': orders[:5]
    })

@login_required
@role_required(['seller'])
def create_restaurant(request):
    if Restaurant.objects.filter(owner=request.user).exists():
        return redirect('seller_dashboard')
    if request.method == 'POST':
        form = RestaurantForm(request.POST, request.FILES)
        if form.is_valid():
            restaurant = form.save(commit=False)
            restaurant.owner = request.user
            restaurant.save()
            messages.success(request, 'Restaurant created! Now you can add menu items.')
            return redirect('seller_dashboard')
    else:
        form = RestaurantForm()
    return render(request, 'seller/create_restaurant.html', {'form': form})

@login_required
@role_required(['seller'])
def manage_menu(request):
    restaurant = get_seller_restaurant(request.user)
    if not restaurant:
        return redirect('create_restaurant')
    items = restaurant.food_items.all()
    return render(request, 'seller/manage_menu.html', {'items': items, 'restaurant': restaurant})

@login_required
@role_required(['seller'])
def add_food(request):
    restaurant = get_seller_restaurant(request.user)
    if not restaurant:
        return redirect('create_restaurant')
    if request.method == 'POST':
        form = FoodItemForm(request.POST, request.FILES)
        if form.is_valid():
            food = form.save(commit=False)
            food.restaurant = restaurant
            food.save()
            messages.success(request, f'"{food.name}" added to menu.')
            return redirect('manage_menu')
    else:
        form = FoodItemForm()
    return render(request, 'seller/add_food.html', {'form': form})

@login_required
@role_required(['seller'])
def edit_food(request, item_id):
    restaurant = get_seller_restaurant(request.user)
    if not restaurant:
        return redirect('create_restaurant')
    food = get_object_or_404(FoodItem, id=item_id, restaurant=restaurant)
    if request.method == 'POST':
        form = FoodItemForm(request.POST, request.FILES, instance=food)
        if form.is_valid():
            form.save()
            messages.success(request, f'"{food.name}" updated.')
            return redirect('manage_menu')
    else:
        form = FoodItemForm(instance=food)
    return render(request, 'seller/edit_food.html', {'form': form, 'food': food})

@login_required
@role_required(['seller'])
def seller_orders(request):
    restaurant = get_seller_restaurant(request.user)
    if not restaurant:
        return redirect('create_restaurant')
    orders = Order.objects.filter(restaurant=restaurant).order_by('-created_at')
    return render(request, 'seller/orders.html', {'orders': orders})

@login_required
@role_required(['seller'])
def update_order_status(request, order_id):
    restaurant = get_seller_restaurant(request.user)
    if not restaurant:
        return redirect('create_restaurant')
    order = get_object_or_404(Order, id=order_id, restaurant=restaurant)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            order.save()
            messages.success(request, f'Order #{order.id} status updated to {order.get_status_display()}.')
        else:
            messages.error(request, 'Invalid status.')
    return redirect('seller_orders')

# ---------- Admin Views ----------
@login_required
@role_required(['admin'])
def admin_dashboard(request):
    total_users = User.objects.count()
    total_orders = Order.objects.count()
    total_restaurants = Restaurant.objects.count()
    return render(request, 'admin_panel/dashboard.html', {
        'total_users': total_users,
        'total_orders': total_orders,
        'total_restaurants': total_restaurants,
    })

@login_required
@role_required(['admin'])
def admin_users(request):
    users = User.objects.all().order_by('-date_joined')
    return render(request, 'admin_panel/users.html', {'users': users})

@login_required
@role_required(['admin'])
def admin_orders(request):
    orders = Order.objects.all().order_by('-created_at')
    return render(request, 'admin_panel/orders.html', {'orders': orders})

# ---------- Chat ----------
def chat_widget(request):
    return render(request, 'chat_widget.html')

@csrf_exempt
@require_http_methods(["POST"])
def chat_api(request):
    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
        session_id = data.get('session_id')
        if not user_message:
            return JsonResponse({'error': 'Empty message'}, status=400)
        if session_id:
            session, _ = ChatSession.objects.get_or_create(session_id=session_id)
        else:
            session_id = str(uuid.uuid4())
            session = ChatSession.objects.create(session_id=session_id)
        if request.user.is_authenticated and not session.user:
            session.user = request.user
            session.save()
        ChatMessage.objects.create(session=session, is_user=True, message=user_message)
        bot_reply = get_bot_response(user_message, user=request.user if request.user.is_authenticated else None)
        ChatMessage.objects.create(session=session, is_user=False, message=bot_reply)
        return JsonResponse({'reply': bot_reply, 'session_id': session.session_id})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
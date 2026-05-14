import re
from .models import Order

def get_bot_response(user_message, user=None):
    msg = user_message.lower().strip()

    if re.search(r'\b(hi|hello|hey|greetings)\b', msg):
        return "Hello! I'm Quick Bites AI assistant. How can I help you? 😊"
    if re.search(r'(delivery time|how long|when will i get|10 min)', msg):
        return "All orders are delivered within 10 minutes (guaranteed)! 🚀"
    if re.search(r'(menu|food items|what do you have)', msg):
        return "We have a variety of dishes including Burgers, Pizzas, Pastas, Salads, Drinks, and Desserts. Check out our 'Menu' page!"
    if re.search(r'(payment|pay|card|cash|upi)', msg):
        return "We accept Cash on Delivery, Credit/Debit Cards, and UPI (Google Pay, PhonePe, etc.)."
    if re.search(r'(order status|where is my order|track order)', msg):
        if user and user.is_authenticated:
            match = re.search(r'#?(\d+)', msg)
            if match:
                order_id = int(match.group(1))
                try:
                    order = Order.objects.get(id=order_id, user=user)
                    return f"Order #{order.id} is **{order.get_status_display()}**. Estimated delivery: {order.estimated_delivery_time.strftime('%I:%M %p') if order.estimated_delivery_time else '10 min from order placement'}."
                except Order.DoesNotExist:
                    return f"Order #{order_id} not found under your account."
            else:
                recent = Order.objects.filter(user=user).order_by('-created_at')[:3]
                if recent:
                    list_str = ", ".join([f"#{o.id} ({o.get_status_display()})" for o in recent])
                    return f"Your recent orders: {list_str}. To check a specific order, send 'order status #<number>'."
                else:
                    return "You have no orders yet. Would you like to browse our menu?"
        else:
            return "Please log in to check your order status."
    if re.search(r'(cancel|return|refund)', msg):
        return "You can cancel an order within 2 minutes of placing it. Contact support@quickbites.com."
    if re.search(r'(contact|support|help)', msg):
        return "Customer support: support@quickbites.com or +91-9876543210 (9 AM - 9 PM)."
    if re.search(r'(hours|open|timing)', msg):
        return "We are open daily from 8:00 AM to 11:00 PM."
    if re.search(r'\b(thanks|thank you|bye)\b', msg):
        return "You're welcome! Have a great day! 🍽️"
    return "I'm still learning! Could you rephrase your question? Or contact support for immediate help. 😊"
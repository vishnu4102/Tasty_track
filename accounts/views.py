from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.contrib.auth.hashers import make_password, check_password
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.contrib.auth import logout
from .models import CustomUser, MenuItem, Order, OrderItem, Payment
import json
from decimal import Decimal


# -------------------------
# Registration
# -------------------------
def register_view(request):
    if request.method == "POST":
        role = request.POST["role"]
        username = request.POST["username"]
        password = request.POST["password"]
        confirm_password = request.POST["confirm_password"]

        if password != confirm_password:
            return HttpResponse("Passwords do not match!")

        if CustomUser.objects.filter(username=username).exists():
            return HttpResponse("Username already exists!")

        # Initialize optional fields
        name = phone = address = mobile = location_of_work = restaurant_name = restaurant_address = None

        # Assign based on role
        if role == "user":
            name = request.POST.get("name")
            phone = request.POST.get("phone")
            address = request.POST.get("address")
        elif role == "delivery":
            name = request.POST.get("name")
            mobile = request.POST.get("mobile")
            location_of_work = request.POST.get("location_of_work")
        elif role == "restaurant":
            restaurant_name = request.POST.get("restaurant_name")
            restaurant_address = request.POST.get("restaurant_address")

        CustomUser.objects.create(
            username=username,
            password=make_password(password),
            role=role,
            name=name,
            phone=phone,
            address=address,
            mobile=mobile,
            location_of_work=location_of_work,
            restaurant_name=restaurant_name,
            restaurant_address=restaurant_address,
        )
        return redirect("login")

    return render(request, "register.html")


# -------------------------
# Login / Logout
# -------------------------
def login_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        try:
            user = CustomUser.objects.get(username=username)

            # Use the model method instead of the function
            if user.check_password(password):
                # Set session
                request.session["username"] = user.username
                request.session["role"] = user.role

                # Redirect based on role
                if user.role == "user":
                    return redirect("user_home")
                elif user.role == "restaurant":
                    return redirect("restaurant_home")
                else:
                    return redirect("delivery_home")
            else:
                return HttpResponse("Invalid credentials!")

        except CustomUser.DoesNotExist:
            return HttpResponse("Invalid credentials!")

    return render(request, "login.html")


def logout_view(request):
    # Clear session and logout
    logout(request)
    return redirect("login")

# -------------------------
# Home Pages
# -------------------------
def user_home(request):
    if request.session.get("role") != "user":
        return redirect("login")

    user = get_object_or_404(CustomUser, username=request.session["username"], role="user")
    restaurants = CustomUser.objects.filter(role="restaurant")
    orders = Order.objects.filter(user=user).order_by("-created_at")

    return render(request, "user_home.html", {
        "username": user.username,
        "restaurants": restaurants,
        "orders": orders,
    })


def restaurant_home(request):
    if request.session.get("role") != "restaurant":
        return redirect("login")

    restaurant = get_object_or_404(CustomUser, username=request.session["username"], role="restaurant")
    return render(request, "restaurant_home.html", {"restaurant": restaurant})


def delivery_home(request):
    if request.session.get("role") != "delivery":
        return redirect("login")

    delivery_user = get_object_or_404(CustomUser, username=request.session["username"], role="delivery")
    orders = Order.objects.filter(delivery_boy=delivery_user).order_by("-created_at")

    return render(request, "delivery_home.html", {
        "username": delivery_user.username,
        "orders": orders,
    })


def home_page(request):
    return render(request, "home.html")


# -------------------------
# Restaurants & Menu
# -------------------------
def restaurant_list(request):
    restaurants = CustomUser.objects.filter(role="restaurant")
    return render(request, "restaurant_list.html", {"restaurants": restaurants})


def restaurant_menu(request, restaurant_id):
    restaurant = get_object_or_404(CustomUser, id=restaurant_id, role="restaurant")
    items = MenuItem.objects.filter(restaurant=restaurant, available=True)

    if request.method == "POST" and request.session.get("role") == "user":
        cart = {}
        for item in items:
            qty = int(request.POST.get(f"item_{item.id}", 0))
            if qty > 0:
                cart[str(item.id)] = qty

        if cart:
            request.session["cart"] = cart
            request.session["restaurant_id"] = restaurant.id
            return redirect("delivery_info")

    return render(request, "restaurant_menu.html", {
        "restaurant": restaurant,
        "items": items,
    })


# -------------------------
# Menu Management (Restaurant)
# -------------------------
def menu_list(request):
    if request.session.get("role") != "restaurant":
        return redirect("login")

    restaurant = get_object_or_404(CustomUser, username=request.session["username"])
    items = MenuItem.objects.filter(restaurant=restaurant)
    return render(request, "menu_list.html", {"items": items})


def add_menu_item(request):
    if request.session.get("role") != "restaurant":
        return redirect("login")

    if request.method == "POST":
        restaurant = get_object_or_404(CustomUser, username=request.session["username"])
        MenuItem.objects.create(
            restaurant=restaurant,
            name=request.POST["name"],
            description=request.POST.get("description", ""),
            price=request.POST["price"],
            available="available" in request.POST,
            image=request.FILES.get("image"),
        )
        return redirect("menu_list")

    return render(request, "menu_form.html")


def update_menu_item(request, pk):
    if request.session.get("role") != "restaurant":
        return redirect("login")

    restaurant = get_object_or_404(CustomUser, username=request.session["username"])
    item = get_object_or_404(MenuItem, id=pk, restaurant=restaurant)

    if request.method == "POST":
        item.name = request.POST["name"]
        item.description = request.POST.get("description", "")
        item.price = request.POST["price"]
        item.available = "available" in request.POST
        if request.FILES.get("image"):
            item.image = request.FILES.get("image")
        item.save()
        return redirect("menu_list")

    return render(request, "menu_form.html", {"item": item})


def delete_menu_item(request, pk):
    if request.session.get("role") != "restaurant":
        return redirect("login")

    restaurant = get_object_or_404(CustomUser, username=request.session["username"])
    item = get_object_or_404(MenuItem, id=pk, restaurant=restaurant)
    item.delete()
    return redirect("menu_list")


# -------------------------
# Orders
# -------------------------
def place_order(request, restaurant_id):
    if request.method == "POST" and request.session.get("role") == "user":
        restaurant = get_object_or_404(CustomUser, pk=restaurant_id, role="restaurant")
        user = get_object_or_404(CustomUser, username=request.session["username"])

        order = Order.objects.create(user=user, restaurant=restaurant)

        # Add items
        for key, value in request.POST.items():
            if key.startswith("item_") and int(value) > 0:
                item_id = key.split("_")[1]
                menu_item = get_object_or_404(MenuItem, pk=item_id, restaurant=restaurant)
                OrderItem.objects.create(order=order, menu_item=menu_item, quantity=int(value))

        # Assign delivery boy automatically
        delivery_boy = CustomUser.objects.filter(role="delivery").first()
        if delivery_boy:
            order.delivery_boy = delivery_boy
            order.save()

        return JsonResponse({"success": True, "order_id": order.id})

    return JsonResponse({"error": "Invalid request"}, status=400)


def update_order_status(request, order_id):
    if request.method == "POST" and request.session.get("role") == "restaurant":
        restaurant = get_object_or_404(CustomUser, username=request.session["username"], role="restaurant")
        order = get_object_or_404(Order, pk=order_id, restaurant=restaurant)
        data = json.loads(request.body)
        new_status = data.get("status")
        if new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            order.save()
            return JsonResponse({"success": True, "new_status": order.status})
        return JsonResponse({"error": "Invalid status"}, status=400)
    return JsonResponse({"error": "Unauthorized"}, status=403)


def restaurant_orders_view(request):
    if request.session.get("role") != "restaurant":
        return redirect("login")

    restaurant = get_object_or_404(CustomUser, username=request.session["username"], role="restaurant")
    orders = Order.objects.filter(restaurant=restaurant).order_by("-created_at")

    return render(request, "restaurant_orders.html", {
        "orders": orders,
        "status_choices": Order.STATUS_CHOICES,
    })


def delivery_info(request):
    if request.session.get("role") != "user":
        return redirect("login")

    restaurant_id = request.session.get("restaurant_id")
    cart = request.session.get("cart")
    if not restaurant_id or not cart:
        return redirect("user_home")

    restaurant = get_object_or_404(CustomUser, id=restaurant_id, role="restaurant")
    user = get_object_or_404(CustomUser, username=request.session['username'])

    if request.method == "POST":
        pnr = request.POST['pnr_number']
        train = request.POST['train_number']
        coach = request.POST['coach_number']
        seat = request.POST['seat_number']

        # Create the order
        order = Order.objects.create(
            user=user,
            restaurant=restaurant,
            pnr_number=pnr,
            train_number=train,
            coach_number=coach,
            seat_number=seat
        )

        # Add items
        for item_id, qty in cart.items():
            menu_item = get_object_or_404(MenuItem, pk=item_id, restaurant=restaurant)
            OrderItem.objects.create(order=order, menu_item=menu_item, quantity=qty)

        # ✅ Auto-assign delivery boy immediately
        delivery_boy = CustomUser.objects.filter(role="delivery").first()
        if delivery_boy:
            order.delivery_boy = delivery_boy
            order.save()

        # Clear session cart
        del request.session['cart']
        del request.session['restaurant_id']

        # ✅ Redirect to Payment page instead of user_home
        return redirect("payment", order_id=order.id)

    return render(request, 'delivery_info.html', {'restaurant': restaurant})



@require_POST
def update_delivery_status(request, order_id):
    if request.session.get("role") != "delivery":
        return redirect("login")

    delivery_user = get_object_or_404(CustomUser, username=request.session["username"], role="delivery")
    order = get_object_or_404(Order, id=order_id, delivery_boy=delivery_user)

    new_status = request.POST.get("status")
    if new_status in dict(Order.STATUS_CHOICES):
        order.status = new_status
        order.save()

    return redirect("delivery_home")


# -------------------------
# Payment Views
# -------------------------
def payment_view(request, order_id):
    order = get_object_or_404(Order, id=order_id, user__username=request.session.get("username"))
    total_amount = sum(item.get_total_price() for item in order.items.all())

    payment, created = Payment.objects.get_or_create(
        order=order,
        defaults={
            "amount": Decimal(total_amount),
            "qr_code_url": "https://dummyimage.com/250x250/000/fff.png&text=UPI+QR"
        },
    )
    return render(request, "payment.html", {"order": order, "payment": payment, "total_amount": total_amount})



def payment_confirm(request, order_id):
    order = get_object_or_404(Order, id=order_id, user__username=request.session.get("username"))
    if hasattr(order, "payment"):
        order.payment.status = "success"
        order.payment.save()
        order.status = "preparing"
        order.save()
        messages.success(request, "Payment successful! Your order is being prepared.")
    return redirect("user_home")
def payment_confirm(request, order_id):
    # Get the order for the logged-in user
    order = get_object_or_404(Order, id=order_id, user__username=request.session.get("username"))

    if hasattr(order, "payment"):  
        # Mark payment as successful
        order.payment.status = "success"
        order.payment.save()

        # Update order status
        order.status = "preparing"
        order.save()

        # Show success message
        messages.success(request, "✅ Payment successful! Your order has been placed and is being prepared.")

    # Redirect user to home
    return redirect("user_home")

def set_password(self, raw_password):
        self.password = make_password(raw_password)
        self.save()

def check_password(self, raw_password):
        return check_password(raw_password, self.password)

def _str_(self):
        return self.username

from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.models import User
from .models import Product, Order, OrderItem

def home(request):
    products = Product.objects.all().order_by("-created_at")
    return render(request, "shop/home.html", {"products": products})

def product_detail(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    return render(request, "shop/product_detail.html", {"product": product})

def _cart_data(request):
    cart = request.session.get("cart", {})
    items, total = [], Decimal("0.00")
    for product_id, quantity in cart.items():
        product = Product.objects.filter(pk=product_id).first()
        if product:
            line_total = product.price * quantity
            items.append({"product": product, "quantity": quantity, "line_total": line_total})
            total += line_total
    return items, total

def cart(request):
    items, total = _cart_data(request)
    return render(request, "shop/cart.html", {"items": items, "total": total})

def add_to_cart(request, product_id):
    if request.method != "POST":
        return redirect("home")
    product = get_object_or_404(Product, pk=product_id)
    cart_items = request.session.get("cart", {})
    current = int(cart_items.get(str(product_id), 0))
    if current < product.stock:
        cart_items[str(product_id)] = current + 1
        request.session["cart"] = cart_items
        messages.success(request, f"{product.name} added to cart.")
    else:
        messages.error(request, "Sorry, available stock limit reached.")
    return redirect("cart")

def update_cart(request, product_id):
    if request.method == "POST":
        product = get_object_or_404(Product, pk=product_id)
        try:
            quantity = int(request.POST.get("quantity", "1"))
        except ValueError:
            quantity = 1
        cart_items = request.session.get("cart", {})
        if quantity <= 0:
            cart_items.pop(str(product_id), None)
        elif quantity <= product.stock:
            cart_items[str(product_id)] = quantity
        else:
            messages.error(request, f"Only {product.stock} item(s) available.")
        request.session["cart"] = cart_items
    return redirect("cart")

def remove_from_cart(request, product_id):
    if request.method == "POST":
        cart_items = request.session.get("cart", {})
        cart_items.pop(str(product_id), None)
        request.session["cart"] = cart_items
    return redirect("cart")

@login_required
def checkout(request):
    items, total = _cart_data(request)
    if not items:
        messages.info(request, "Your cart is empty.")
        return redirect("home")
    if request.method == "POST":
        full_name = request.POST.get("full_name", "").strip()
        address = request.POST.get("address", "").strip()
        phone = request.POST.get("phone", "").strip()
        if not full_name or not address or not phone:
            messages.error(request, "Please complete all delivery details.")
            return render(request, "shop/checkout.html", {"items": items, "total": total})
        with transaction.atomic():
            # Lock and recheck stock before creating the order.
            locked_products = {}
            for entry in items:
                p = Product.objects.select_for_update().get(pk=entry["product"].pk)
                if p.stock < entry["quantity"]:
                    messages.error(request, f"Not enough stock for {p.name}. Please update your cart.")
                    return redirect("cart")
                locked_products[p.pk] = p
            order = Order.objects.create(
                user=request.user, full_name=full_name, address=address,
                phone=phone, total=total
            )
            for entry in items:
                p = locked_products[entry["product"].pk]
                qty = entry["quantity"]
                OrderItem.objects.create(order=order, product=p, quantity=qty, price=p.price)
                p.stock -= qty
                p.save(update_fields=["stock"])
        request.session["cart"] = {}
        messages.success(request, f"Order #{order.pk} placed successfully!")
        return redirect("my_orders")
    return render(request, "shop/checkout.html", {"items": items, "total": total})

@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).prefetch_related("items__product").order_by("-created_at")
    return render(request, "shop/orders.html", {"orders": orders})

def register(request):
    if request.user.is_authenticated:
        return redirect("home")
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        if not username or not password:
            messages.error(request, "Username and password are required.")
        elif User.objects.filter(username=username).exists():
            messages.error(request, "That username is already taken.")
        else:
            user = User.objects.create_user(username=username, email=email, password=password)
            login(request, user)
            messages.success(request, "Account created. Welcome!")
            return redirect("home")
    return render(request, "shop/register.html")

def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")
    if request.method == "POST":
        username = request.POST.get("username", "")
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect("home")
        messages.error(request, "Invalid username or password.")
    return render(request, "shop/login.html")

def logout_view(request):
    if request.method == "POST":
        logout(request)
    return redirect("home")

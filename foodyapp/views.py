from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import auth, messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .views import *
from .models import Product, Cart,Order,OrderItem


# ===================== BASIC PAGES =====================

def index(request):
    return render(request, 'index.html')


def about(request):
    return render(request, 'about.html')


def contact(request):
    return render(request, 'contact.html')


def menu(request):
    pros = Product.objects.all()
    return render(request, 'menu.html', {'pros': pros})


# ===================== AUTH =====================

def login(request):
    if request.method == 'POST':
        un = request.POST['uname']
        pw = request.POST['pass1']

        user = auth.authenticate(username=un, password=pw)

        if user is not None:
            auth.login(request, user)
            messages.success(request, "Login successful ✅")
            return redirect('/')
        else:
            messages.error(request, "Invalid username or password ❌")
            return redirect('/login/')

    return render(request, 'login.html')


def logout(request):
    auth.logout(request)
    messages.success(request, "Logged out successfully 👋")
    return redirect('/')


def register(request):
    if request.method == 'POST':
        fn = request.POST['fname']
        ln = request.POST['lname']
        em = request.POST['email']
        un = request.POST['uname']
        p1 = request.POST['pass1']
        p2 = request.POST['pass2']

        if p1 != p2:
            messages.error(request, "Passwords do not match ❌")
            return redirect('/register/')

        if User.objects.filter(username=un).exists():
            messages.error(request, "Username already exists ❌")
            return redirect('/register/')

        if User.objects.filter(email=em).exists():
            messages.error(request, "Email already exists ❌")
            return redirect('/register/')

        User.objects.create_user(
            first_name=fn,
            last_name=ln,
            email=em,
            username=un,
            password=p1
        )

        messages.success(request, "Account created successfully 🎉")
        return redirect('/login/')

    return render(request, 'register.html')


# ===================== CART =====================

@login_required(login_url='/login/')
def add_to_cart(request, pid):
    product = get_object_or_404(Product, pid=pid)

    Cart.objects.create(
        user=request.user,
        product=product
    )

    messages.success(request, "Donut added to cart 🍩")
    return redirect('/menu/')


@login_required(login_url='/login/')
def cart(request):
    items = Cart.objects.filter(user=request.user)

    if not items.exists():
        return render(request, 'cart.html', {'empty': True})

    return render(request, 'cart.html', {'items': items})


@login_required(login_url='/login/')
def remove_from_cart(request, cid):
    item = get_object_or_404(Cart, id=cid, user=request.user)
    item.delete()

    messages.success(request, "Item removed from cart ❌")
    return redirect('/cart/')

@login_required(login_url='/login/')
def checkout(request):
    items = Cart.objects.filter(user=request.user)

    if not items.exists():
        messages.error(request, "Your cart is empty ❌")
        return redirect('/cart/')

    total = sum(item.product.pprice for item in items)

    if request.method == "POST":
        items.delete()
        messages.success(request, "Order placed successfully 🎉")
        return redirect('/')

    return render(request, 'checkout.html', {
        'items': items,
        'total': total
    })
    from .models import Order, OrderItem

@login_required(login_url='/login/')
def place_order(request):
    cart_items = Cart.objects.filter(user=request.user)

    if not cart_items.exists():
        messages.error(request, "Your cart is empty ❌")
        return redirect('/cart/')

    total = sum(item.product.pprice for item in cart_items)

    if request.method == "POST":
        address = request.POST.get("address")
        mobile = request.POST.get("mobile")
        payment = request.POST.get("payment")

        order = Order.objects.create(
            user=request.user,
            total_amount=total + 50,
            address=address,
            mobile=mobile,
            payment_method=payment
        )

        # Create OrderItems
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                price=item.product.pprice
            )

        # Clear cart
        cart_items.delete()

        messages.success(request, "Order placed successfully 🎉🍩")
        return redirect('/')

    return redirect('/checkout/')


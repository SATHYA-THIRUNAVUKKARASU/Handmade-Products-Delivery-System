from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import HttpResponse

from .models import Product, Cart, Order

# ================= HOME =================
def home(request):
    products = Product.objects.all()
    return render(request, 'home.html', {'products': products})


# ================= REGISTER =================
def register(request):
    if request.method == "POST":
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        if password1 != password2:
            messages.error(request, "Passwords do not match")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('register')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password1
        )
        user.save()
        return redirect('login')

    return render(request, 'register.html')


# ================= LOGIN =================
def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, "Invalid login")
            return redirect('login')

    return render(request, 'login.html')


# ================= LOGOUT =================
def logout_view(request):
    logout(request)
    return redirect('home')


# ================= PRODUCT =================
def product_detail(request, id):
    product = get_object_or_404(Product, id=id)
    return render(request, 'product_detail.html', {'product': product})


def product_list(request):
    products = Product.objects.all()
    return render(request, 'product_list.html', {'products': products})


# ================= CART =================
@login_required(login_url='login')
def add_to_cart(request, id):
    product = get_object_or_404(Product, id=id)

    cart_item = Cart.objects.filter(user=request.user, product=product).first()

    if cart_item:
        cart_item.quantity += 1
        cart_item.save()
    else:
        Cart.objects.create(
            user=request.user,
            product=product,
            quantity=1
        )

    return redirect('cart')


@login_required(login_url='login')
def cart(request):
    items = Cart.objects.filter(user=request.user)
    total = 0
    for i in items:
        total += i.product.price * i.quantity

    return render(request, 'cart.html', {
        'items': items,
        'total': total
    })


@login_required(login_url='login')
def remove_from_cart(request, id):
    item = get_object_or_404(Cart, id=id, user=request.user)
    item.delete()
    return redirect('cart')


# ================= CHECKOUT =================
@login_required(login_url='login')
def checkout(request):
    items = Cart.objects.filter(user=request.user)

    if not items.exists():
        return redirect('cart')

    total = 0
    for i in items:
        total += i.product.price * i.quantity

    if request.method == 'POST':
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')

        order = Order.objects.create(
            user=request.user,
            name=name,
            phone=phone,
            address=address,
            total_amount=total
        )

        items.delete()
        return redirect('my_orders')

    return render(request, 'checkout.html', {'total': total})


# ================= MY ORDERS =================
@login_required(login_url='login')
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-id')
    return render(request, "my_orders.html", {"orders": orders})


# ================= BILL PAGE (SINGLE PRODUCT) =================
@login_required(login_url='login')
def bill_page(request, id):
    product = get_object_or_404(Product, id=id)

    if request.method == "POST":
        name = request.POST.get("name")
        phone = request.POST.get("phone")
        address = request.POST.get("address")

        order = Order.objects.create(
            user=request.user,
            name=name,
            phone=phone,
            address=address,
            total_amount=product.price
        )

        return render(request, "bill.html", {
            "product": product,
            "name": name,
            "phone": phone,
            "address": address,
            "order": order
        })

    return render(request, "checkout.html", {"product": product})


# ================= PDF BILL DOWNLOAD =================
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

@login_required(login_url='login')
def download_bill(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Order_{order.id}.pdf"'

    doc = SimpleDocTemplate(response, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("Craftbila - Order Bill", styles['Title']))
    elements.append(Spacer(1, 20))

    elements.append(Paragraph(f"Order ID: {order.id}", styles['Normal']))
    elements.append(Paragraph(f"Name: {order.name}", styles['Normal']))
    elements.append(Paragraph(f"Phone: {order.phone}", styles['Normal']))
    elements.append(Paragraph(f"Address: {order.address}", styles['Normal']))
    elements.append(Paragraph(f"Total Amount: ₹ {order.total_amount}", styles['Normal']))

    doc.build(elements)
    return response

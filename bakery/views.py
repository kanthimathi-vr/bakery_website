

# Create your views here.
# bakery/views.py

from django.shortcuts import render

def home(request):
    return render(request, 'bakery/home.html')

def about(request):
    return render(request, 'bakery/about.html')

def blog(request):
    return render(request, 'bakery/blog.html')

def contact(request):
    return render(request, 'bakery/contact.html')

from .models import Category  # assuming you have Category model

def products_view(request):
    categories = Category.objects.all()  # get all categories
    return render(request, 'bakery/categories.html', {'categories': categories})


from django.shortcuts import render, get_object_or_404, redirect
from .models import Product, Category

# Homepage - list of all categories
def product_categories(request):
    categories = Category.objects.all()
    return render(request, 'bakery/categories.html', {'categories': categories})

from django.shortcuts import render, get_object_or_404
from .models import Category, Product
from django.db.models import Q

def category_products(request, category_name):
    category = get_object_or_404(Category, name__iexact=category_name)  # Case-insensitive match
    products = Product.objects.filter(category=category)
    return render(request, 'bakery/category_products.html', {
        'category': category,
        'products': products,
    })



# Product detail page with 'Add to Cart'
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    # Suggestion: Show other products in the same category
    suggestions = Product.objects.filter(category=product.category).exclude(id=product.id)[:4]
    return render(request, 'bakery/product_detail.html', {
        'product': product,
        'suggestions': suggestions
    })

# views.py

def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        cart[str(product_id)]['quantity'] += 1
    else:
        cart[str(product_id)] = {
            'name': product.name,
            'price': float(product.price),
            'image': product.image.url,
            'quantity': 1
        }

    request.session['cart'] = cart
    request.session.modified = True  # ✅ this ensures the session is saved

    return redirect('cart_view')


from django.shortcuts import render, redirect, get_object_or_404
from .models import Product
from django.contrib.auth.decorators import login_required

# @login_required
def cart_view(request):
    session_cart = request.session.get('cart', {})
    cart_items = []
    total = 0

    for product_id_str, item_data in session_cart.items():
        try:
            product = Product.objects.get(id=product_id_str)
            quantity = item_data['quantity']
            subtotal = product.price * quantity
            total += subtotal

            cart_items.append({
                'product': product,
                'quantity': quantity,
                'subtotal': subtotal,
            })
        except Product.DoesNotExist:
            continue  # Skip if product was deleted

    return render(request, 'bakery/cart.html', {
        'cart_items': cart_items,
        'total': total
    })

from django.shortcuts import redirect

def update_cart(request, product_id):
    if request.method == 'POST':
        cart = request.session.get('cart', {})
        product_id_str = str(product_id)

        if product_id_str in cart:
            quantity = int(request.POST.get('quantity', 1))
            if quantity > 0:
                cart[product_id_str]['quantity'] = quantity
            else:
                # Remove if quantity set to zero or less
                cart.pop(product_id_str)
            
            request.session['cart'] = cart
            request.session.modified = True

    return redirect('cart_view')


def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    product_id_str = str(product_id)
    if product_id_str in cart:
        cart.pop(product_id_str)
        request.session['cart'] = cart
        request.session.modified = True
    return redirect('cart_view')



from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
def login_view(request):
    if request.method == 'POST':
        email = request.POST['email']  # matches your form input name
        password = request.POST['password']

        # If you authenticate by username, you need to find the username for this email first
        from django.contrib.auth import get_user_model
        User = get_user_model()

        try:
            user_obj = User.objects.get(email=email)
            user = authenticate(request, username=user_obj.username, password=password)
        except User.DoesNotExist:
            user = None

        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            return render(request, 'bakery/login.html', {'error': 'Invalid credentials'})

    return render(request, 'bakery/login.html')


from django.contrib.auth.models import User
from django.contrib import messages


def register_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, 'bakery/register.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken.")
            return render(request, 'bakery/register.html')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return render(request, 'bakery/register.html')

        user = User.objects.create_user(username=username, email=email, password=password)
        user.save()
        messages.success(request, "Account created successfully. Please log in.")
        return redirect('login')

    return render(request, 'bakery/register.html')

from django.contrib.auth.forms import PasswordResetForm
from django.contrib.auth.views import PasswordResetView
from django.urls import reverse_lazy
from django.views.generic import TemplateView

class CustomPasswordResetView(PasswordResetView):
    template_name = 'bakery/password_reset.html'
    success_url = reverse_lazy('password_reset_done')
    email_template_name = 'bakery/password_reset_email.html'
    subject_template_name = 'bakery/password_reset_subject.txt'

class PasswordResetDoneView(TemplateView):
    template_name = 'bakery/password_reset_done.html'


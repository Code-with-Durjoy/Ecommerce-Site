from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Product, CartItem, Order, Category
from .forms import ProductForm, CategoryForm
from django.db.models import Q

# ------------------------
# Helper function: Check if user is admin
# ------------------------
def is_admin(user):
    return user.is_staff or user.is_superuser

# ------------------------
# Product List & Details
# ------------------------
def product_list(request):
    products = Product.objects.filter(available=True)
    return render(request, 'shop/product_list.html', {'products': products})

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'shop/product_detail.html', {'product': product})

# ------------------------
# Cart Functions
# ------------------------
from django.contrib.auth.decorators import login_required

# ------------------------
# Cart Functions
# ------------------------
@login_required(login_url='login')
def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    cart_item, created = CartItem.objects.get_or_create(
        user=request.user, product=product, ordered=False
    )
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    return redirect('cart_detail')

@login_required(login_url='login')
def remove_from_cart(request, pk):
    cart_item = get_object_or_404(CartItem, pk=pk, user=request.user, ordered=False)
    cart_item.delete()
    return redirect('cart_detail')

@login_required(login_url='login')
def cart_detail(request):
    cart_items = CartItem.objects.filter(user=request.user, ordered=False)
    total = sum([item.product.price * item.quantity for item in cart_items])
    return render(request, 'shop/cart_detail.html', {'cart_items': cart_items, 'total': total})

@login_required(login_url='login')
def checkout(request):
    cart_items = CartItem.objects.filter(user=request.user, ordered=False)
    total = sum([item.product.price * item.quantity for item in cart_items])
    order = Order.objects.create(user=request.user, total=total)
    order.items.set(cart_items)
    cart_items.update(ordered=True)
    return render(request, 'shop/order_success.html', {'order': order})

@login_required(login_url='login')
def update_cart(request, pk):
    item = get_object_or_404(CartItem, pk=pk, user=request.user, ordered=False)

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "increase":
            item.quantity += 1
            item.save()
        elif action == "decrease":
            if item.quantity > 1:
                item.quantity -= 1
                item.save()
            else:
                item.delete()

    return redirect('cart_detail')  # <- must redirect to URL name, not template



# ------------------------
# Category & Search
# ------------------------
def category_products(request, slug):
    category = get_object_or_404(Category, slug=slug)
    products = category.products.filter(available=True)
    return render(request, 'shop/category_products.html', {'category': category, 'products': products})

def category_list(request):
    categories = Category.objects.all()
    return render(request, 'shop/category_list.html', {'categories': categories})


def search_products(request):
    query = request.GET.get('q', '')
    category_slug = request.GET.get('category', '')

    products = Product.objects.filter(available=True)
    if query:
        products = products.filter(name__icontains=query)
    if category_slug:
        products = products.filter(category__slug=category_slug)

    categories = Category.objects.all()





    # Admin can see all products/categories
    if request.user.is_staff:
        all_products = Product.objects.all()
        all_categories = Category.objects.all()
        return render(request, 'shop/search_results.html', {
            'products': products,
            'categories': categories,
            'query': query,
            'category_slug': category_slug,
            'all_products': all_products,
            'all_categories': all_categories
        })
    
    # Normal users see only available products
    return render(request, 'shop/search_results.html', {
        'products': products,
        'categories': categories,
        'query': query,
        'category_slug': category_slug
    })


# ------------------------
# Admin Dashboard
# ------------------------
@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    products = Product.objects.all()
    categories = Category.objects.all()
    return render(request, 'shop/admin_dashboard.html', {
        'products': products,
        'categories': categories
    })

# ------------------------
# Add Category
# ------------------------
@login_required
@user_passes_test(is_admin)
def add_category(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('admin_dashboard')
    else:
        form = CategoryForm()
    return render(request, 'shop/add_category.html', {'form': form})

# ------------------------
# Add Product
# ------------------------
@login_required
@user_passes_test(is_admin)
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('admin_dashboard')
    else:
        form = ProductForm()
    return render(request, 'shop/add_product.html', {'form': form})

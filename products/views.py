from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Product
from orders.models import Order
from .forms import ProductForm
from cart.forms import CartAddProductForm
from django.db.models import Count, Sum

# Buyer Views (Read-only access to all products)
def product_list(request):
    """View all products for buyers"""
    products = Product.objects.filter(is_active=True)
    categories = Product.objects.values_list('category', flat=True).distinct().exclude(category__isnull=True).exclude(category='').order_by('category')

    # Search functionality
    query = request.GET.get('q', '')
    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(supplier__username__icontains=query)
        )

    # Filter by category
    category = request.GET.get('category')
    if category:
        products = products.filter(category=category)

    # Sort by price
    sort = request.GET.get('sort')
    if sort == 'price_low':
        products = products.order_by('price')
    elif sort == 'price_high':
        products = products.order_by('-price')
    elif sort == 'newest':
        products = products.order_by('-created_at')

    context = {
        'products': products,
        'categories': categories,
        'query': query,
        'selected_category': category,
        'sort': sort,
    }
    return render(request, 'products/product_list.html', context)

def product_detail(request, pk):
    """View product details for buyers"""
    """View product details for buyers"""
    product = get_object_or_404(Product, pk=pk, is_active=True)
    cart_product_form = CartAddProductForm(max_quantity=product.stock)
    context = {
        'product': product,
        'cart_product_form': cart_product_form,
    }
    return render(request, 'products/product_detail.html', context)


from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from products.models import Product
from .cart import Cart
from .forms import CartAddProductForm

from django.contrib import messages

@require_POST
def cart_add(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    form = CartAddProductForm(request.POST)
    if form.is_valid():
        cd = form.cleaned_data
        quantity = cd['quantity']
        update = cd['update']
        
        # Check current cart quantity
        current_quantity = cart.cart.get(str(product.id), {}).get('quantity', 0)
        
        # Calculate proposed total quantity
        if update:
            proposed_quantity = quantity
        else:
            proposed_quantity = current_quantity + quantity
            
        if proposed_quantity > product.stock:
            messages.error(request, f'Cannot add {quantity} items. Only {product.stock} in stock. You already have {current_quantity} in cart.')
            # Redirect back to where they came from if possible, or cart
            return redirect('cart:cart_detail')
            
        cart.add(product=product,
                 quantity=quantity,
                 update_quantity=update)
    messages.success(request, 'Added to cart successfully.')
    
    # Redirect to the previous page (e.g. product list or detail)
    referer = request.META.get('HTTP_REFERER')
    if referer:
        # Avoid redirect loop if referer is the add url itself (unlikely but safe to check)
        return redirect(referer)
        
    return redirect('cart:cart_detail')

def cart_remove(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    return redirect('cart:cart_detail')

def cart_detail(request):
    cart = Cart(request)
    for item in cart:
        item['update_quantity_form'] = CartAddProductForm(
            initial={'quantity': item['quantity'], 'update': True},
            max_quantity=item['product'].stock
        )
    return render(request, 'cart/detail.html', {'cart': cart})

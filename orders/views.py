from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from products.models import Product
from .models import Order
from .forms import OrderForm, OrderStatusForm

# Buyer Views
@login_required
def buyer_orders(request):
    """Buyer order history"""
    if request.user.role != 'buyer':
        messages.error(request, 'Access denied. Buyer account required.')
        return redirect('home')

    orders = Order.objects.filter(buyer=request.user)
    context = {'orders': orders}
    return render(request, 'orders/buyer_orders.html', context)

@login_required
def place_order(request, product_id):
    """Place order for a product"""
    if request.user.role != 'buyer':
        messages.error(request, 'Access denied. Buyer account required.')
        return redirect('home')

    product = get_object_or_404(Product, pk=product_id, is_active=True)

    # Check if product is in stock
    if product.stock <= 0:
        messages.error(request, 'This product is currently out of stock.')
        return redirect('products:product_detail', pk=product_id)

    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            quantity = form.cleaned_data['quantity']

            # Check stock availability
            if quantity > product.stock:
                messages.error(request, f'Only {product.stock} items available in stock.')
                return redirect('orders:place_order', product_id=product_id)

            # Calculate total price
            total_price = product.discounted_price * quantity

            # Create order
            order = form.save(commit=False)
            order.buyer = request.user
            order.product = product
            order.total_price = total_price
            order.save()

            # Update product stock
            product.stock -= quantity
            product.save()

            messages.success(request, f'Order placed successfully! Order #{order.id}')
            return redirect('orders:buyer_orders')
    else:
        form = OrderForm()

    context = {'form': form, 'product': product}
    return render(request, 'orders/place_order.html', context)

@login_required
def cancel_order(request, order_id):
    """Cancel order (buyers only, if pending)"""
    if request.user.role != 'buyer':
        messages.error(request, 'Access denied. Buyer account required.')
        return redirect('home')

    order = get_object_or_404(Order, pk=order_id, buyer=request.user)

    if not order.can_cancel():
        messages.error(request, 'This order cannot be cancelled.')
        return redirect('orders:buyer_orders')

    if request.method == 'POST':
        # Restore product stock
        order.product.stock += order.quantity
        order.product.save()

        # Cancel order
        order.status = 'cancelled'
        order.save()

        messages.success(request, 'Order cancelled successfully.')
        return redirect('orders:buyer_orders')

    context = {'order': order}
    return render(request, 'orders/cancel_order.html', context)

    context = {'order': order}
    return render(request, 'orders/cancel_order.html', context)

from cart.cart import Cart
from .forms import CartOrderForm

@login_required
def checkout_cart(request):
    cart = Cart(request)
    if len(cart) == 0:
        messages.warning(request, "Your cart is empty.")
        return redirect('products:product_list')

    if request.method == 'POST':
        form = CartOrderForm(request.POST)
        if form.is_valid():
            address = form.cleaned_data['shipping_address']
            notes = form.cleaned_data['notes']
            
            # Create orders for each item
            orders_created = []
            
            # Atomic transaction would be better here, but keeping it simple for now
            for item in cart:
                product = item['product']
                quantity = item['quantity']
                
                # Check stock again
                if product.stock < quantity:
                    messages.error(request, f"Product {product.name} is out of stock or requested quantity unavailable.")
                    return redirect('cart:cart_detail')
                
                total_price = item['total_price']
                
                order = Order.objects.create(
                    buyer=request.user,
                    product=product,
                    quantity=quantity,
                    total_price=total_price,
                    shipping_address=address,
                    notes=notes
                )
                
                # Update stock
                product.stock -= quantity
                product.save()
                orders_created.append(order)
            
            cart.clear()
            messages.success(request, f"Order placed successfully! Created {len(orders_created)} orders.")
            return redirect('orders:buyer_orders')
            
    else:
        form = CartOrderForm()
        
    return render(request, 'orders/checkout.html', {'cart': cart, 'form': form})

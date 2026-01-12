from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import timedelta

from products.models import Product
from orders.models import Order
from products.forms import ProductForm
from orders.forms import OrderStatusForm
# Note: Profile views are kept in accounts app for now, referenced in urls

@login_required
def dashboard(request):
    """Supplier dashboard - view own products"""
    if request.user.role != 'supplier':
        messages.error(request, 'Access denied. Supplier account required.')
        return redirect('home')

    products = Product.objects.filter(supplier=request.user)
    
    # Calculate stats
    total_products = products.count()
    active_products = products.filter(is_active=True).count()
    
    # Get all orders containing supplier's products
    supplier_orders = Order.objects.filter(product__in=products)
    total_orders = supplier_orders.count()
    
    # Calculate revenue (only from non-cancelled orders)
    total_revenue = supplier_orders.exclude(status='cancelled').aggregate(
        total=Sum('total_price')
    )['total'] or 0
    
    context = {
        'products': products,
        'total_products': total_products,
        'active_products': active_products,
        'total_orders': total_orders,
        'total_revenue': total_revenue,
    }
    return render(request, 'suppliers/dashboard.html', context)

@login_required
def product_create(request):
    """Create new product (suppliers only)"""
    if request.user.role != 'supplier':
        messages.error(request, 'Access denied. Supplier account required.')
        return redirect('home')

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.supplier = request.user
            product.save()
            messages.success(request, 'Product created successfully!')
            return redirect('supplier:dashboard')
    else:
        form = ProductForm()

    context = {'form': form}
    return render(request, 'suppliers/product_form.html', context)

@login_required
def product_update(request, pk):
    """Update product (suppliers only, own products)"""
    if request.user.role != 'supplier':
        messages.error(request, 'Access denied. Supplier account required.')
        return redirect('home')

    product = get_object_or_404(Product, pk=pk, supplier=request.user)

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated successfully!')
            return redirect('supplier:dashboard')
    else:
        form = ProductForm(instance=product)

    context = {'form': form, 'product': product}
    return render(request, 'suppliers/product_form.html', context)

@login_required
def product_delete(request, pk):
    """Delete product (suppliers only, own products)"""
    if request.user.role != 'supplier':
        messages.error(request, 'Access denied. Supplier account required.')
        return redirect('home')

    product = get_object_or_404(Product, pk=pk, supplier=request.user)

    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Product deleted successfully!')
        return redirect('supplier:dashboard')

    context = {'product': product}
    return render(request, 'suppliers/product_delete.html', context)

@login_required
def order_list(request):
    """Supplier order management"""
    if request.user.role != 'supplier':
        messages.error(request, 'Access denied. Supplier account required.')
        return redirect('home')

    orders = Order.objects.filter(product__supplier=request.user)
    completed_orders = orders.filter(status__in=['delivered', 'shipped']).count()        
    pending_orders = orders.filter(status__in=['pending', 'processing']).count()   
    cancelled_orders = orders.filter(status__in=['cancelled']).count()   
    context = {'orders': orders, 'completed_orders': completed_orders, 'pending_orders': pending_orders, 'cancelled_orders': cancelled_orders}
    return render(request, 'suppliers/order_list.html', context)

@login_required
def order_update_status(request, order_id):
    """Update order status (suppliers only)"""
    if request.user.role != 'supplier':
        messages.error(request, 'Access denied. Supplier account required.')
        return redirect('home')

    order = get_object_or_404(Order, pk=order_id, product__supplier=request.user)

    if not order.can_update_status(request.user):
        messages.error(request, 'You cannot update this order status.')
        return redirect('supplier:orders')

    if request.method == 'POST':
        form = OrderStatusForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            messages.success(request, f'Order #{order.id} status updated to {order.get_status_display()}.')
            return redirect('supplier:orders')
    else:
        form = OrderStatusForm(instance=order)

    context = {'form': form, 'order': order}
    return render(request, 'suppliers/order_update_status.html', context)

@login_required
def analytics(request):
    """Analytics dashboard for suppliers"""
    if request.user.role != 'supplier':
        messages.error(request, 'Access denied. Supplier account required.')
        return redirect('home')

    # Get supplier's products
    products = Product.objects.filter(supplier=request.user)

    # Basic analytics
    total_products = products.count()
    active_products = products.filter(is_active=True).count()
    total_orders = Order.objects.filter(product__supplier=request.user, status__in=['delivered', 'shipped']).count()
    total_revenue = Order.objects.filter(product__supplier=request.user, status__in=['delivered', 'shipped']).aggregate(
        total=Sum('total_price')
    )['total'] or 0

    # Calculate additional metrics
    average_order_value = total_revenue / total_orders if total_orders > 0 else 0

    # Recent orders (last 30 days)
    thirty_days_ago = timezone.now() - timedelta(days=30)
    recent_orders = Order.objects.filter(
        product__supplier=request.user,
        created_at__gte=thirty_days_ago,
    ).order_by('-created_at')[:10]

    # Product performance
    product_performance = []
    for product in products:
        product_orders = Order.objects.filter(product=product)
        product_data = {
            'product': product,
            'total_orders': product_orders.count(),
            'total_revenue': product_orders.filter(status__in=['delivered', 'shipped']).aggregate(
                total=Sum('total_price')
            )['total'] or 0,
            'avg_rating': 0,  # Could be added later with a rating system
        }
        product_performance.append(product_data)

    # Sort by revenue
    product_performance.sort(key=lambda x: x['total_revenue'], reverse=True)

    # Calculate conversion rate (percentage of products with orders)
    products_with_orders = sum(1 for p in product_performance if p['total_orders'] > 0)
    conversion_rate = (products_with_orders / total_products * 100) if total_products > 0 else 0

    context = {
        'total_products': total_products,
        'active_products': active_products,
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'average_order_value': average_order_value,
        'conversion_rate': conversion_rate,
        'recent_orders': recent_orders,
        'product_performance': product_performance[:10],  # Top 10 products
    }

    return render(request, 'suppliers/analytics.html', context)

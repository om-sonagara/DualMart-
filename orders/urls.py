from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    # Buyer URLs
    path('buyer/orders/', views.buyer_orders, name='buyer_orders'),
    path('checkout/', views.checkout_cart, name='checkout_cart'),
    path('place/<int:product_id>/', views.place_order, name='place_order'),
    path('cancel/<int:order_id>/', views.cancel_order, name='cancel_order'),
]
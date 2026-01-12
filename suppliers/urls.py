from django.urls import path
from . import views
from accounts import views as accounts_views

app_name = 'supplier'

urlpatterns = [
    # Dashboard
    path('', views.dashboard, name='dashboard'),

    # Product management
    path('products/create/', views.product_create, name='product_create'),
    path('products/<int:pk>/update/', views.product_update, name='product_update'),
    path('products/<int:pk>/delete/', views.product_delete, name='product_delete'),

    # Orders
    path('orders/', views.order_list, name='orders'),
    path('orders/update/<int:order_id>/', views.order_update_status, name='update_order_status'),

    # Analytics
    path('analytics/', views.analytics, name='analytics'),

    # Profile (keeping referencing accounts view for now as agreed)
    path('profile/', accounts_views.supplier_profile, name='profile'),
]

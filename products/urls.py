from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    # Buyer views
    path('', views.product_list, name='product_list'),
    path('<int:pk>/', views.product_detail, name='product_detail'),
]
from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/buyer/', views.buyer_register, name='buyer_register'),
    path('register/supplier/', views.supplier_register, name='supplier_register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('supplier/profile/', views.supplier_profile, name='supplier_profile'),
]
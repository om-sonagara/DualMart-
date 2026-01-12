from django.contrib import admin
from .models import Product

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'supplier', 'price', 'category', 'stock', 'is_active', 'created_at']
    list_filter = ['category', 'is_active', 'supplier', 'created_at']
    search_fields = ['name', 'description', 'supplier__username']
    ordering = ['-created_at']

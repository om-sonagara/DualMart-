from django.contrib import admin
from .models import Order

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'buyer', 'product', 'supplier', 'quantity', 'total_price', 'status', 'created_at']
    list_filter = ['status', 'created_at', 'product__supplier']
    search_fields = ['id', 'buyer__username', 'product__name', 'product__supplier__username']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']

    def supplier(self, obj):
        return obj.product.supplier.username
    supplier.short_description = 'Supplier'

from django.contrib import admin
from .models import Product, Box, Order, OrderItem, RecommendationAudit

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('sku', 'name', 'length', 'width', 'height', 'weight', 'volume', 'updated_at')
    search_fields = ('sku', 'name')
    list_filter = ('created_at',)
    readonly_fields = ('volume', 'created_at', 'updated_at')

@admin.register(Box)
class BoxAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'internal_length', 'internal_width', 'internal_height', 'max_weight_capacity', 'cost', 'internal_volume', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('code', 'name')
    list_editable = ('is_active', 'cost')
    readonly_fields = ('internal_volume', 'created_at', 'updated_at')

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'status', 'total_weight', 'total_volume', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('order_number',)
    inlines = [OrderItemInline]
    readonly_fields = ('total_weight', 'total_volume', 'created_at', 'updated_at')

@admin.register(RecommendationAudit)
class RecommendationAuditAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'recommended_box', 'is_success', 'total_cost', 'wasted_volume', 'packing_efficiency_pct', 'created_at')
    list_filter = ('is_success', 'created_at')
    readonly_fields = ('order', 'recommended_box', 'is_success', 'total_cost', 'wasted_volume', 'packing_efficiency_pct', 'notes', 'created_at')

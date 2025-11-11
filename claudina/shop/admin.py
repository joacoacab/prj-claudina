"""
Configuración del admin para la app shop.
"""
from django.contrib import admin
from django.utils.safestring import mark_safe
from .models import PromoBanner, Category, Product, Order, OrderItem, StockMovement


@admin.register(PromoBanner)
class PromoBannerAdmin(admin.ModelAdmin):
    list_display = ['message', 'active', 'created_at', 'updated_at', 'preview']
    list_filter = ['active', 'created_at']
    list_editable = ['active']
    search_fields = ['message']
    readonly_fields = ['created_at', 'updated_at', 'preview']
    fieldsets = (
        ('Mensaje del Banner', {
            'fields': ('message', 'active'),
            'description': 'El mensaje aparecerá en un banner amarillo en la parte superior del sitio. Solo un banner puede estar activo a la vez.'
        }),
        ('Información', {
            'fields': ('created_at', 'updated_at', 'preview'),
            'classes': ('collapse',)
        }),
    )
    
    def preview(self, obj):
        """Muestra una vista previa del banner."""
        if obj:
            return mark_safe(
                f'<div style="background-color: #FFD700; color: #000; padding: 10px; text-align: center; '
                f'font-weight: 600; border-radius: 4px; margin: 5px 0;">{obj.message}</div>'
            )
        return '-'
    preview.short_description = 'Vista Previa'
    
    def save_model(self, request, obj, form, change):
        """Si se activa un banner, desactiva los demás automáticamente."""
        if obj.active:
            # Desactivar todos los demás banners
            PromoBanner.objects.exclude(pk=obj.pk).update(active=False)
        super().save_model(request, obj, form, change)
    
    def get_queryset(self, request):
        """Ordenar por fecha de creación descendente."""
        qs = super().get_queryset(request)
        return qs.order_by('-created_at')


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'active', 'created_at']
    list_filter = ['active', 'created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['active']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'stock', 'active', 'created_at']
    list_filter = ['active', 'category', 'created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['active', 'stock']
    fieldsets = (
        ('Información básica', {
            'fields': ('name', 'slug', 'description', 'category', 'image')
        }),
        ('Precio y Stock', {
            'fields': ('price', 'stock')
        }),
        ('Estado', {
            'fields': ('active',)
        }),
    )


class OrderItemInline(admin.TabularInline):
    """Inline para mostrar items dentro de un pedido en el admin."""
    model = OrderItem
    extra = 0
    readonly_fields = ['line_total']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'customer_name', 'customer_email', 'total_amount', 'created_at']
    list_filter = ['created_at', 'user']
    search_fields = ['customer_name', 'customer_email', 'customer_phone']
    readonly_fields = ['total_amount', 'created_at', 'updated_at']
    inlines = [OrderItemInline]
    fieldsets = (
        ('Usuario', {
            'fields': ('user',)
        }),
        ('Datos del cliente', {
            'fields': ('customer_name', 'customer_phone', 'customer_email', 'customer_address')
        }),
        ('Pedido', {
            'fields': ('notes', 'total_amount', 'created_at', 'updated_at')
        }),
    )


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ['product', 'movement_type', 'quantity', 'previous_stock', 'new_stock', 'created_by', 'created_at']
    list_filter = ['movement_type', 'created_at']
    search_fields = ['product__name', 'notes']
    readonly_fields = ['previous_stock', 'new_stock', 'created_at']
    date_hierarchy = 'created_at'


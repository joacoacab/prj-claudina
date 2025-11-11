"""
URLs de la app shop.
"""
from django.urls import path
from . import views

app_name = 'shop'

urlpatterns = [
    # Catálogo
    path('', views.product_list, name='product_list'),
    
    # Carrito
    path('cart/add/', views.cart_add, name='cart_add'),
    path('cart/update/', views.cart_update, name='cart_update'),
    path('cart/remove/', views.cart_remove, name='cart_remove'),
    path('cart/badge/', views.cart_badge, name='cart_badge'),
    path('cart/', views.cart_view, name='cart_view'),
    
    # Checkout
    path('checkout/', views.checkout, name='checkout'),
    path('orders/thanks/<int:order_id>/', views.order_thanks, name='order_thanks'),
    
    # Historial de pedidos (requiere login)
    path('orders/', views.order_history, name='order_history'),
    path('orders/<int:order_id>/', views.order_detail, name='order_detail'),
    path('orders/<int:order_id>/pdf/', views.order_pdf, name='order_pdf'),
    path('orders/<int:order_id>/whatsapp/', views.order_whatsapp, name='order_whatsapp'),
    
    # Administración (requiere staff)
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/products/', views.admin_product_list, name='admin_product_list'),
    path('dashboard/products/create/', views.admin_product_create, name='admin_product_create'),
    path('dashboard/products/<int:product_id>/edit/', views.admin_product_edit, name='admin_product_edit'),
    path('dashboard/products/<int:product_id>/delete/', views.admin_product_delete, name='admin_product_delete'),
    path('dashboard/products/<int:product_id>/stock/', views.admin_stock_adjust, name='admin_stock_adjust'),
    path('dashboard/stock/history/', views.admin_stock_history, name='admin_stock_history'),
    path('dashboard/stock/history/<int:product_id>/', views.admin_stock_history, name='admin_stock_history_product'),
    path('dashboard/orders/', views.admin_order_list, name='admin_order_list'),
    path('dashboard/orders/<int:order_id>/', views.admin_order_detail, name='admin_order_detail'),
]


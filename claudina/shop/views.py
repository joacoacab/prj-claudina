"""
Vistas para la app shop.
Catálogo, carrito y checkout.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import EmailMessage
from django.conf import settings
from .pdf_utils import generate_order_pdf
import urllib.parse
from django.core.paginator import Paginator
from django.db.models import Q, Sum, Count, Avg
from django.views.decorators.http import require_POST, require_http_methods
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
from .models import Category, Product, Order, OrderItem, StockMovement
from .forms import CheckoutForm, ProductForm, StockAdjustmentForm
from .decorators import staff_required


def product_list(request):
    """Lista todos los productos activos del catálogo con búsqueda, filtros y paginación."""
    products = Product.objects.filter(active=True, stock__gt=0)
    
    # Búsqueda por nombre o descripción
    search_query = request.GET.get('q', '')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) | Q(description__icontains=search_query)
        )
    
    # Filtro por categoría
    category_slug = request.GET.get('category', '')
    if category_slug:
        try:
            category = Category.objects.get(slug=category_slug, active=True)
            products = products.filter(category=category)
        except Category.DoesNotExist:
            pass
    
    # Paginación (12 productos por página)
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    # Obtener todas las categorías activas
    categories = Category.objects.filter(active=True)
    
    context = {
        'products': page_obj,
        'categories': categories,
        'search_query': search_query,
        'selected_category': category_slug,
    }
    return render(request, 'shop/product_list.html', context)


def cart_add(request):
    """Agrega un producto al carrito (usando sesión) con validación de stock."""
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        quantity = int(request.POST.get('quantity', 1))
        
        # Validar cantidad
        if quantity <= 0:
            return JsonResponse({'success': False, 'error': 'Cantidad inválida'}, status=400)
        
        # Validar que el producto existe y está activo
        try:
            product = Product.objects.get(id=product_id, active=True)
        except Product.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Producto no encontrado'}, status=404)
        
        # Validar stock disponible
        if not product.has_stock(quantity):
            return JsonResponse({
                'success': False,
                'error': f'Stock insuficiente. Disponible: {product.stock} unidades'
            }, status=400)
        
        # Inicializar carrito si no existe
        if 'cart' not in request.session:
            request.session['cart'] = {'items': []}
        
        # Buscar si el producto ya está en el carrito
        cart_items = request.session['cart']['items']
        item_found = False
        total_qty_in_cart = 0
        
        for item in cart_items:
            if item['product_id'] == product_id:
                total_qty_in_cart = item['qty']
                # Verificar si al agregar más cantidad excede el stock
                if total_qty_in_cart + quantity > product.stock:
                    return JsonResponse({
                        'success': False,
                        'error': f'Stock insuficiente. Ya tienes {total_qty_in_cart} en el carrito. Disponible: {product.stock} unidades'
                    }, status=400)
                item['qty'] += quantity
                item_found = True
                break
        
        # Si no está, agregarlo
        if not item_found:
            cart_items.append({
                'product_id': product_id,
                'qty': quantity
            })
        
        request.session.modified = True
        
        return JsonResponse({
            'success': True,
            'message': f'{product.name} agregado al carrito'
        })
    
    return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)


def cart_update(request):
    """Actualiza la cantidad de un producto en el carrito."""
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        quantity = int(request.POST.get('quantity', 1))
        
        # Validar cantidad
        if quantity <= 0:
            return JsonResponse({'success': False, 'error': 'Cantidad inválida'}, status=400)
        
        # Validar que el producto existe y está activo
        try:
            product = Product.objects.get(id=product_id, active=True)
        except Product.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Producto no encontrado'}, status=404)
        
        # Validar stock disponible
        if not product.has_stock(quantity):
            return JsonResponse({
                'success': False,
                'error': f'Stock insuficiente. Disponible: {product.stock} unidades'
            }, status=400)
        
        if 'cart' not in request.session:
            return JsonResponse({'success': False, 'error': 'Carrito vacío'}, status=400)
        
        cart_items = request.session['cart']['items']
        item_found = False
        
        for item in cart_items:
            if item['product_id'] == product_id:
                item['qty'] = quantity
                item_found = True
                break
        
        if not item_found:
            return JsonResponse({'success': False, 'error': 'Producto no encontrado en el carrito'}, status=404)
        
        request.session.modified = True
        
        # Calcular nuevo total
        line_total = product.price * quantity
        
        return JsonResponse({
            'success': True,
            'message': f'Cantidad actualizada para {product.name}',
            'line_total': str(line_total),
            'quantity': quantity
        })
    
    return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)


def cart_remove(request):
    """Elimina un producto del carrito."""
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        
        if 'cart' not in request.session:
            return JsonResponse({'success': False, 'error': 'Carrito vacío'}, status=400)
        
        cart_items = request.session['cart']['items']
        request.session['cart']['items'] = [
            item for item in cart_items if item['product_id'] != product_id
        ]
        request.session.modified = True
        
        return JsonResponse({'success': True, 'message': 'Producto eliminado del carrito'})
    
    return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)


def cart_badge(request):
    """Devuelve el número de items en el carrito (para HTMX)."""
    cart_items = request.session.get('cart', {}).get('items', [])
    total_items = sum(item['qty'] for item in cart_items)
    
    return HttpResponse(f'<span id="cart-badge" class="cart-badge">{total_items}</span>')


def cart_view(request):
    """Vista del carrito con todos los items."""
    cart_items = request.session.get('cart', {}).get('items', [])
    cart_data = []
    cart_total = Decimal('0.00')
    
    for item in cart_items:
        try:
            product = Product.objects.get(id=item['product_id'], active=True)
            quantity = item['qty']
            line_total = product.price * quantity
            cart_total += line_total
            
            cart_data.append({
                'product': product,
                'quantity': quantity,
                'line_total': line_total,
            })
        except Product.DoesNotExist:
            # Si el producto fue eliminado, lo ignoramos
            continue
    
    context = {
        'cart_items': cart_data,
        'cart_total': cart_total,
    }
    return render(request, 'shop/cart.html', context)


def checkout(request):
    """Vista del checkout: muestra el formulario y procesa el pedido."""
    cart_items = request.session.get('cart', {}).get('items', [])
    
    # Si el carrito está vacío, redirigir al catálogo
    if not cart_items:
        messages.warning(request, 'Tu carrito está vacío.')
        return redirect('shop:product_list')
    
    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        
        if form.is_valid():
            # Validar stock antes de crear el pedido
            for item in cart_items:
                try:
                    product = Product.objects.get(id=item['product_id'], active=True)
                    quantity = item['qty']
                    if not product.has_stock(quantity):
                        messages.error(request, f'Stock insuficiente para {product.name}. Disponible: {product.stock} unidades')
                        return redirect('shop:cart_view')
                except Product.DoesNotExist:
                    messages.error(request, 'Uno o más productos ya no están disponibles.')
                    return redirect('shop:cart_view')
            
            # Crear el pedido
            order = form.save(commit=False)
            
            # Vincular usuario si está autenticado
            if request.user.is_authenticated:
                order.user = request.user
            
            # Guardar el pedido primero para poder crear los OrderItem
            order.total_amount = Decimal('0.00')  # Se actualizará después
            order.save()
            
            # Calcular total y crear items
            cart_total = Decimal('0.00')
            for item in cart_items:
                try:
                    product = Product.objects.get(id=item['product_id'], active=True)
                    quantity = item['qty']
                    unit_price = product.price
                    line_total = unit_price * quantity
                    cart_total += line_total
                    
                    # Crear OrderItem (ahora el order ya está guardado)
                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        quantity=quantity,
                        unit_price=unit_price,
                        line_total=line_total
                    )
                    
                    # Descontar stock
                    previous_stock = product.stock
                    product.stock -= quantity
                    product.save()
                    
                    # Registrar movimiento de stock
                    StockMovement.objects.create(
                        product=product,
                        movement_type='venta',
                        quantity=-quantity,
                        previous_stock=previous_stock,
                        new_stock=product.stock,
                        notes=f'Venta - Pedido #{order.id}',
                        created_by=request.user if request.user.is_authenticated else None
                    )
                except Product.DoesNotExist:
                    continue
            
            # Actualizar el total del pedido
            order.total_amount = cart_total
            order.save()
            
            # Limpiar el carrito
            request.session['cart'] = {'items': []}
            request.session.modified = True
            
            # Generar PDF del pedido
            try:
                pdf_buffer = generate_order_pdf(order)
                pdf_buffer.seek(0)
                
                # Enviar email de confirmación con PDF adjunto
                email = EmailMessage(
                    subject=f'Confirmación de pedido #{order.id} - Claudina',
                    body=f'''
Hola {order.customer_name},

Gracias por tu pedido en Claudina.

Detalles del pedido:
- Pedido #{order.id}
- Total: ${order.total_amount}
- Fecha: {order.created_at.strftime("%d/%m/%Y %H:%M")}

En este email encontrarás adjunto el comprobante de tu pedido en formato PDF.

Te contactaremos pronto para coordinar la entrega.

Saludos,
Equipo Claudina
                    ''',
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[order.customer_email],
                )
                email.attach(f'pedido_{order.id}.pdf', pdf_buffer.read(), 'application/pdf')
                email.send()
            except Exception as e:
                # Si falla el envío, no rompemos el flujo (solo loguearíamos en producción)
                pass
            
            return redirect('shop:order_thanks', order_id=order.id)
    else:
        form = CheckoutForm()
        
        # Pre-llenar datos si el usuario está autenticado
        if request.user.is_authenticated:
            if request.user.email:
                form.fields['customer_email'].initial = request.user.email
            if request.user.get_full_name():
                form.fields['customer_name'].initial = request.user.get_full_name()
            elif request.user.first_name or request.user.last_name:
                form.fields['customer_name'].initial = f"{request.user.first_name} {request.user.last_name}".strip()
    
    # Calcular total del carrito para mostrar en el checkout
    cart_data = []
    cart_total = Decimal('0.00')
    
    for item in cart_items:
        try:
            product = Product.objects.get(id=item['product_id'], active=True)
            quantity = item['qty']
            line_total = product.price * quantity
            cart_total += line_total
            
            cart_data.append({
                'product': product,
                'quantity': quantity,
                'line_total': line_total,
            })
        except Product.DoesNotExist:
            continue
    
    context = {
        'form': form,
        'cart_items': cart_data,
        'cart_total': cart_total,
    }
    return render(request, 'shop/checkout.html', context)


def order_thanks(request, order_id):
    """Página de confirmación después de realizar el pedido."""
    order = get_object_or_404(Order, id=order_id)
    
    context = {
        'order': order,
    }
    return render(request, 'shop/order_thanks.html', context)


@login_required
def order_history(request):
    """Vista del historial de pedidos del usuario autenticado."""
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    
    # Paginación (10 pedidos por página)
    paginator = Paginator(orders, 10)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    context = {
        'orders': page_obj,
    }
    return render(request, 'shop/order_history.html', context)


@login_required
def order_detail(request, order_id):
    """Detalle de un pedido específico (solo para el dueño del pedido)."""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    context = {
        'order': order,
    }
    return render(request, 'shop/order_detail.html', context)


def order_pdf(request, order_id):
    """Genera y descarga el PDF de un pedido."""
    order = get_object_or_404(Order, id=order_id)
    
    # Verificar permisos: solo el dueño del pedido o staff
    if not request.user.is_staff and (not request.user.is_authenticated or order.user != request.user):
        messages.error(request, 'No tienes permiso para ver este pedido.')
        return redirect('shop:product_list')
    
    # Generar PDF
    pdf_buffer = generate_order_pdf(order)
    
    # Preparar respuesta
    response = HttpResponse(pdf_buffer.read(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="pedido_{order.id}.pdf"'
    return response


def order_whatsapp(request, order_id):
    """Genera un enlace de WhatsApp para compartir el pedido."""
    order = get_object_or_404(Order, id=order_id)
    
    # Verificar permisos
    if not request.user.is_staff and (not request.user.is_authenticated or order.user != request.user):
        messages.error(request, 'No tienes permiso para ver este pedido.')
        return redirect('shop:product_list')
    
    # Crear mensaje para WhatsApp (formato más simple y compatible)
    message = f"*Pedido #{order.id} - Claudina*\n\n"
    message += f"*Cliente:* {order.customer_name}\n"
    message += f"*Email:* {order.customer_email}\n"
    message += f"*Teléfono:* {order.customer_phone}\n"
    message += f"*Total:* ${order.total_amount}\n\n"
    message += "*Items:*\n"
    
    for item in order.orderitem_set.all():
        message += f"• {item.product.name} x{item.quantity} - ${item.line_total}\n"
    
    message += f"\n*Fecha:* {order.created_at.strftime('%d/%m/%Y %H:%M')}"
    
    # Codificar el mensaje para URL (usar quote_plus para espacios)
    encoded_message = urllib.parse.quote_plus(message)
    
    # Crear URL de WhatsApp Web (más confiable que wa.me)
    whatsapp_url = f"https://web.whatsapp.com/send?text={encoded_message}"
    
    return redirect(whatsapp_url)


# ============================================
# VISTAS DE ADMINISTRACIÓN
# ============================================

@staff_required
def admin_dashboard(request):
    """Dashboard principal de administración con métricas y estadísticas."""
    # Métricas generales
    total_products = Product.objects.count()
    active_products = Product.objects.filter(active=True).count()
    low_stock_products = Product.objects.filter(stock__lt=10, active=True).count()
    total_orders = Order.objects.count()
    
    # Pedidos del día
    today = timezone.now().date()
    orders_today = Order.objects.filter(created_at__date=today).count()
    
    # Ventas del mes
    first_day_month = timezone.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    monthly_sales = Order.objects.filter(created_at__gte=first_day_month).aggregate(
        total=Sum('total_amount'),
        count=Count('id')
    )
    
    # Pedidos recientes (últimos 10)
    recent_orders = Order.objects.select_related('user').order_by('-created_at')[:10]
    
    # Productos más vendidos (últimos 30 días)
    thirty_days_ago = timezone.now() - timedelta(days=30)
    top_products = OrderItem.objects.filter(
        order__created_at__gte=thirty_days_ago
    ).values('product__name').annotate(
        total_sold=Sum('quantity')
    ).order_by('-total_sold')[:5]
    
    # Gráfico de ventas por día (últimos 7 días)
    seven_days_ago = timezone.now() - timedelta(days=7)
    daily_sales = Order.objects.filter(
        created_at__gte=seven_days_ago
    ).extra(
        select={'day': "DATE(created_at)"}
    ).values('day').annotate(
        total=Sum('total_amount'),
        count=Count('id')
    ).order_by('day')
    
    context = {
        'total_products': total_products,
        'active_products': active_products,
        'low_stock_products': low_stock_products,
        'total_orders': total_orders,
        'orders_today': orders_today,
        'monthly_sales': monthly_sales['total'] or Decimal('0.00'),
        'monthly_orders': monthly_sales['count'] or 0,
        'recent_orders': recent_orders,
        'top_products': top_products,
        'daily_sales': list(daily_sales),
    }
    return render(request, 'shop/admin/dashboard.html', context)


@staff_required
def admin_product_list(request):
    """Lista de productos para administración."""
    products = Product.objects.select_related('category').all()
    
    # Búsqueda
    search_query = request.GET.get('q', '')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) | Q(description__icontains=search_query)
        )
    
    # Filtro por categoría
    category_filter = request.GET.get('category', '')
    if category_filter:
        products = products.filter(category__slug=category_filter)
    
    # Filtro por stock
    stock_filter = request.GET.get('stock', '')
    if stock_filter == 'low':
        products = products.filter(stock__lt=10)
    elif stock_filter == 'out':
        products = products.filter(stock=0)
    
    # Paginación
    paginator = Paginator(products, 20)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    categories = Category.objects.filter(active=True)
    
    context = {
        'products': page_obj,
        'categories': categories,
        'search_query': search_query,
        'selected_category': category_filter,
        'stock_filter': stock_filter,
    }
    return render(request, 'shop/admin/product_list.html', context)


@staff_required
def admin_product_create(request):
    """Crear un nuevo producto."""
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            messages.success(request, f'Producto "{product.name}" creado exitosamente.')
            return redirect('shop:admin_product_list')
    else:
        form = ProductForm()
    
    context = {
        'form': form,
        'action': 'Crear',
    }
    return render(request, 'shop/admin/product_form.html', context)


@staff_required
def admin_product_edit(request, product_id):
    """Editar un producto existente."""
    product = get_object_or_404(Product, id=product_id)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            product = form.save()
            messages.success(request, f'Producto "{product.name}" actualizado exitosamente.')
            return redirect('shop:admin_product_list')
    else:
        form = ProductForm(instance=product)
    
    context = {
        'form': form,
        'product': product,
        'action': 'Editar',
    }
    return render(request, 'shop/admin/product_form.html', context)


@staff_required
@require_POST
def admin_product_delete(request, product_id):
    """Eliminar un producto."""
    product = get_object_or_404(Product, id=product_id)
    product_name = product.name
    product.delete()
    messages.success(request, f'Producto "{product_name}" eliminado exitosamente.')
    return redirect('shop:admin_product_list')


@staff_required
def admin_stock_adjust(request, product_id):
    """Ajustar el stock de un producto."""
    product = get_object_or_404(Product, id=product_id)
    
    if request.method == 'POST':
        form = StockAdjustmentForm(request.POST)
        if form.is_valid():
            movement_type = form.cleaned_data['movement_type']
            quantity_input = form.cleaned_data['quantity']
            notes = form.cleaned_data['notes']
            
            previous_stock = product.stock
            
            # Calcular nuevo stock según el tipo de movimiento
            if movement_type == 'entrada':
                new_stock = previous_stock + quantity_input
                quantity = quantity_input
            elif movement_type == 'salida':
                new_stock = max(0, previous_stock - quantity_input)
                quantity = -quantity_input
            else:  # ajuste
                new_stock = max(0, quantity_input)
                quantity = new_stock - previous_stock
            
            # Actualizar stock del producto
            product.stock = new_stock
            product.save()
            
            # Registrar movimiento
            StockMovement.objects.create(
                product=product,
                movement_type=movement_type,
                quantity=quantity,
                previous_stock=previous_stock,
                new_stock=new_stock,
                notes=notes,
                created_by=request.user
            )
            
            messages.success(
                request,
                f'Stock de "{product.name}" actualizado: {previous_stock} → {new_stock}'
            )
            return redirect('shop:admin_product_list')
    else:
        form = StockAdjustmentForm()
    
    context = {
        'form': form,
        'product': product,
    }
    return render(request, 'shop/admin/stock_adjust.html', context)


@staff_required
def admin_stock_history(request, product_id=None):
    """Historial de movimientos de stock."""
    movements = StockMovement.objects.select_related('product', 'created_by').all()
    
    if product_id:
        product = get_object_or_404(Product, id=product_id)
        movements = movements.filter(product=product)
    else:
        product = None
    
    # Paginación
    paginator = Paginator(movements, 50)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    context = {
        'movements': page_obj,
        'product': product,
    }
    return render(request, 'shop/admin/stock_history.html', context)


@staff_required
def admin_order_list(request):
    """Lista de pedidos para administración."""
    orders = Order.objects.select_related('user').all()
    
    # Filtros
    status_filter = request.GET.get('status', '')
    if status_filter == 'today':
        today = timezone.now().date()
        orders = orders.filter(created_at__date=today)
    
    # Búsqueda
    search_query = request.GET.get('q', '')
    if search_query:
        orders = orders.filter(
            Q(customer_name__icontains=search_query) |
            Q(customer_email__icontains=search_query) |
            Q(id__icontains=search_query)
        )
    
    # Paginación
    paginator = Paginator(orders, 20)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    context = {
        'orders': page_obj,
        'search_query': search_query,
        'status_filter': status_filter,
    }
    return render(request, 'shop/admin/order_list.html', context)


@staff_required
def admin_order_detail(request, order_id):
    """Detalle de un pedido para administración."""
    order = get_object_or_404(Order, id=order_id)
    
    context = {
        'order': order,
    }
    return render(request, 'shop/admin/order_detail.html', context)


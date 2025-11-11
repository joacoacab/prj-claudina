"""
Modelos para la app shop.
Category: categorías de productos
Product: productos del catálogo
Order: pedidos de clientes
OrderItem: items dentro de cada pedido
"""
from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class PromoBanner(models.Model):
    """Banner promocional que se muestra en la parte superior del sitio."""
    message = models.CharField(max_length=200, verbose_name='Mensaje')
    active = models.BooleanField(default=True, verbose_name='Activo')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Creado')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Actualizado')
    
    class Meta:
        verbose_name = 'Banner Promocional'
        verbose_name_plural = 'Banners Promocionales'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.message
    
    @classmethod
    def get_active(cls):
        """Obtiene el banner activo más reciente."""
        return cls.objects.filter(active=True).first()


class Category(models.Model):
    """Categoría para agrupar productos."""
    name = models.CharField(max_length=100, unique=True, verbose_name='Nombre')
    slug = models.SlugField(max_length=100, unique=True, verbose_name='Slug')
    description = models.TextField(blank=True, null=True, verbose_name='Descripción')
    active = models.BooleanField(default=True, verbose_name='Activa')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Creado')
    
    class Meta:
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Product(models.Model):
    """Producto del catálogo de la tienda."""
    name = models.CharField(max_length=200, verbose_name='Nombre')
    slug = models.SlugField(max_length=200, unique=True, verbose_name='Slug')
    description = models.TextField(blank=True, null=True, verbose_name='Descripción')
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        verbose_name='Precio'
    )
    stock = models.PositiveIntegerField(
        default=0,
        verbose_name='Stock disponible',
        help_text='Cantidad disponible en inventario'
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='products',
        verbose_name='Categoría'
    )
    image = models.ImageField(
        upload_to='products/',
        blank=True,
        null=True,
        verbose_name='Imagen'
    )
    active = models.BooleanField(default=True, verbose_name='Activo')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Creado')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Actualizado')

    class Meta:
        verbose_name = 'Producto'
        verbose_name_plural = 'Productos'
        ordering = ['name']

    def __str__(self):
        return self.name
    
    def has_stock(self, quantity=1):
        """Verifica si hay stock suficiente."""
        return self.stock >= quantity
    
    def is_available(self):
        """Verifica si el producto está disponible (activo y con stock)."""
        return self.active and self.stock > 0


class Order(models.Model):
    """Pedido realizado por un cliente."""
    # Usuario autenticado (opcional, para historial)
    user = models.ForeignKey(
        'auth.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='orders',
        verbose_name='Usuario'
    )
    # Datos del cliente
    customer_name = models.CharField(max_length=200, verbose_name='Nombre del cliente')
    customer_phone = models.CharField(max_length=50, verbose_name='Teléfono')
    customer_email = models.EmailField(verbose_name='Email')
    customer_address = models.TextField(verbose_name='Dirección')
    notes = models.TextField(blank=True, null=True, verbose_name='Notas')

    # Datos del pedido
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        verbose_name='Total'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Creado')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Actualizado')

    class Meta:
        verbose_name = 'Pedido'
        verbose_name_plural = 'Pedidos'
        ordering = ['-created_at']

    def __str__(self):
        return f"Pedido #{self.id} - {self.customer_name}"

    def calculate_total(self):
        """Calcula el total del pedido sumando todos sus items."""
        total = sum(item.line_total for item in self.orderitem_set.all())
        self.total_amount = total
        self.save()
        return total


class OrderItem(models.Model):
    """Item dentro de un pedido."""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, verbose_name='Pedido')
    product = models.ForeignKey(Product, on_delete=models.PROTECT, verbose_name='Producto')
    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        verbose_name='Cantidad'
    )
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Precio unitario'
    )
    line_total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Total línea'
    )

    class Meta:
        verbose_name = 'Item de pedido'
        verbose_name_plural = 'Items de pedido'
        ordering = ['id']

    def __str__(self):
        return f"{self.product.name} x{self.quantity} (Pedido #{self.order.id})"

    def save(self, *args, **kwargs):
        """Calcula automáticamente el total de la línea al guardar."""
        self.line_total = self.unit_price * self.quantity
        super().save(*args, **kwargs)
        # Actualizar el total del pedido
        self.order.calculate_total()


class StockMovement(models.Model):
    """Registro de movimientos de stock (entradas, salidas, ajustes)."""
    MOVEMENT_TYPES = [
        ('entrada', 'Entrada'),
        ('salida', 'Salida'),
        ('ajuste', 'Ajuste'),
        ('venta', 'Venta'),
    ]
    
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='stock_movements',
        verbose_name='Producto'
    )
    movement_type = models.CharField(
        max_length=10,
        choices=MOVEMENT_TYPES,
        verbose_name='Tipo de movimiento'
    )
    quantity = models.IntegerField(
        verbose_name='Cantidad',
        help_text='Positivo para entrada, negativo para salida'
    )
    previous_stock = models.PositiveIntegerField(verbose_name='Stock anterior')
    new_stock = models.PositiveIntegerField(verbose_name='Stock nuevo')
    notes = models.TextField(blank=True, null=True, verbose_name='Notas')
    created_by = models.ForeignKey(
        'auth.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Creado por'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha')
    
    class Meta:
        verbose_name = 'Movimiento de stock'
        verbose_name_plural = 'Movimientos de stock'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.product.name} - {self.get_movement_type_display()} ({self.quantity:+d})"


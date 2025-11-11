"""
Comando de management para poblar la base de datos con datos de ejemplo.
Uso: python manage.py populate_db
"""
from django.core.management.base import BaseCommand
from shop.models import Category, Product
from decimal import Decimal


class Command(BaseCommand):
    help = 'Pobla la base de datos con categorías y productos de ejemplo'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Eliminar todos los productos y categorías existentes antes de poblar',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write(self.style.WARNING('Eliminando productos y categorías existentes...'))
            Product.objects.all().delete()
            Category.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('✓ Productos y categorías eliminados'))

        # Crear categorías
        self.stdout.write('Creando categorías...')
        categorias = [
            {'name': 'Remeras', 'slug': 'remeras', 'description': 'Remeras y camisetas de diversos estilos'},
            {'name': 'Pantalones', 'slug': 'pantalones', 'description': 'Jeans, joggers y pantalones formales'},
            {'name': 'Camisas', 'slug': 'camisas', 'description': 'Camisas formales y casuales'},
            {'name': 'Abrigos', 'slug': 'abrigos', 'description': 'Camperas, buzos y abrigos'},
            {'name': 'Accesorios', 'slug': 'accesorios', 'description': 'Cinturones, gorras y más'},
        ]
        
        categorias_creadas = {}
        for cat_data in categorias:
            categoria, created = Category.objects.get_or_create(
                slug=cat_data['slug'],
                defaults={
                    'name': cat_data['name'],
                    'description': cat_data['description'],
                    'active': True
                }
            )
            categorias_creadas[cat_data['slug']] = categoria
            if created:
                self.stdout.write(self.style.SUCCESS(f'  ✓ Categoría creada: {categoria.name}'))
            else:
                self.stdout.write(self.style.WARNING(f'  → Categoría ya existe: {categoria.name}'))

        # Crear productos
        self.stdout.write('\nCreando productos...')
        productos = [
            # Remeras
            {'name': 'Remera Básica Blanca', 'slug': 'remera-basica-blanca', 'price': 1500.00, 'stock': 100, 'category': 'remeras', 'description': 'Remera básica de algodón 100%, color blanco. Corte clásico.'},
            {'name': 'Remera Básica Negra', 'slug': 'remera-basica-negra', 'price': 1500.00, 'stock': 85, 'category': 'remeras', 'description': 'Remera básica de algodón 100%, color negro. Corte clásico.'},
            {'name': 'Remera Manga Larga', 'slug': 'remera-manga-larga', 'price': 2200.00, 'stock': 60, 'category': 'remeras', 'description': 'Remera manga larga de algodón, varios colores disponibles.'},
            {'name': 'Remera Polo', 'slug': 'remera-polo', 'price': 2800.00, 'stock': 45, 'category': 'remeras', 'description': 'Remera polo de piqué, cuello con botones. Ideal para look casual-elegante.'},
            
            # Pantalones
            {'name': 'Jean Clásico Azul', 'slug': 'jean-clasico-azul', 'price': 4500.00, 'stock': 50, 'category': 'pantalones', 'description': 'Jean clásico de corte recto, color azul índigo. Tallas disponibles.'},
            {'name': 'Jean Negro', 'slug': 'jean-negro', 'price': 4500.00, 'stock': 40, 'category': 'pantalones', 'description': 'Jean de corte recto, color negro. Versátil y moderno.'},
            {'name': 'Jogger Deportivo', 'slug': 'jogger-deportivo', 'price': 3200.00, 'stock': 70, 'category': 'pantalones', 'description': 'Jogger cómodo para uso deportivo y casual. Cintura elástica.'},
            {'name': 'Pantalón Chino', 'slug': 'pantalon-chino', 'price': 3800.00, 'stock': 35, 'category': 'pantalones', 'description': 'Pantalón chino de corte clásico. Ideal para look semi-formal.'},
            
            # Camisas
            {'name': 'Camisa Formal Blanca', 'slug': 'camisa-formal-blanca', 'price': 4200.00, 'stock': 55, 'category': 'camisas', 'description': 'Camisa formal de algodón, color blanco. Perfecta para ocasiones formales.'},
            {'name': 'Camisa Formal Azul', 'slug': 'camisa-formal-azul', 'price': 4200.00, 'stock': 48, 'category': 'camisas', 'description': 'Camisa formal de algodón, color azul claro. Versátil y elegante.'},
            {'name': 'Camisa Casual', 'slug': 'camisa-casual', 'price': 3500.00, 'stock': 65, 'category': 'camisas', 'description': 'Camisa casual de corte relajado. Ideal para el día a día.'},
            {'name': 'Camisa Flannel', 'slug': 'camisa-flannel', 'price': 3900.00, 'stock': 30, 'category': 'camisas', 'description': 'Camisa de franela, abrigada y cómoda. Perfecta para temporada fría.'},
            
            # Abrigos
            {'name': 'Buzo con Capucha', 'slug': 'buzo-capucha', 'price': 5500.00, 'stock': 40, 'category': 'abrigos', 'description': 'Buzo con capucha, forro polar. Cómodo y abrigado.'},
            {'name': 'Campera Rompevientos', 'slug': 'campera-rompevientos', 'price': 6800.00, 'stock': 25, 'category': 'abrigos', 'description': 'Campera rompevientos, impermeable. Ideal para días lluviosos.'},
            {'name': 'Abrigo de Lana', 'slug': 'abrigo-lana', 'price': 8500.00, 'stock': 20, 'category': 'abrigos', 'description': 'Abrigo de lana, elegante y abrigado. Perfecto para invierno.'},
            
            # Accesorios
            {'name': 'Cinturón de Cuero', 'slug': 'cinturon-cuero', 'price': 2800.00, 'stock': 80, 'category': 'accesorios', 'description': 'Cinturón de cuero genuino, hebilla ajustable. Varios colores.'},
            {'name': 'Gorra Snapback', 'slug': 'gorra-snapback', 'price': 2200.00, 'stock': 90, 'category': 'accesorios', 'description': 'Gorra snapback ajustable. Varios diseños disponibles.'},
        ]

        productos_creados = 0
        for prod_data in productos:
            categoria = categorias_creadas[prod_data['category']]
            producto, created = Product.objects.get_or_create(
                slug=prod_data['slug'],
                defaults={
                    'name': prod_data['name'],
                    'price': Decimal(str(prod_data['price'])),
                    'stock': prod_data['stock'],
                    'category': categoria,
                    'description': prod_data['description'],
                    'active': True
                }
            )
            if created:
                productos_creados += 1
                self.stdout.write(self.style.SUCCESS(f'  ✓ Producto creado: {producto.name} (${producto.price}) - Stock: {producto.stock}'))
            else:
                self.stdout.write(self.style.WARNING(f'  → Producto ya existe: {producto.name}'))

        self.stdout.write(self.style.SUCCESS(f'\n✓ Proceso completado!'))
        self.stdout.write(self.style.SUCCESS(f'  - Categorías: {len(categorias_creadas)}'))
        self.stdout.write(self.style.SUCCESS(f'  - Productos nuevos: {productos_creados}'))
        self.stdout.write(self.style.SUCCESS(f'  - Total productos en BD: {Product.objects.count()}'))


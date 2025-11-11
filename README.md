# 🧩 Claudina MVP

Sistema web simple de gestión de pedidos para una tienda de ropa mayorista.

## 🎯 Stack Tecnológico

- **Backend:** Django 4.2 + PostgreSQL
- **Frontend:** Templates HTML + HTMX (sin frameworks SPA)
- **Containerización:** Docker + Docker Compose
- **Email (desarrollo):** MailHog
- **Autenticación:** Django Allauth + Google OAuth2
- **Imágenes:** Pillow (PIL)

## 🚀 Inicio Rápido

### Prerrequisitos

- Docker y Docker Compose instalados
- Make (opcional pero recomendado para comandos simplificados)
- Git (opcional)

### Pasos para iniciar

1. **Clonar el repositorio** (si aplica):
```bash
git clone <repo-url>
cd prj-claudina
```

2. **Crear archivo `.env`**:
```bash
cp .env.example .env
# Editar .env y cambiar SECRET_KEY si es necesario
```

3. **Inicializar el proyecto** (forma rápida con Makefile):
```bash
make init
```

O manualmente:
```bash
# Construir y levantar los contenedores
docker compose up -d --build

# Crear las migraciones y aplicarlas
docker compose exec web python claudina/manage.py makemigrations
docker compose exec web python claudina/manage.py migrate
```

4. **El sitio para allauth ya se configura automáticamente** con `make init`

Si lo necesitas hacer manualmente:
```bash
docker compose exec web python claudina/manage.py shell
# En el shell:
>>> from django.contrib.sites.models import Site
>>> site = Site.objects.get(id=1)
>>> site.domain = 'localhost:8000'
>>> site.name = 'Claudina Local'
>>> site.save()
>>> exit()
```

5. **Crear un superusuario** (opcional, para acceder al admin):
```bash
make createsuperuser
```

6. **Configurar Google OAuth** (opcional pero recomendado):
   - Ver instrucciones en `GOOGLE_OAUTH_SETUP.md`

7. **Poblar la base de datos con datos de ejemplo** (recomendado):
```bash
make populate
```

Esto creará:
- 5 categorías (Remeras, Pantalones, Camisas, Abrigos, Accesorios)
- 17 productos de ejemplo con precios, stock y descripciones

Si quieres limpiar y volver a poblar:
```bash
make populate-clear
```

## 🌐 Accesos

Una vez levantado el proyecto:

- **Aplicación:** http://localhost:8000
- **Admin Django:** http://localhost:8000/admin
- **MailHog UI:** http://localhost:8025 (para ver emails enviados)

## 📁 Estructura del Proyecto

```
prj-claudina/
├── docker-compose.yml      # Configuración de servicios Docker
├── Dockerfile              # Imagen del contenedor web
├── requirements.txt        # Dependencias Python
├── .env.example           # Ejemplo de variables de entorno
├── .gitignore            # Archivos ignorados por Git
├── claudina/             # Proyecto Django
│   ├── manage.py
│   ├── claudina/         # Configuración del proyecto
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   ├── shop/             # App principal
│   │   ├── models.py     # Product, Order, OrderItem
│   │   ├── views.py      # Vistas del catálogo, carrito y checkout
│   │   ├── urls.py
│   │   ├── forms.py
│   │   └── admin.py
│   ├── templates/        # Templates HTML
│   │   ├── base.html
│   │   └── shop/
│   └── static/           # Archivos estáticos (CSS, JS, imágenes)
└── README.md
```

## 🛠️ Comandos Útiles

### Usando Makefile (Recomendado) ⚡

El proyecto incluye un `Makefile` que simplifica todos los comandos comunes. Es la forma más rápida y fácil de trabajar con el proyecto.

**Nota:** Si no tienes `make` instalado, puedes usar los comandos Docker Compose directamente (ver sección siguiente) o usar el script `init.sh` para la inicialización.

El Makefile incluye:

```bash
# Ver todos los comandos disponibles
make help

# Inicialización completa (primera vez)
make init

# Comandos básicos de Docker
make up          # Levantar servicios
make down        # Detener servicios
make build       # Construir imágenes
make rebuild     # Reconstruir y levantar
make restart     # Reiniciar servicios
make logs        # Ver logs de todos los servicios
make logs-web    # Ver logs solo del web
make ps          # Ver estado de servicios

# Comandos de Django
make migrate          # Aplicar migraciones
make makemigrations   # Crear migraciones
make shell            # Abrir shell de Django
make createsuperuser  # Crear superusuario
make collectstatic    # Recolectar archivos estáticos
make populate         # Poblar BD con datos de ejemplo
make populate-clear    # Poblar BD eliminando datos existentes

# Utilidades
make health      # Verificar salud de servicios
make clean       # Limpiar contenedores y volúmenes (⚠️ borra BD)
make fresh       # Limpiar todo y reinicializar
```

### Comandos Docker Compose (alternativa)

Si prefieres usar Docker Compose directamente:

```bash
# Levantar servicios
docker compose up -d

# Ver logs
docker compose logs -f web

# Detener servicios
docker compose down

# Detener y eliminar volúmenes (⚠️ borra la BD)
docker compose down -v

# Reconstruir contenedores
docker compose up -d --build
```

### Comandos Django (alternativa)

```bash
# Migraciones
docker compose exec web python claudina/manage.py makemigrations
docker compose exec web python claudina/manage.py migrate

# Shell de Django
docker compose exec web python claudina/manage.py shell

# Crear superusuario
docker compose exec web python claudina/manage.py createsuperuser

# Recolectar archivos estáticos
docker compose exec web python claudina/manage.py collectstatic --noinput
```

## 🧩 Flujo de la Aplicación

1. **Catálogo** (`/`): 
   - Lista de productos activos con stock
   - Búsqueda por nombre o descripción
   - Filtro por categorías
   - Paginación (12 productos por página)
   - Muestra imágenes, stock y categorías
2. **Agregar al carrito**: HTMX actualiza el badge sin recargar (con validación de stock)
3. **Ver carrito** (`/cart/`): Muestra items y permite eliminar
4. **Login/Registro** (`/accounts/login/`): Login con Google OAuth2 o email/password
5. **Checkout** (`/checkout/`): 
   - Formulario con datos del cliente
   - Pre-llenado automático si el usuario está autenticado
   - Validación de stock antes de confirmar
6. **Confirmación** (`/orders/thanks/<id>/`): Página de agradecimiento y detalle del pedido
7. **Historial** (`/orders/`): Lista de pedidos del usuario autenticado
8. **Detalle de pedido** (`/orders/<id>/`): Detalle completo de un pedido
9. **Email**: Se envía automáticamente a MailHog (ver en http://localhost:8025)

## ✨ Funcionalidades Implementadas

### E-commerce Core
- ✅ **Stock**: Validación de stock al agregar al carrito y en checkout
- ✅ **Categorías**: Agrupación de productos por categorías
- ✅ **Imágenes**: Subida y visualización de imágenes de productos
- ✅ **Búsqueda**: Búsqueda de productos por nombre o descripción
- ✅ **Paginación**: 12 productos por página en catálogo, 10 pedidos por página en historial
- ✅ **Autenticación con Google**: Login usando OAuth2 de Google
- ✅ **Historial de pedidos**: Vista de pedidos anteriores para usuarios autenticados
- ✅ **Descuento automático de stock**: Al confirmar un pedido, se descuenta el stock

### Frontend y Diseño
- ✅ **Rediseño completo del navbar**: Logo centrado, menús organizados, diseño moderno
- ✅ **Banner promocional**: Sistema configurable desde el admin con persistencia de sesión
- ✅ **Sistema de tema personalizable**: Variables CSS centralizadas para fácil personalización
- ✅ **Modo oscuro**: Toggle con persistencia de preferencia del usuario
- ✅ **Sidebar de categorías**: Navegación mejorada en página de productos
- ✅ **Mejoras visuales**: Tarjetas de productos, badges, mejor contraste en modo oscuro

### Administración
- ✅ **Dashboard de administración**: Métricas, accesos rápidos, productos más vendidos, pedidos recientes
- ✅ **Sidebar de administración**: Menú hamburguesa para usuarios admin con navegación organizada
- ✅ **Gestión de banners**: Crear, editar y activar banners promocionales desde el admin

### Documentos y Notificaciones
- ✅ **Generación de PDFs**: PDFs profesionales para pedidos con formato argentino
- ✅ **Envío de PDFs por email**: Adjunto automático en confirmación de pedido
- ✅ **Compartir por WhatsApp**: Enlaces pre-formateados con detalles del pedido

## 📝 Modelos

### Category
- `name`: Nombre de la categoría
- `slug`: URL-friendly identifier
- `description`: Descripción opcional
- `active`: Si está activa

### Product
- `name`: Nombre del producto
- `slug`: URL-friendly identifier
- `description`: Descripción del producto
- `price`: Precio (Decimal)
- `stock`: Cantidad disponible en inventario
- `category`: FK a Category (opcional)
- `image`: Imagen del producto
- `active`: Si está disponible
- Métodos: `has_stock(quantity)`, `is_available()`

### Order
- `user`: FK a User (opcional, para usuarios autenticados)
- Datos del cliente: `customer_name`, `customer_phone`, `customer_email`, `customer_address`, `notes`
- `total_amount`: Total calculado automáticamente
- `created_at`, `updated_at`

### OrderItem
- `order`: FK a Order
- `product`: FK a Product
- `quantity`: Cantidad
- `unit_price`: Precio unitario (snapshot al momento del pedido)
- `line_total`: Total de la línea (calculado automáticamente)

## 🔧 Configuración

### Variables de Entorno (.env)

```env
DEBUG=1
SECRET_KEY=tu-secret-key-aqui
POSTGRES_DB=claudina
POSTGRES_USER=claudina
POSTGRES_PASSWORD=claudina
EMAIL_HOST=mailhog
EMAIL_PORT=1025
```

### Carrito en Sesión

El carrito se guarda en `request.session['cart']` con esta estructura:
```python
{
    'items': [
        {'product_id': 1, 'qty': 2},
        {'product_id': 3, 'qty': 1}
    ]
}
```

## 🐛 Troubleshooting

### Error: "No module named 'django'"
- Verifica que `requirements.txt` esté correcto
- Reconstruye el contenedor: `docker compose up -d --build`

### Error de conexión a PostgreSQL
- Verifica que el servicio `db` esté corriendo: `docker compose ps`
- Revisa los logs: `docker compose logs db`

### No se ven los productos
- Verifica que hay productos activos en la BD
- Accede al admin y crea algunos productos

### Emails no llegan
- Verifica MailHog en http://localhost:8025
- Revisa la configuración de EMAIL_* en settings.py

## 📚 Tecnologías Utilizadas

- **Django 4.2**: Framework web Python
- **PostgreSQL 15**: Base de datos relacional
- **HTMX 1.9.10**: Interactividad sin JavaScript complejo
- **Bootstrap 5.3**: Estilos CSS (CDN)
- **MailHog**: Servidor SMTP para desarrollo
- **Django Allauth 0.57.0**: Autenticación social (Google OAuth2)
- **Pillow 10.1.0**: Procesamiento de imágenes

## 🎯 Filosofía del Proyecto

- **KISS**: Mantener el código simple y entendible
- **MVP**: Funcionalidad mínima viable
- **Sin frameworks SPA**: Templates Django + HTMX
- **Docker-first**: Todo funciona con Docker Compose

## 📄 Licencia

Este es un proyecto MVP para uso interno.

---

**Desarrollado con ❤️ para Claudina**


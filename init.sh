#!/bin/bash
# Script de inicialización para Claudina MVP
# Ejecutar: bash init.sh

echo "🚀 Inicializando Claudina MVP..."

# Verificar que Docker está corriendo
if ! docker info > /dev/null 2>&1; then
    echo "❌ Error: Docker no está corriendo. Por favor inicia Docker."
    exit 1
fi

# Crear .env si no existe
if [ ! -f .env ]; then
    echo "📝 Creando archivo .env..."
    cat > .env << EOF
DEBUG=1
SECRET_KEY=$(python3 -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')
POSTGRES_DB=claudina
POSTGRES_USER=claudina
POSTGRES_PASSWORD=claudina
DB_HOST=db
DB_PORT=5432
EMAIL_HOST=mailhog
EMAIL_PORT=1025
EOF
    echo "✅ Archivo .env creado"
else
    echo "ℹ️  Archivo .env ya existe"
fi

# Construir y levantar contenedores
echo "🐳 Construyendo y levantando contenedores..."
docker compose up -d --build

# Esperar a que la BD esté lista
echo "⏳ Esperando a que PostgreSQL esté listo..."
sleep 5

# Crear migraciones
echo "📦 Creando migraciones..."
docker compose exec -T web python claudina/manage.py makemigrations

# Aplicar migraciones
echo "🔄 Aplicando migraciones..."
docker compose exec -T web python claudina/manage.py migrate

echo ""
echo "✅ ¡Inicialización completada!"
echo ""
echo "📋 Próximos pasos:"
echo "   1. Crear un superusuario: docker compose exec web python claudina/manage.py createsuperuser"
echo "   2. Acceder a la app: http://localhost:8000"
echo "   3. Acceder al admin: http://localhost:8000/admin"
echo "   4. Ver emails: http://localhost:8025"
echo ""


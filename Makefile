# Makefile para Claudina MVP
# Simplifica comandos de Docker Compose y Django

.PHONY: help up down build restart logs shell migrate makemigrations createsuperuser collectstatic
.PHONY: init setup test clean shell-django shell-db

# Variables
COMPOSE = docker compose
MANAGE = $(COMPOSE) exec web python claudina/manage.py
WEB = $(COMPOSE) exec web
DB = $(COMPOSE) exec db

# Colores para output
GREEN = \033[0;32m
YELLOW = \033[1;33m
NC = \033[0m # No Color

help: ## Mostrar esta ayuda
	@echo "$(GREEN)Claudina MVP - Comandos disponibles:$(NC)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""

# ============================================
# Docker Compose - Comandos básicos
# ============================================

up: ## Levantar todos los servicios (docker compose up -d)
	$(COMPOSE) up -d
	@echo "$(GREEN)✓ Servicios levantados$(NC)"

down: ## Detener todos los servicios (docker compose down)
	$(COMPOSE) down
	@echo "$(GREEN)✓ Servicios detenidos$(NC)"

build: ## Construir las imágenes (docker compose build)
	$(COMPOSE) build
	@echo "$(GREEN)✓ Imágenes construidas$(NC)"

rebuild: ## Reconstruir y levantar servicios
	$(COMPOSE) up -d --build
	@echo "$(GREEN)✓ Servicios reconstruidos y levantados$(NC)"

restart: ## Reiniciar todos los servicios
	$(COMPOSE) restart
	@echo "$(GREEN)✓ Servicios reiniciados$(NC)"

logs: ## Ver logs de todos los servicios
	$(COMPOSE) logs -f

logs-web: ## Ver logs solo del servicio web
	$(COMPOSE) logs -f web

logs-db: ## Ver logs solo de la base de datos
	$(COMPOSE) logs -f db

ps: ## Ver estado de los servicios
	$(COMPOSE) ps

# ============================================
# Django - Comandos de gestión
# ============================================

shell: shell-django ## Abrir shell de Django (alias de shell-django)

shell-django: ## Abrir shell de Django interactivo
	$(MANAGE) shell

shell-db: ## Abrir shell de PostgreSQL
	$(DB) psql -U claudina -d claudina

makemigrations: ## Crear migraciones de Django
	$(MANAGE) makemigrations
	@echo "$(GREEN)✓ Migraciones creadas$(NC)"

migrate: ## Aplicar migraciones de Django
	$(MANAGE) migrate
	@echo "$(GREEN)✓ Migraciones aplicadas$(NC)"

migrations: migrate ## Alias de migrate

createsuperuser: ## Crear un superusuario de Django
	$(MANAGE) createsuperuser

populate: ## Poblar la base de datos con datos de ejemplo
	$(MANAGE) populate_db
	@echo "$(GREEN)✓ Base de datos poblada$(NC)"

populate-clear: ## Poblar la base de datos eliminando datos existentes primero
	$(MANAGE) populate_db --clear
	@echo "$(GREEN)✓ Base de datos poblada (datos anteriores eliminados)$(NC)"

collectstatic: ## Recolectar archivos estáticos
	$(MANAGE) collectstatic --noinput
	@echo "$(GREEN)✓ Archivos estáticos recolectados$(NC)"

# ============================================
# Setup e Inicialización
# ============================================

init: ## Inicialización completa del proyecto (primera vez)
	@echo "$(YELLOW)Inicializando Claudina MVP...$(NC)"
	@if [ ! -f .env ]; then \
		echo "$(YELLOW)Creando archivo .env...$(NC)"; \
		SECRET_KEY=$$(python3 -c "import secrets; print(secrets.token_urlsafe(50))"); \
		echo "DEBUG=1" > .env; \
		echo "SECRET_KEY=$$SECRET_KEY" >> .env; \
		echo "POSTGRES_DB=claudina" >> .env; \
		echo "POSTGRES_USER=claudina" >> .env; \
		echo "POSTGRES_PASSWORD=claudina" >> .env; \
		echo "DB_HOST=db" >> .env; \
		echo "DB_PORT=5432" >> .env; \
		echo "EMAIL_HOST=mailhog" >> .env; \
		echo "EMAIL_PORT=1025" >> .env; \
		echo "$(GREEN)✓ Archivo .env creado$(NC)"; \
	fi
	@echo "$(YELLOW)Construyendo y levantando contenedores...$(NC)"
	@$(MAKE) rebuild
	@echo "$(YELLOW)Esperando a que PostgreSQL esté listo...$(NC)"
	@sleep 5
	@echo "$(YELLOW)Creando migraciones...$(NC)"
	@$(MAKE) makemigrations
	@echo "$(YELLOW)Aplicando migraciones...$(NC)"
	@$(MAKE) migrate
	@echo "$(YELLOW)Configurando sitio para allauth...$(NC)"
	@$(WEB) bash -c "python claudina/manage.py shell <<< \"from django.contrib.sites.models import Site; site = Site.objects.get(id=1); site.domain = 'localhost:8000'; site.name = 'Claudina Local'; site.save(); print('✓ Sitio configurado')\""
	@echo ""
	@echo "$(GREEN)========================================$(NC)"
	@echo "$(GREEN)✓ Inicialización completada!$(NC)"
	@echo "$(GREEN)========================================$(NC)"
	@echo ""
	@echo "Próximos pasos:"
	@echo "  1. Crear superusuario: $(YELLOW)make createsuperuser$(NC)"
	@echo "  2. Configurar Google OAuth: ver $(YELLOW)GOOGLE_OAUTH_SETUP.md$(NC)"
	@echo "  3. Acceder a la app: $(YELLOW)http://localhost:8000$(NC)"
	@echo "  4. Acceder al admin: $(YELLOW)http://localhost:8000/admin$(NC)"
	@echo "  5. Ver emails: $(YELLOW)http://localhost:8025$(NC)"

setup: init ## Alias de init

# ============================================
# Desarrollo - Comandos útiles
# ============================================

test: ## Ejecutar tests de Django
	$(MANAGE) test

dbshell: shell-db ## Alias de shell-db

runserver: ## Ejecutar servidor de desarrollo (ya está corriendo en docker)
	@echo "$(YELLOW)El servidor ya está corriendo en http://localhost:8000$(NC)"
	@echo "Usa $(YELLOW)make logs-web$(NC) para ver los logs"

clean: ## Limpiar contenedores, volúmenes e imágenes (¡CUIDADO! Borra la BD)
	@echo "$(YELLOW)⚠️  Esto eliminará todos los datos de la base de datos$(NC)"
	@read -p "¿Estás seguro? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		$(COMPOSE) down -v; \
		echo "$(GREEN)✓ Contenedores y volúmenes eliminados$(NC)"; \
	else \
		echo "$(YELLOW)Operación cancelada$(NC)"; \
	fi

clean-all: clean ## Limpiar TODO incluyendo imágenes Docker
	@echo "$(YELLOW)⚠️  Esto eliminará también las imágenes Docker$(NC)"
	@read -p "¿Estás seguro? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		docker rmi $$(docker images -q prj-claudina-web) 2>/dev/null || true; \
		echo "$(GREEN)✓ Imágenes eliminadas$(NC)"; \
	else \
		echo "$(YELLOW)Operación cancelada$(NC)"; \
	fi

# ============================================
# Base de datos - Comandos útiles
# ============================================

db-backup: ## Crear backup de la base de datos
	@mkdir -p backups
	@$(DB) pg_dump -U claudina claudina > backups/backup_$$(date +%Y%m%d_%H%M%S).sql
	@echo "$(GREEN)✓ Backup creado en backups/$(NC)"

db-restore: ## Restaurar backup de la base de datos (usar: make db-restore FILE=backups/backup.sql)
	@if [ -z "$(FILE)" ]; then \
		echo "$(YELLOW)Error: Especifica el archivo con FILE=backups/backup.sql$(NC)"; \
		exit 1; \
	fi
	@$(DB) psql -U claudina -d claudina < $(FILE)
	@echo "$(GREEN)✓ Base de datos restaurada$(NC)"

# ============================================
# Utilidades
# ============================================

status: ps ## Ver estado de servicios (alias de ps)

health: ## Verificar salud de los servicios
	@echo "$(YELLOW)Verificando servicios...$(NC)"
	@$(COMPOSE) ps
	@echo ""
	@echo "$(YELLOW)Probando conexión a la base de datos...$(NC)"
	@$(DB) pg_isready -U claudina || echo "$(YELLOW)⚠️  Base de datos no responde$(NC)"
	@echo ""
	@echo "$(YELLOW)Probando servidor web...$(NC)"
	@curl -s http://localhost:8000 > /dev/null && echo "$(GREEN)✓ Servidor web responde$(NC)" || echo "$(YELLOW)⚠️  Servidor web no responde$(NC)"

# ============================================
# Comandos compuestos útiles
# ============================================

fresh: clean init ## Limpiar todo y reinicializar (desarrollo)
	@echo "$(GREEN)✓ Proyecto reiniciado desde cero$(NC)"

reset: down up migrate ## Reiniciar servicios y aplicar migraciones
	@echo "$(GREEN)✓ Servicios reiniciados$(NC)"

# Comando por defecto
.DEFAULT_GOAL := help


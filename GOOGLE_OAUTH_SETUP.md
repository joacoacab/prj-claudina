# Configuración de Google OAuth2 para Claudina

Este documento explica cómo configurar el login con Google usando django-allauth.

## 📋 Prerrequisitos

1. Una cuenta de Google
2. Acceso a [Google Cloud Console](https://console.cloud.google.com/)

## 🔧 Pasos para Configurar

### 1. Crear un Proyecto en Google Cloud Console

1. Ve a [Google Cloud Console](https://console.cloud.google.com/)
2. Crea un nuevo proyecto o selecciona uno existente
3. Anota el **Project ID**

### 2. Habilitar Google+ API

1. En el menú lateral, ve a **APIs & Services** > **Library**
2. Busca "Google+ API" o "Google Identity"
3. Haz clic en **Enable**

### 3. Crear Credenciales OAuth 2.0

1. Ve a **APIs & Services** > **Credentials**
2. Haz clic en **Create Credentials** > **OAuth client ID**
3. Si es la primera vez, configura la **OAuth consent screen**:
   - Tipo de aplicación: **External** (para desarrollo)
   - Completa la información básica (nombre, email de soporte)
   - Guarda y continúa
4. Crea el **OAuth Client ID**:
   - Tipo: **Web application**
   - Nombre: "Claudina MVP" (o el que prefieras)
   - **Authorized JavaScript origins**:
     - `http://localhost:8000` (para desarrollo local)
     - `https://tudominio.com` (para producción)
   - **Authorized redirect URIs**:
     - `http://localhost:8000/accounts/google/login/callback/` (desarrollo)
     - `https://tudominio.com/accounts/google/login/callback/` (producción)
5. Guarda y copia el **Client ID** y **Client Secret**

### 4. Configurar en Django

Edita tu archivo `.env` y agrega:

```env
# Google OAuth2
GOOGLE_OAUTH2_CLIENT_ID=tu-client-id-aqui
GOOGLE_OAUTH2_CLIENT_SECRET=tu-client-secret-aqui
```

### 5. Actualizar settings.py

El archivo `settings.py` ya está configurado, pero necesitas agregar las credenciales en el admin de Django:

1. Ejecuta las migraciones (si no lo has hecho):
```bash
docker compose exec web python claudina/manage.py migrate
```

2. Crea un superusuario (si no existe):
```bash
docker compose exec web python claudina/manage.py createsuperuser
```

3. Accede al admin: http://localhost:8000/admin

4. Ve a **Sites** y asegúrate de que existe un sitio con dominio `example.com` (o cámbialo a `localhost:8000`)

5. Ve a **Social applications** y crea una nueva:
   - **Provider**: Google
   - **Name**: Claudina Google OAuth
   - **Client id**: Tu Client ID de Google
   - **Secret key**: Tu Client Secret de Google
   - **Sites**: Selecciona el sitio (localhost:8000 o example.com)

### 6. Probar el Login

1. Ve a http://localhost:8000/accounts/login/
2. Deberías ver un botón "Sign in with Google"
3. Haz clic y autentícate con tu cuenta de Google

## 🐛 Troubleshooting

### Error: "Redirect URI mismatch"

- Verifica que la URL en **Authorized redirect URIs** en Google Cloud Console coincida exactamente con:
  - `http://localhost:8000/accounts/google/login/callback/` (sin trailing slash también puede funcionar)

### Error: "Invalid client"

- Verifica que el **Client ID** y **Client Secret** en el admin de Django sean correctos
- Asegúrate de que no haya espacios extra

### No aparece el botón de Google

- Verifica que `allauth.socialaccount.providers.google` esté en `INSTALLED_APPS`
- Revisa que hayas creado la Social Application en el admin

### En producción

1. Cambia las URLs en Google Cloud Console a tu dominio de producción
2. Actualiza el sitio en Django admin al dominio correcto
3. Asegúrate de que `DEBUG=False` y `ALLOWED_HOSTS` esté configurado

## 📚 Referencias

- [Django Allauth Documentation](https://django-allauth.readthedocs.io/)
- [Google OAuth 2.0 Documentation](https://developers.google.com/identity/protocols/oauth2)


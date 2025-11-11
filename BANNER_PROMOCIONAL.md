# 🎯 Banner Promocional

Sistema de banner promocional para mostrar mensajes importantes en la parte superior del sitio.

## 📍 Ubicación

El banner aparece en la parte superior de todas las páginas del sitio, justo arriba del navbar principal.

## 🎨 Características

- **Banner amarillo** con mensaje personalizable
- **Botón de cierre** para que los usuarios puedan ocultarlo
- **Persistencia de sesión**: Si un usuario cierra el banner, permanece cerrado durante su sesión
- **Solo un banner activo**: Al activar un nuevo banner, los demás se desactivan automáticamente

## 🛠️ Cómo Crear/Editar un Banner

### Desde el Panel de Administración

1. Accede al admin de Django: `http://localhost:8000/admin`
2. Ve a **Shop** > **Banners Promocionales**
3. Haz clic en **"Añadir Banner Promocional"** (o edita uno existente)
4. Completa el formulario:
   - **Mensaje**: El texto que aparecerá en el banner (máximo 200 caracteres)
   - **Activo**: Marca esta casilla para activar el banner
5. Haz clic en **"Guardar"**

### Características del Admin

- **Vista previa**: Puedes ver cómo se verá el banner antes de guardarlo
- **Lista de banners**: Ver todos los banners creados con su estado (activo/inactivo)
- **Edición rápida**: Puedes activar/desactivar banners directamente desde la lista
- **Búsqueda**: Buscar banners por mensaje
- **Auto-desactivación**: Al activar un banner, los demás se desactivan automáticamente

## 💡 Ejemplos de Mensajes

- `DESCUENTOS POR EL DÍA DE LA TRADICIÓN SOLO POR HOY`
- `¡ENVÍO GRATIS EN COMPRAS MAYORES A $50.000!`
- `NUEVOS PRODUCTOS DISPONIBLES - MIRA NUESTRAS OFERTAS`
- `BLACK FRIDAY: 30% OFF EN TODOS LOS PRODUCTOS`

## 🔧 Personalización

El color del banner se puede personalizar editando las variables CSS en `claudina/static/css/theme.css`:

```css
:root {
    --banner-bg: #FFD700;      /* Color de fondo (amarillo por defecto) */
    --banner-text: #000000;    /* Color del texto (negro por defecto) */
}
```

## 📝 Notas Técnicas

- El banner solo se muestra si hay un banner activo en la base de datos
- Si no hay banners activos, el banner no se muestra
- El cierre del banner se guarda en `sessionStorage`, por lo que se restablece al cerrar el navegador
- Solo puede haber un banner activo a la vez (se gestiona automáticamente)

## 🚀 Próximos Pasos

1. **Crear migraciones** (si aún no lo has hecho):
   ```bash
   make makemigrations
   make migrate
   ```

2. **Crear tu primer banner**:
   - Ve al admin
   - Crea un banner con un mensaje promocional
   - Actívalo
   - ¡Listo! El banner aparecerá en el sitio



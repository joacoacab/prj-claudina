# Personalización de Colores y Tema

Este directorio contiene los archivos CSS para personalizar la apariencia de la tienda.

## 📁 Archivos

- `theme.css` - Archivo principal con variables CSS y estilos del tema (modo claro y oscuro)

## 🎨 Cómo Personalizar los Colores

Para cambiar los colores de la tienda según las preferencias de tu cliente, edita el archivo `theme.css` y modifica las variables CSS en la sección `:root` (modo claro).

### Variables Principales

```css
:root {
    /* Colores principales */
    --primary-color: #007bff;        /* Color principal (botones, enlaces) */
    --primary-hover: #0056b3;        /* Color hover del principal */
    --secondary-color: #6c757d;      /* Color secundario */
    --success-color: #28a745;        /* Color de éxito (envío gratis) */
    --danger-color: #dc3545;        /* Color de peligro (badge carrito) */
    
    /* Banner promocional */
    --banner-bg: #FFD700;            /* Fondo del banner amarillo */
    --banner-text: #000000;          /* Texto del banner */
    
    /* Navbar */
    --navbar-bg: #ffffff;            /* Fondo del navbar */
    --navbar-text: #333333;          /* Texto del navbar */
    --navbar-hover: #007bff;         /* Color hover del navbar */
    
    /* Fondos y texto */
    --bg-primary: #ffffff;           /* Fondo principal */
    --bg-secondary: #f8f9fa;         /* Fondo secundario */
    --text-primary: #333333;         /* Texto principal */
    --text-secondary: #6c757d;       /* Texto secundario */
    
    /* Y muchas más... */
}
```

### Ejemplo de Personalización

Si tu cliente quiere usar colores morados en lugar de azules:

```css
:root {
    --primary-color: #6f42c1;        /* Morado */
    --primary-hover: #5a32a3;        /* Morado oscuro */
    --navbar-hover: #6f42c1;         /* Morado para hover */
    /* ... */
}
```

## 🌙 Modo Oscuro

El modo oscuro está implementado automáticamente. Los usuarios pueden alternar entre modo claro y oscuro usando el botón en el navbar.

Las variables del modo oscuro están en `[data-theme="dark"]` y puedes personalizarlas también si lo deseas.

## 📝 Notas

- Los cambios en `theme.css` se aplicarán a toda la aplicación
- No es necesario modificar otros archivos para cambiar colores
- El modo oscuro mantiene automáticamente la coherencia de colores
- La preferencia del modo oscuro se guarda en el navegador del usuario

## 🔄 Recargar Cambios

Después de modificar `theme.css`:

1. Si estás en desarrollo, recarga la página (Ctrl+F5 para forzar recarga)
2. Si estás en producción, ejecuta `collectstatic`:
   ```bash
   make collectstatic
   ```



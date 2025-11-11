/**
 * Sistema de tema (modo claro/oscuro) para Claudina
 * Guarda la preferencia del usuario en localStorage
 */

(function() {
    'use strict';
    
    // Obtener el tema actual o usar el predeterminado
    function getTheme() {
        return localStorage.getItem('theme') || 'light';
    }
    
    // Establecer el tema
    function setTheme(theme) {
        document.documentElement.setAttribute('data-theme', theme);
        localStorage.setItem('theme', theme);
        
        // Actualizar el icono del toggle
        updateThemeIcon(theme);
    }
    
    // Actualizar el icono del toggle
    function updateThemeIcon(theme) {
        const toggleBtn = document.getElementById('theme-toggle');
        const toggleBtnMobile = document.getElementById('theme-toggle-mobile');
        
        const icon = theme === 'dark' ? 'fa-sun' : 'fa-moon';
        const title = theme === 'dark' ? 'Cambiar a modo claro' : 'Cambiar a modo oscuro';
        const text = theme === 'dark' ? 'Cambiar a Modo Claro' : 'Cambiar a Modo Oscuro';
        
        if (toggleBtn) {
            toggleBtn.innerHTML = `<i class="fas ${icon}"></i>`;
            toggleBtn.setAttribute('title', title);
        }
        
        if (toggleBtnMobile) {
            toggleBtnMobile.innerHTML = `<i class="fas ${icon}"></i> ${text}`;
            toggleBtnMobile.setAttribute('title', title);
        }
    }
    
    // Toggle del tema
    function toggleTheme() {
        const currentTheme = getTheme();
        const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
        setTheme(newTheme);
    }
    
    // Inicializar el tema al cargar la página
    document.addEventListener('DOMContentLoaded', function() {
        const savedTheme = getTheme();
        setTheme(savedTheme);
        
        // Agregar event listener a los botones de toggle (desktop y móvil)
        const toggleBtn = document.getElementById('theme-toggle');
        const toggleBtnMobile = document.getElementById('theme-toggle-mobile');
        
        if (toggleBtn) {
            toggleBtn.addEventListener('click', toggleTheme);
        }
        
        if (toggleBtnMobile) {
            toggleBtnMobile.addEventListener('click', toggleTheme);
        }
    });
    
    // Exponer función globalmente por si se necesita desde otros scripts
    window.toggleTheme = toggleTheme;
    window.getTheme = getTheme;
    window.setTheme = setTheme;
})();


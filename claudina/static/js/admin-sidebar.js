/**
 * Funcionalidad del Sidebar de Administración
 */

(function() {
    'use strict';
    
    const sidebar = document.getElementById('adminSidebar');
    const toggleBtn = document.getElementById('adminSidebarToggle');
    const closeBtn = document.getElementById('closeSidebar');
    const overlay = document.getElementById('adminSidebarOverlay');
    
    if (!sidebar || !toggleBtn) return;
    
    // Función para abrir el sidebar
    function openSidebar() {
        sidebar.classList.add('open');
        overlay.classList.add('active');
        document.body.classList.add('sidebar-open');
        
        // Guardar estado en localStorage
        localStorage.setItem('adminSidebarOpen', 'true');
    }
    
    // Función para cerrar el sidebar
    function closeSidebar() {
        sidebar.classList.remove('open');
        overlay.classList.remove('active');
        document.body.classList.remove('sidebar-open');
        
        // Guardar estado en localStorage
        localStorage.setItem('adminSidebarOpen', 'false');
    }
    
    // Función para toggle
    function toggleSidebar() {
        if (sidebar.classList.contains('open')) {
            closeSidebar();
        } else {
            openSidebar();
        }
    }
    
    // Event listeners
    if (toggleBtn) {
        toggleBtn.addEventListener('click', toggleSidebar);
    }
    
    if (closeBtn) {
        closeBtn.addEventListener('click', closeSidebar);
    }
    
    if (overlay) {
        overlay.addEventListener('click', closeSidebar);
    }
    
    // Cerrar con ESC
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape' && sidebar.classList.contains('open')) {
            closeSidebar();
        }
    });
    
    // Restaurar estado al cargar la página
    const savedState = localStorage.getItem('adminSidebarOpen');
    if (savedState === 'true') {
        // No abrir automáticamente, dejar que el usuario lo abra manualmente
        // openSidebar();
    }
    
    // Marcar item activo según la URL actual
    const currentPath = window.location.pathname;
    const navItems = sidebar.querySelectorAll('.admin-nav-item');
    
    navItems.forEach(item => {
        const href = item.getAttribute('href');
        if (href && currentPath.startsWith(href)) {
            item.classList.add('active');
        }
    });
})();


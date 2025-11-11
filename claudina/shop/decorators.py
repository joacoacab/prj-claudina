"""
Decoradores para control de acceso a vistas de administración.
"""
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def staff_required(view_func):
    """
    Decorador que verifica que el usuario sea staff o superuser.
    Redirige al login si no está autenticado, o a home si no es staff.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, 'Debes iniciar sesión para acceder a esta sección.')
            return redirect('account_login')
        if not (request.user.is_staff or request.user.is_superuser):
            messages.error(request, 'No tienes permisos para acceder a esta sección.')
            return redirect('shop:product_list')
        return view_func(request, *args, **kwargs)
    return wrapper


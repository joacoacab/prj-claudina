"""
Context processors para la app shop.
"""
from .models import PromoBanner, Category


def promo_banner(request):
    """Agrega el banner promocional activo y categorías al contexto."""
    return {
        'promo_banner': PromoBanner.get_active(),
        'categories': Category.objects.filter(active=True).order_by('name')
    }


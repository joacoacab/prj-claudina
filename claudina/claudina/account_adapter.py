"""
Adapter personalizado para django-allauth que permite login tradicional
sin requerir email (solo para usuarios Django normales, no OAuth).
"""
from allauth.account.adapter import DefaultAccountAdapter


class CustomAccountAdapter(DefaultAccountAdapter):
    """Adapter que permite login tradicional sin requerir email."""
    
    def is_open_for_signup(self, request):
        """Permite registro tanto con email como sin email."""
        return True


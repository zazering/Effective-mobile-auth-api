from rest_framework.authentication import BaseAuthentication
from drf_spectacular.extensions import OpenApiAuthenticationExtension

class MiddlewareAuthentication(BaseAuthentication):
    """
    Мост между нашим кастомным Middleware и Django REST Framework.
    Позволяет DRF увидеть пользователя, которого Middleware положил в request.
    """
    def authenticate(self, request):
        user = getattr(request._request, 'user', None)
        if user and user.is_authenticated:
            return (user, None)
        return None

class CustomJWTTokenAuthScheme(OpenApiAuthenticationExtension):
    target_class = 'core.presentation.authentication.MiddlewareAuthentication'
    name = 'jwtAuth' # Название схемы

    def get_security_definition(self, auto_schema):
        return {
            'type': 'http',
            'scheme': 'bearer',
            'bearerFormat': 'JWT',
        }
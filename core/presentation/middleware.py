from django.http import JsonResponse
from core.business_logic.services import decode_jwt_token
from core.business_logic.exceptions import AuthError
from core.data_access.models import User


class JWTAuthenticationMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        auth_header = request.META.get('HTTP_AUTHORIZATION')
        # request.user = None
        if auth_header and auth_header.startswith('Bearer '):
            token = auth_header.split(' ')[1]
            try:
                payload = decode_jwt_token(token)
                user = User.objects.get(id=payload['user_id'])
                if not user.is_active:
                    return JsonResponse({"error": "Аккаунт удален или заблокирован"}, status=403)
                request.user = user

            except AuthError as e:
                return JsonResponse({"error": str(e)}, status=401)
            except User.DoesNotExist:
                return JsonResponse({"error": "Пользователь из токена не найден"}, status=401)

        response = self.get_response(request)
        return response

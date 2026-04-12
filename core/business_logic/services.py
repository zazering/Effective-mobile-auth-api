from datetime import timedelta
from django.conf import settings
from core.data_access.models import User
import jwt
from django.utils import timezone
from core.data_access.models import AccessRoleRules
from .exceptions import TokenExpiredError, InvalidTokenError, InvalidCredentialsError
from .decorators import log_error_aspect

def generate_jwt_token(user: User) -> str:
    """ Генерируем JWT токен для пользователя"""
    payload = {
        'user_id': user.id,
        'email': user.email,
        'role': user.role.name if user.role else None,
        'exp': timezone.now() + timedelta(days=1),
        'iat': timezone.now(),
    }
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')
    return token

def decode_jwt_token(token: str) -> dict | None:
    """ Расшифровывает токен и возвращает payload, если он валиден"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        raise TokenExpiredError("Срок действия токена истек")
    except jwt.InvalidTokenError:
        raise InvalidTokenError("Недействительный токен")

@log_error_aspect
def authenticate_user(email: str, password: str) -> User | None:
    """Проверяет учетные данные и возвращает пользователя"""
    try:
        user = User.objects.get(email=email)
        if user.check_password(password) and user.is_active:
            return user
        else:
            raise InvalidCredentialsError("Неверный email или пароль")
    except User.DoesNotExist:
        raise InvalidCredentialsError("Неверный email или пароль")

@log_error_aspect
def check_permission(user: User, element_name: str, action: str) -> bool:
    """
    Проверяем, есть ли у пользователя права на действие с объектом
    action может быть:'create', 'read', 'update', 'delete', 'approve'
    """
    if not user.role or not user.is_active:
        return False

    try:
        rule = AccessRoleRules.objects.get(
            role=user.role,
            business_element__name=element_name
        )
        match action:
            case 'create':
                return rule.can_create
            case 'read':
                return rule.can_read or rule.can_read_all
            case 'update':
                return rule.can_update or rule.can_update_all
            case 'delete':
                return rule.can_delete or rule.can_delete_all
            case 'approve':
                return rule.can_approve
            case _:
                return False
    except AccessRoleRules.DoesNotExist:
        return False

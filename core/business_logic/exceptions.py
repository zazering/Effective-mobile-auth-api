class AuthError(Exception):
    """Базовое исключение для ошибок авторизации"""
    pass

class TokenExpiredError(AuthError):
    pass

class InvalidTokenError(AuthError):
    pass

class InvalidCredentialsError(AuthError):
    pass

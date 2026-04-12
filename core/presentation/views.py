from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from core.business_logic.services import authenticate_user, generate_jwt_token
from core.business_logic.exceptions import InvalidCredentialsError
from .permissions import HasRoleAccess
from rest_framework.permissions import IsAuthenticated
from .serializers import UserRegistrationSerializer, UserProfileSerializer
from rest_framework import viewsets
from rest_framework.permissions import IsAdminUser
from .serializers import AccessRoleRulesSerializer
from core.data_access.models import AccessRoleRules
from drf_spectacular.utils import extend_schema
from .serializers import (
    UserRegistrationSerializer,
    UserProfileSerializer,
    AccessRoleRulesSerializer,
    UserLoginSerializer
)


class RegisterView(APIView):
    """Эндпоинт для регистрации нового пользователя"""
    @extend_schema(request=UserRegistrationSerializer)
    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response(
                {"message": "Пользователь успешно зарегистрирован"},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """Эндпоинт для входа и получения JWT токена"""
    @extend_schema(request=UserLoginSerializer)
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        if not email or not password:
            return Response({"error": "Email и пароль обязательны"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            user = authenticate_user(email, password)
            token = generate_jwt_token(user)
            return Response({"token": token}, status=status.HTTP_200_OK)
        except InvalidCredentialsError as e:
            return Response({"error": str(e)}, status=status.HTTP_401_UNAUTHORIZED)


class MockOrderListView(APIView):
    """
    Тестовый эндпоинт для проверки прав на чтение заказов.
    """
    permission_classes = [HasRoleAccess]
    business_element = 'orders'
    action_type = 'read'

    def get(self, request):
        mock_data = [{"id": 1, "item": "Ноутбук", "status": "shipped"},
                     {"id": 2, "item": "Мышка", "status": "processing"}
                     ]
        return Response({"message": "У вас есть доступ к заказам!", "data": mock_data}, status=status.HTTP_200_OK)


class UserProfileView(APIView):
    """Эндпоинт для получения и обновления данных профиля"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request):
        serializer = UserProfileSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class SoftDeleteAccountView(APIView):
    """Мягкое удаление аккаунта (Soft Delete)"""
    permission_classes = [IsAuthenticated]

    def delete(self, request):
        user = request.user
        user.is_active = False
        user.save()
        return Response(
            {"message": "Аккаунт успешно деактивирован. Выполнен выход из системы."},
            status=status.HTTP_200_OK
        )


class LogoutView(APIView):
    """Выход из системы"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        return Response({"message": "Успешный выход из системы"}, status=status.HTTP_200_OK)


class AdminAccessRoleRulesViewSet(viewsets.ModelViewSet):
    """
    API для администратора: CRUD операции над правилами доступа.
    """
    queryset = AccessRoleRules.objects.all()
    serializer_class = AccessRoleRulesSerializer
    permission_classes = [IsAdminUser]

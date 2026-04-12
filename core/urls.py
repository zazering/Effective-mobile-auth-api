from django.urls import path, include
from rest_framework.routers import DefaultRouter
from core.presentation.views import (
    RegisterView, LoginView, MockOrderListView,
    UserProfileView, SoftDeleteAccountView, LogoutView,
    AdminAccessRoleRulesViewSet
)

router = DefaultRouter()
router.register(r'admin/rules', AdminAccessRoleRulesViewSet, basename='admin-rules')

urlpatterns = [
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/logout/', LogoutView.as_view(), name='logout'),

    path('profile/', UserProfileView.as_view(), name='profile'),
    path('profile/delete/', SoftDeleteAccountView.as_view(), name='profile_delete'),

    path('orders/', MockOrderListView.as_view(), name='orders'),

    path('', include(router.urls)),
]
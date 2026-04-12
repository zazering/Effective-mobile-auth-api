from django.test import TestCase
from core.data_access.models import User, Role, BusinessElement, AccessRoleRules
from core.business_logic.services import check_permission


class PermissionServiceTest(TestCase):
    def setUp(self):
        self.role = Role.objects.create(name="Manager")
        self.user = User.objects.create_user(
            email="manager@test.com",
            password="password123",
            role=self.role
        )
        self.element = BusinessElement.objects.create(name="orders")

    def test_check_permission_success(self):
        """Тест: пользователь получает доступ, если правило существует"""
        AccessRoleRules.objects.create(role=self.role, business_element=self.element, can_read=True)

        result = check_permission(self.user, "orders", "read")
        self.assertTrue(result)

    def test_check_permission_denied(self):
        """Тест: отказ в доступе, если правила нет"""
        result = check_permission(self.user, "orders", "read")
        self.assertFalse(result)

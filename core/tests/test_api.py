from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from core.data_access.models import AccessRoleRules
from .factories import UserFactory, RoleFactory, BusinessElementFactory


class AuthIntegrationTest(APITestCase):
    def setUp(self):
        self.role = RoleFactory(name="TestManager")
        self.element = BusinessElementFactory(name="orders")

        self.user = UserFactory(email="test@user.com", password="secure_pass", role=self.role)
        AccessRoleRules.objects.create(role=self.role, business_element=self.element, can_read_all=True)

        self.login_url = reverse('login')
        self.orders_url = reverse('orders')
        self.delete_url = reverse('profile_delete')

    def test_soft_delete_prevents_login(self):
        """Тест: После мягкого удаления пользователь не может получить токен"""
        response = self.client.post(self.login_url, {"email": "test@user.com", "password": "secure_pass"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        token = response.data['token']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        delete_response = self.client.delete(self.delete_url)
        self.assertEqual(delete_response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)

        failed_login_response = self.client.post(self.login_url, {"email": "test@user.com", "password": "secure_pass"})
        self.assertEqual(failed_login_response.status_code, status.HTTP_403_FORBIDDEN)
        response_data = failed_login_response.json()
        self.assertIn("аккаунт удален или заблокирован", str(response_data).lower())


    def test_deleted_user_token_invalid(self):
        """Тест: Старый токен удаленного пользователя больше не работает"""
        response = self.client.post(self.login_url, {"email": "test@user.com", "password": "secure_pass"})
        token = response.data['token']
        self.user.is_active = False
        self.user.save()
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        orders_response = self.client.get(self.orders_url)
        self.assertEqual(orders_response.status_code, status.HTTP_403_FORBIDDEN)

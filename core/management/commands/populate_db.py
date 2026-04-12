from django.core.management.base import BaseCommand
from core.data_access.models import Role, User, BusinessElement, AccessRoleRules


class Command(BaseCommand):
    help = 'Заполняет базу данных тестовыми данными для демонстрации RBAC'
    def handle(self, *args, **kwargs):
        self.stdout.write("Начинаем генерацию тестовых данных...")

        admin_role, _ = Role.objects.get_or_create(name='Администратор', description='Полный доступ')
        manager_role, _ = Role.objects.get_or_create(name='Менеджер', description='Доступ к заказам')
        user_role, _ = Role.objects.get_or_create(name='Пользователь', description='Без доступа к админке')
        orders_element, _ = BusinessElement.objects.get_or_create(name='orders')

        AccessRoleRules.objects.get_or_create(
            role=manager_role, business_element=orders_element,
            defaults={'can_read': True, 'can_read_all': True, 'can_create': True}
        )
        AccessRoleRules.objects.get_or_create(
            role=admin_role, business_element=orders_element,
            defaults={'can_read_all': True, 'can_create': True, 'can_update_all': True, 'can_delete_all': True}
        )
        if not User.objects.filter(email='admin@test.com').exists():
            User.objects.create_user(
                email='admin@test.com', password='adminpassword',
                first_name='Иван', last_name='Грозный',
                role=admin_role, is_staff=True
            )
        if not User.objects.filter(email='manager@test.com').exists():
            User.objects.create_user(
                email='manager@test.com', password='managerpassword',
                first_name='Петр', last_name='Первый',
                role=manager_role
            )

        self.stdout.write(self.style.SUCCESS("База данных успешно заполнена!"))
        self.stdout.write("Тестовые аккаунты:")
        self.stdout.write("- admin@test.com / adminpassword")
        self.stdout.write("- manager@test.com / managerpassword")

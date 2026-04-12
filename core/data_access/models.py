from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager


class Role(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name


class CustomManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email обязателен")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('is_staff', True)
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser):
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    middle_name = models.CharField(max_length=50, blank=True, null=True)
    email = models.EmailField(unique=True)

    role = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True, related_name="users")

    is_staff = models.BooleanField(default=False) # так как это не Django user
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = CustomManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name',  'last_name']

    def has_perm(self, perm, obj=None):
        return self.is_staff

    def has_module_perms(self, app_label):
        return self.is_staff

    def __str__(self):
        return f"{self.email} - {self.first_name}"

class BusinessElement(models.Model):
    """
    Справочник бизнес-объектов системы, к которым мы настраиваем доступ.
    Примеры: 'users', 'products', 'orders', 'roles'.
    """
    name = models.CharField(max_length=100, unique=True, verbose_name="Название ресурса")
    description = models.TextField(blank=True, null=True, verbose_name="Описание")

    def __str__(self):
        return self.name


class AccessRoleRules(models.Model):
    role = models.ForeignKey('Role', on_delete=models.CASCADE, related_name='access_rules', verbose_name="Роль")
    business_element = models.ForeignKey(BusinessElement, on_delete=models.CASCADE, related_name='access_rules',
                                         verbose_name="Бизнес-объект")

    can_create = models.BooleanField(default=False, verbose_name="Создание")
    can_read = models.BooleanField(default=False, verbose_name="Чтение (свои)")
    can_update = models.BooleanField(default=False, verbose_name="Изменение (свои)")
    can_delete = models.BooleanField(default=False, verbose_name="Удаление (свои)")
    can_approve = models.BooleanField(default=False, verbose_name="Утверждение")

    can_read_all = models.BooleanField(default=False, verbose_name="Чтение (все)")
    can_update_all = models.BooleanField(default=False, verbose_name="Изменение (все)")
    can_delete_all = models.BooleanField(default=False, verbose_name="Удаление (все)")

    class Meta:
        app_label = 'core'
        unique_together = ('role', 'business_element')
        verbose_name = "Access role rule"
        verbose_name_plural = "Access role rules"

    def __str__(self):
        return f"{self.role} -> {self.business_element}"

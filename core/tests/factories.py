import factory
from core.data_access.models import User, Role, BusinessElement


class RoleFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Role
    name = factory.Faker('job')


class BusinessElementFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = BusinessElement
    name = 'orders'


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    email = factory.Faker('email')
    first_name = factory.Faker('first_name')
    last_name = factory.Faker('last_name')
    role = factory.SubFactory(RoleFactory)
    is_active = True
    @factory.post_generation
    def password(self, create, extracted, **kwargs):
        password = extracted if extracted else 'defaultpassword123'
        self.set_password(password)

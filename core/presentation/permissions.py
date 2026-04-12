from rest_framework.permissions import BasePermission
from core.business_logic.services import check_permission


class HasRoleAccess(BasePermission):
    """
    Кастомный класс проверки прав доступа на основе ролей и бизнес-элементов.
    Ожидает, что у View заданы атрибуты `business_element` и `action_type`.
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        element_name = getattr(view, 'business_element', None)
        action = getattr(view, 'action_type', None)
        if not element_name or not action:
            return False

        return check_permission(request.user, element_name, action)

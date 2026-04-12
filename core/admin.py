from django.contrib import admin
from .models import User, Role, BusinessElement, AccessRoleRules

admin.site.register(User)
admin.site.register(Role)
admin.site.register(BusinessElement)

@admin.register(AccessRoleRules)
class AccessRoleRulesAdmin(admin.ModelAdmin):
    list_display = ('role', 'business_element', 'can_read', 'can_read_all')
    list_filter = ('role', 'business_element')
from django.contrib import admin
from .models import CustomUser, Profile

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    
    list_display = ('username', 'email', 'role', 'is_staff')
    list_filter = ('role', 'is_staff')

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'get_role', 'graduation', 'skills', 'cert1_verified', 'cert2_verified', 'cert3_verified')
    list_editable = ('cert1_verified', 'cert2_verified', 'cert3_verified')
    list_filter = ('user__role', 'cert1_verified', 'cert2_verified', 'cert3_verified')

    def get_role(self, obj):
        return obj.user.role
    get_role.short_description = 'Role'

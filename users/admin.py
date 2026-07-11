from typing import Tuple, Optional
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.safestring import mark_safe, SafeString

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """
    Адміністративний клас для розширеного управління профілями користувачів у системі.
    """
    list_display: Tuple[str, ...] = ('id', 'username', 'email', 'role', 'karma', 'get_avatar', 'is_staff')
    list_display_links: Tuple[str, ...] = ('id', 'username', 'email')
    list_filter: Tuple[str, ...] = ('role', 'is_staff', 'is_superuser', 'is_active')
    search_fields: Tuple[str, ...] = ('username', 'email', 'github_username')
    ordering: Tuple[str, ...] = ('-id',)

    fieldsets: Tuple[Tuple[Optional[str], dict], ...] = UserAdmin.fieldsets + (
        ('Дополнительная информация', {
            'fields': ('role', 'bio', 'github_username', 'karma', 'avatar')
        }),
    )

    add_fieldsets: Tuple[Tuple[Optional[str], dict], ...] = UserAdmin.add_fieldsets + (
        ('Обязательные данные', {
            'fields': ('email',)
        }),
        ('Дополнительная информация', {
            'fields': ('role', 'bio', 'github_username', 'karma', 'avatar')
        }),
    )

    def get_avatar(self, obj: User) -> SafeString | str:
        if obj.avatar:
            return mark_safe(
                f'<img src="{obj.avatar.url}" width="35" height="35" style="border-radius: 50%; object-fit: cover;" />'
            )
        return "❌"

    get_avatar.short_description = "Аватар"

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ("username", "email", "is_online", "last_seen", "is_staff")
    fieldsets = UserAdmin.fieldsets + (
        ("Presence", {"fields": ("is_online", "last_seen")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "Presence",
            {
                "fields": ("email", "is_online", "last_seen"),
            },
        ),
    )


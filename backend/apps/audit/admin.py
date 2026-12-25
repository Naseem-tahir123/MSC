from typing import Any

from django.contrib import admin
from django.http import HttpRequest

from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    """Read-only view of the audit trail (FR-ADM-03, AC-2): no add, change or delete."""

    list_display = (
        "at",
        "actor",
        "action",
        "entity_type",
        "entity_id",
        "ip",
        "flagged",
        "request_id",
    )
    list_filter = ("action", "entity_type", "flagged", "at")
    search_fields = ("action", "entity_id", "actor__email")
    list_select_related = ("actor",)
    readonly_fields = (
        "actor",
        "action",
        "entity_type",
        "entity_id",
        "before_state",
        "after_state",
        "ip",
        "request_id",
        "flagged",
        "at",
    )
    date_hierarchy = "at"
    ordering = ("-at", "-id")

    def has_add_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        return False

    def has_change_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        return False

    def has_delete_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        return False

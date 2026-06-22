from django.contrib import admin
from .models import AuditLog, SensitiveOperationConfirm


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ['username', 'action', 'resource_type', 'resource_name', 'ip_address', 'is_sensitive', 'created_at']
    list_filter = ['action', 'resource_type', 'is_sensitive', 'created_at']
    search_fields = ['username', 'resource_name', 'ip_address']
    ordering = ['-created_at']
    readonly_fields = [f.name for f in AuditLog._meta.get_fields()]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(SensitiveOperationConfirm)
class SensitiveOperationConfirmAdmin(admin.ModelAdmin):
    list_display = ['operation_type', 'target_type', 'target_id', 'requester', 'status', 'created_at']
    list_filter = ['operation_type', 'target_type', 'status']
    search_fields = ['operation_type', 'target_type']
    ordering = ['-created_at']

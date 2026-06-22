from django.db import models
from django.contrib.auth import get_user_model
import secrets
from datetime import timedelta
from django.utils import timezone

User = get_user_model()


class AuditLog(models.Model):
    ACTION_CREATE = 'create'
    ACTION_UPDATE = 'update'
    ACTION_DELETE = 'delete'
    ACTION_LOGIN = 'login'
    ACTION_LOGOUT = 'logout'
    ACTION_PUBLISH = 'publish'
    ACTION_UNPUBLISH = 'unpublish'
    ACTION_UPLOAD = 'upload'
    ACTION_EXPORT = 'export'
    ACTION_IMPORT = 'import'
    ACTION_CHOICES = (
        (ACTION_CREATE, '创建'),
        (ACTION_UPDATE, '更新'),
        (ACTION_DELETE, '删除'),
        (ACTION_LOGIN, '登录'),
        (ACTION_LOGOUT, '登出'),
        (ACTION_PUBLISH, '发布'),
        (ACTION_UNPUBLISH, '下线'),
        (ACTION_UPLOAD, '上传'),
        (ACTION_EXPORT, '导出'),
        (ACTION_IMPORT, '导入'),
    )

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                             related_name='audit_logs', verbose_name='操作用户')
    username = models.CharField(max_length=64, null=True, blank=True, verbose_name='用户名')
    action = models.CharField(max_length=64, choices=ACTION_CHOICES, verbose_name='操作类型')
    resource_type = models.CharField(max_length=64, verbose_name='资源类型')
    resource_id = models.BigIntegerField(null=True, blank=True, verbose_name='资源ID')
    resource_name = models.CharField(max_length=255, null=True, blank=True, verbose_name='资源名称')
    method = models.CharField(max_length=16, null=True, blank=True, verbose_name='HTTP方法')
    request_url = models.CharField(max_length=1024, null=True, blank=True, verbose_name='请求URL')
    request_params = models.JSONField(null=True, blank=True, verbose_name='请求参数')
    old_value = models.JSONField(null=True, blank=True, verbose_name='修改前数据')
    new_value = models.JSONField(null=True, blank=True, verbose_name='修改后数据')
    ip_address = models.CharField(max_length=64, null=True, blank=True, verbose_name='IP地址')
    user_agent = models.CharField(max_length=512, null=True, blank=True, verbose_name='User Agent')
    status_code = models.IntegerField(null=True, blank=True, verbose_name='响应状态码')
    error_message = models.TextField(null=True, blank=True, verbose_name='错误信息')
    duration_ms = models.IntegerField(null=True, blank=True, verbose_name='耗时(毫秒)')
    is_sensitive = models.BooleanField(default=False, verbose_name='是否敏感操作')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='操作时间')

    class Meta:
        db_table = 'audit_log'
        ordering = ['-created_at']
        verbose_name = '审计日志'
        verbose_name_plural = '审计日志'
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['action']),
            models.Index(fields=['resource_type', 'resource_id']),
            models.Index(fields=['created_at']),
            models.Index(fields=['is_sensitive']),
        ]

    def __str__(self):
        return f'{self.username} - {self.get_action_display()} - {self.resource_type}'


class SensitiveOperationConfirm(models.Model):
    STATUS_PENDING = 0
    STATUS_CONFIRMED = 1
    STATUS_REJECTED = 2
    STATUS_EXPIRED = 3
    STATUS_CHOICES = (
        (STATUS_PENDING, '待确认'),
        (STATUS_CONFIRMED, '已确认'),
        (STATUS_REJECTED, '已拒绝'),
        (STATUS_EXPIRED, '已过期'),
    )

    operation_type = models.CharField(max_length=64, verbose_name='操作类型')
    target_type = models.CharField(max_length=32, verbose_name='目标类型')
    target_id = models.BigIntegerField(verbose_name='目标ID')
    operation_data = models.JSONField(null=True, blank=True, verbose_name='操作数据')
    requester = models.ForeignKey(User, on_delete=models.PROTECT, related_name='requested_confirmations',
                                  verbose_name='申请人')
    approver = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='approved_confirmations', verbose_name='审批人')
    confirm_code = models.CharField(max_length=32, unique=True, verbose_name='确认码')
    confirm_code_expires = models.DateTimeField(verbose_name='确认码过期时间')
    status = models.SmallIntegerField(default=STATUS_PENDING, choices=STATUS_CHOICES, verbose_name='状态')
    confirmed_at = models.DateTimeField(null=True, blank=True, verbose_name='确认时间')
    reject_reason = models.CharField(max_length=512, null=True, blank=True, verbose_name='拒绝原因')
    ip_address = models.CharField(max_length=64, null=True, blank=True, verbose_name='IP地址')
    user_agent = models.CharField(max_length=512, null=True, blank=True, verbose_name='User Agent')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'sensitive_operation_confirm'
        ordering = ['-created_at']
        verbose_name = '敏感操作二次确认'
        verbose_name_plural = '敏感操作二次确认'

    def __str__(self):
        return f'{self.operation_type} - {self.get_status_display()}'

    @classmethod
    def generate_confirm_code(cls):
        return secrets.token_urlsafe(16)

    @classmethod
    def create_confirmation(cls, operation_type, target_type, target_id, requester,
                            operation_data=None, valid_minutes=30):
        return cls.objects.create(
            operation_type=operation_type,
            target_type=target_type,
            target_id=target_id,
            operation_data=operation_data,
            requester=requester,
            confirm_code=cls.generate_confirm_code(),
            confirm_code_expires=timezone.now() + timedelta(minutes=valid_minutes),
        )

    def is_expired(self):
        return timezone.now() > self.confirm_code_expires

    def confirm(self, approver):
        if self.is_expired():
            self.status = self.STATUS_EXPIRED
            self.save()
            return False
        self.status = self.STATUS_CONFIRMED
        self.approver = approver
        self.confirmed_at = timezone.now()
        self.save()
        return True

    def reject(self, approver, reason):
        self.status = self.STATUS_REJECTED
        self.approver = approver
        self.reject_reason = reason
        self.save()

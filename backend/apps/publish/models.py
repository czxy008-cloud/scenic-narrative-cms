from django.db import models
from django.contrib.auth import get_user_model
import secrets
from datetime import timedelta
from django.utils import timezone

User = get_user_model()


class PublishRecord(models.Model):
    TYPE_RELEASE = 'release'
    TYPE_PREVIEW = 'preview'
    PUBLISH_TYPE_CHOICES = (
        (TYPE_RELEASE, '正式发布'),
        (TYPE_PREVIEW, '预览发布'),
    )

    CDN_STATUS_PENDING = 'pending'
    CDN_STATUS_SYNCING = 'syncing'
    CDN_STATUS_SUCCESS = 'success'
    CDN_STATUS_FAILED = 'failed'
    CDN_STATUS_CHOICES = (
        (CDN_STATUS_PENDING, '待同步'),
        (CDN_STATUS_SYNCING, '同步中'),
        (CDN_STATUS_SUCCESS, '同步成功'),
        (CDN_STATUS_FAILED, '同步失败'),
    )

    spot = models.ForeignKey('scenic.ScenicSpot', on_delete=models.CASCADE, related_name='publish_records',
                             verbose_name='景点')
    version = models.ForeignKey('scenic.ContentVersion', on_delete=models.CASCADE, related_name='publish_records',
                                verbose_name='版本')
    publish_type = models.CharField(max_length=16, default=TYPE_RELEASE, choices=PUBLISH_TYPE_CHOICES,
                                    verbose_name='发布类型')
    cdn_synced = models.BooleanField(default=False, verbose_name='是否已同步CDN')
    cdn_sync_status = models.CharField(max_length=16, default=CDN_STATUS_PENDING, choices=CDN_STATUS_CHOICES,
                                       verbose_name='CDN同步状态')
    cdn_sync_log = models.TextField(null=True, blank=True, verbose_name='CDN同步日志')
    cdn_synced_at = models.DateTimeField(null=True, blank=True, verbose_name='CDN同步时间')
    preview_qr_code = models.CharField(max_length=1024, null=True, blank=True, verbose_name='预览二维码URL')
    preview_token = models.CharField(max_length=128, null=True, blank=True, verbose_name='预览访问令牌')
    preview_expires_at = models.DateTimeField(null=True, blank=True, verbose_name='预览过期时间')
    operator = models.ForeignKey(User, on_delete=models.PROTECT, related_name='publish_records', verbose_name='操作人')
    remark = models.CharField(max_length=512, null=True, blank=True, verbose_name='备注')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='发布时间')

    class Meta:
        db_table = 'publish_record'
        ordering = ['-created_at']
        verbose_name = '发布记录'
        verbose_name_plural = '发布记录'

    def __str__(self):
        return f'{self.spot.default_name} - {self.get_publish_type_display()}'

    @classmethod
    def generate_preview_token(cls):
        return secrets.token_urlsafe(32)

    @classmethod
    def create_preview_record(cls, spot, version, operator, valid_hours=24):
        token = cls.generate_preview_token()
        expires_at = timezone.now() + timedelta(hours=valid_hours)
        return cls.objects.create(
            spot=spot,
            version=version,
            publish_type=cls.TYPE_PREVIEW,
            preview_token=token,
            preview_expires_at=expires_at,
            operator=operator,
        )

    def is_preview_valid(self):
        if self.publish_type != self.TYPE_PREVIEW:
            return False
        if not self.preview_expires_at:
            return False
        return timezone.now() < self.preview_expires_at

from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class MediaCategory(models.Model):
    parent = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True,
                               related_name='children', verbose_name='父分类')
    name = models.CharField(max_length=128, verbose_name='分类名称')
    code = models.CharField(max_length=64, unique=True, verbose_name='分类编码')
    level = models.IntegerField(default=1, verbose_name='层级')
    path = models.CharField(max_length=1024, null=True, blank=True, verbose_name='层级路径')
    sort_order = models.IntegerField(default=0, verbose_name='排序')
    icon = models.CharField(max_length=255, null=True, blank=True, verbose_name='图标')
    description = models.CharField(max_length=512, null=True, blank=True, verbose_name='描述')
    status = models.SmallIntegerField(default=1, verbose_name='状态')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'media_category'
        ordering = ['level', 'sort_order']
        verbose_name = '媒体分类'
        verbose_name_plural = '媒体分类'

    def __str__(self):
        return self.name


class MediaAsset(models.Model):
    TYPE_IMAGE = 'image'
    TYPE_AUDIO = 'audio'
    TYPE_VIDEO = 'video'
    MEDIA_TYPE_CHOICES = (
        (TYPE_IMAGE, '图片'),
        (TYPE_AUDIO, '音频'),
        (TYPE_VIDEO, '视频'),
    )

    STATUS_NORMAL = 1
    STATUS_REVIEWING = 2
    STATUS_DELETED = 0
    STATUS_CHOICES = (
        (STATUS_NORMAL, '正常'),
        (STATUS_REVIEWING, '审核中'),
        (STATUS_DELETED, '已删除'),
    )

    category = models.ForeignKey(MediaCategory, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='assets', verbose_name='分类')
    media_type = models.CharField(max_length=16, choices=MEDIA_TYPE_CHOICES, verbose_name='素材类型')
    title = models.CharField(max_length=255, verbose_name='素材标题')
    description = models.TextField(null=True, blank=True, verbose_name='素材描述')
    file_name = models.CharField(max_length=255, verbose_name='原始文件名')
    file_path = models.CharField(max_length=512, verbose_name='存储路径')
    file_url = models.CharField(max_length=1024, verbose_name='访问URL')
    thumbnail_url = models.CharField(max_length=1024, null=True, blank=True, verbose_name='缩略图URL')
    file_size = models.BigIntegerField(default=0, verbose_name='文件大小(字节)')
    mime_type = models.CharField(max_length=64, null=True, blank=True, verbose_name='MIME类型')
    width = models.IntegerField(null=True, blank=True, verbose_name='宽度')
    height = models.IntegerField(null=True, blank=True, verbose_name='高度')
    duration = models.IntegerField(null=True, blank=True, verbose_name='时长(秒)')
    md5_hash = models.CharField(max_length=32, null=True, blank=True, verbose_name='MD5哈希')
    tags = models.JSONField(null=True, blank=True, verbose_name='标签')
    meta_data = models.JSONField(null=True, blank=True, verbose_name='扩展元数据')
    uploader = models.ForeignKey(User, on_delete=models.PROTECT, related_name='uploaded_media', verbose_name='上传者')
    status = models.SmallIntegerField(default=STATUS_NORMAL, choices=STATUS_CHOICES, verbose_name='状态')
    is_compressed = models.BooleanField(default=False, verbose_name='是否已压缩')
    cdn_url = models.CharField(max_length=1024, null=True, blank=True, verbose_name='CDN URL')
    cdn_synced_at = models.DateTimeField(null=True, blank=True, verbose_name='CDN同步时间')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'media_asset'
        ordering = ['-created_at']
        verbose_name = '媒体素材'
        verbose_name_plural = '媒体素材'

    def __str__(self):
        return self.title

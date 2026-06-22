from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class ScenicSpot(models.Model):
    STATUS_DRAFT = 1
    STATUS_PENDING = 2
    STATUS_PUBLISHED = 3
    STATUS_OFFLINE = 0
    STATUS_CHOICES = (
        (STATUS_DRAFT, '草稿'),
        (STATUS_PENDING, '待审核'),
        (STATUS_PUBLISHED, '已发布'),
        (STATUS_OFFLINE, '已下线'),
    )

    spot_code = models.CharField(max_length=64, unique=True, verbose_name='景点编码')
    default_name = models.CharField(max_length=255, verbose_name='默认名称')
    spot_type = models.CharField(max_length=32, null=True, blank=True, verbose_name='景点类型')
    parent = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True,
                               related_name='children', verbose_name='父级景点')
    longitude = models.DecimalField(max_digits=10, decimal_places=6, null=True, blank=True, verbose_name='经度')
    latitude = models.DecimalField(max_digits=10, decimal_places=6, null=True, blank=True, verbose_name='纬度')
    cover_image = models.ForeignKey('media.MediaAsset', on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='+', verbose_name='封面图')
    sort_order = models.IntegerField(default=0, verbose_name='排序')
    status = models.SmallIntegerField(default=STATUS_DRAFT, choices=STATUS_CHOICES, verbose_name='状态')
    current_version = models.ForeignKey('ContentVersion', on_delete=models.SET_NULL, null=True, blank=True,
                                        related_name='+', verbose_name='当前编辑版本')
    published_version = models.ForeignKey('ContentVersion', on_delete=models.SET_NULL, null=True, blank=True,
                                          related_name='+', verbose_name='已发布版本')
    creator = models.ForeignKey(User, on_delete=models.PROTECT, related_name='created_spots', verbose_name='创建者')
    published_at = models.DateTimeField(null=True, blank=True, verbose_name='发布时间')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'scenic_spot'
        ordering = ['sort_order', '-created_at']
        verbose_name = '景点'
        verbose_name_plural = '景点'

    def __str__(self):
        return self.default_name


class ContentVersion(models.Model):
    STATUS_EDITING = 1
    STATUS_PENDING = 2
    STATUS_PUBLISHED = 3
    STATUS_ARCHIVED = 4
    STATUS_CHOICES = (
        (STATUS_EDITING, '编辑中'),
        (STATUS_PENDING, '待审核'),
        (STATUS_PUBLISHED, '已发布'),
        (STATUS_ARCHIVED, '已归档'),
    )

    spot = models.ForeignKey(ScenicSpot, on_delete=models.CASCADE, related_name='versions', verbose_name='所属景点')
    version_number = models.IntegerField(default=1, verbose_name='版本号')
    version_label = models.CharField(max_length=64, null=True, blank=True, verbose_name='版本标签')
    change_summary = models.CharField(max_length=512, null=True, blank=True, verbose_name='变更说明')
    base_version = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='derived_versions', verbose_name='基础版本')
    status = models.SmallIntegerField(default=STATUS_EDITING, choices=STATUS_CHOICES, verbose_name='状态')
    cover_image = models.ForeignKey('media.MediaAsset', on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='+', verbose_name='封面图')
    narration_audio = models.ForeignKey('media.MediaAsset', on_delete=models.SET_NULL, null=True, blank=True,
                                        related_name='+', verbose_name='解说音频')
    background_audio = models.ForeignKey('media.MediaAsset', on_delete=models.SET_NULL, null=True, blank=True,
                                         related_name='+', verbose_name='背景音乐')
    video = models.ForeignKey('media.MediaAsset', on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='+', verbose_name='关联视频')
    creator = models.ForeignKey(User, on_delete=models.PROTECT, related_name='created_versions', verbose_name='创建者')
    reviewer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='reviewed_versions', verbose_name='审核者')
    reviewed_at = models.DateTimeField(null=True, blank=True, verbose_name='审核时间')
    review_comment = models.CharField(max_length=1024, null=True, blank=True, verbose_name='审核意见')
    snapshot_data = models.JSONField(null=True, blank=True, verbose_name='内容快照')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'content_version'
        unique_together = ('spot', 'version_number')
        ordering = ['-version_number']
        verbose_name = '内容版本'
        verbose_name_plural = '内容版本'

    def __str__(self):
        return f'{self.spot.default_name} - v{self.version_number}'


class VersionMediaRelation(models.Model):
    ROLE_COVER = 'cover'
    ROLE_GALLERY = 'gallery'
    ROLE_NARRATION = 'narration'
    ROLE_BACKGROUND = 'background'
    ROLE_VIDEO = 'video'
    ROLE_CHOICES = (
        (ROLE_COVER, '封面'),
        (ROLE_GALLERY, '图集'),
        (ROLE_NARRATION, '解说音频'),
        (ROLE_BACKGROUND, '背景音乐'),
        (ROLE_VIDEO, '视频'),
    )

    version = models.ForeignKey(ContentVersion, on_delete=models.CASCADE, related_name='media_relations',
                                verbose_name='版本')
    media = models.ForeignKey('media.MediaAsset', on_delete=models.CASCADE, related_name='version_relations',
                              verbose_name='素材')
    media_role = models.CharField(max_length=32, default=ROLE_GALLERY, choices=ROLE_CHOICES, verbose_name='角色')
    sort_order = models.IntegerField(default=0, verbose_name='排序')
    caption_i18n = models.JSONField(null=True, blank=True, verbose_name='图片说明多语言')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'version_media_relation'
        unique_together = ('version', 'media', 'media_role')
        ordering = ['sort_order']
        verbose_name = '版本素材关联'
        verbose_name_plural = '版本素材关联'

    def __str__(self):
        return f'{self.version} - {self.media_role}'

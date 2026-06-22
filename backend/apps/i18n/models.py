from django.db import models
from django.conf import settings
from django.contrib.auth import get_user_model

User = get_user_model()


class ContentI18n(models.Model):
    LANG_CHOICES = [(code, label) for code, label in settings.LANGUAGE_LABELS.items()]

    TRANS_NOT_STARTED = 0
    TRANS_IN_PROGRESS = 1
    TRANS_COMPLETED = 2
    TRANS_NEED_REVISION = 3
    TRANS_STATUS_CHOICES = (
        (TRANS_NOT_STARTED, '未开始'),
        (TRANS_IN_PROGRESS, '翻译中'),
        (TRANS_COMPLETED, '已完成'),
        (TRANS_NEED_REVISION, '需要修订'),
    )

    version = models.ForeignKey('scenic.ContentVersion', on_delete=models.CASCADE, related_name='i18n_contents',
                                verbose_name='关联版本')
    lang_code = models.CharField(max_length=16, choices=LANG_CHOICES, verbose_name='语言')
    spot_name = models.CharField(max_length=255, null=True, blank=True, verbose_name='景点名称')
    short_description = models.CharField(max_length=512, null=True, blank=True, verbose_name='简短介绍')
    full_description = models.TextField(null=True, blank=True, verbose_name='完整解说词')
    narrative_text = models.TextField(null=True, blank=True, verbose_name='沉浸式叙事文本')
    cultural_story = models.TextField(null=True, blank=True, verbose_name='文化故事')
    historical_background = models.TextField(null=True, blank=True, verbose_name='历史背景')
    tips = models.CharField(max_length=1024, null=True, blank=True, verbose_name='游览提示')
    meta_title = models.CharField(max_length=255, null=True, blank=True, verbose_name='SEO标题')
    meta_keywords = models.CharField(max_length=512, null=True, blank=True, verbose_name='SEO关键词')
    meta_description = models.CharField(max_length=1024, null=True, blank=True, verbose_name='SEO描述')
    translator = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='translations', verbose_name='翻译者')
    translation_status = models.SmallIntegerField(default=TRANS_NOT_STARTED,
                                                   choices=TRANS_STATUS_CHOICES, verbose_name='翻译状态')
    translation_progress = models.IntegerField(default=0, verbose_name='翻译进度(%)')
    reviewed_at = models.DateTimeField(null=True, blank=True, verbose_name='审核时间')
    reviewer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='reviewed_translations', verbose_name='审核者')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'content_i18n'
        unique_together = ('version', 'lang_code')
        ordering = ['lang_code']
        verbose_name = '多语言内容'
        verbose_name_plural = '多语言内容'

    def __str__(self):
        return f'{self.version} - {self.get_lang_code_display()}'

    def calculate_progress(self):
        fields_to_check = [
            self.spot_name, self.short_description, self.full_description,
            self.narrative_text, self.cultural_story, self.historical_background, self.tips
        ]
        filled = sum(1 for f in fields_to_check if f and f.strip())
        total = len(fields_to_check)
        self.translation_progress = int((filled / total) * 100) if total > 0 else 0
        if self.translation_progress == 100:
            self.translation_status = self.TRANS_COMPLETED
        elif self.translation_progress > 0:
            self.translation_status = self.TRANS_IN_PROGRESS
        return self.translation_progress

    def get_missing_fields(self):
        field_labels = {
            'spot_name': '景点名称',
            'short_description': '简短介绍',
            'full_description': '完整解说词',
            'narrative_text': '沉浸式叙事文本',
            'cultural_story': '文化故事',
            'historical_background': '历史背景',
            'tips': '游览提示',
        }
        missing = []
        for field, label in field_labels.items():
            value = getattr(self, field)
            if not value or not value.strip():
                missing.append({'field': field, 'label': label})
        return missing

<template>
  <div class="i18n-editor">
    <div class="progress-panel card-panel">
      <div class="flex-between" style="margin-bottom:16px">
        <h3 style="margin:0">翻译进度总览</h3>
        <el-button type="primary" :icon="MagicStick" @click="handleBatchTranslate">AI一键翻译</el-button>
      </div>
      <el-row :gutter="16">
        <el-col :span="6" v-for="(p, code) in progress?.details || {}" :key="code">
          <div class="lang-progress" :class="{ 'is-complete': p.is_complete, 'is-warning': !p.is_complete && p.progress > 0 }">
            <div class="flex-between">
              <span class="lang-label">{{ p.label }}</span>
              <span class="lang-status">{{ p.status_label }}</span>
            </div>
            <el-progress :percentage="p.progress" :status="p.is_complete ? 'success' : (p.progress === 0 ? 'exception' : '')" />
            <div v-if="p.missing_fields?.length" class="missing-list">
              <span v-for="m in p.missing_fields" :key="m.field" class="missing-tag" :title="m.label">⚠ {{ m.label }}</span>
            </div>
          </div>
        </el-col>
      </el-row>
    </div>

    <el-tabs v-model="activeLang" class="lang-tabs">
      <el-tab-pane v-for="opt in LANGUAGE_OPTIONS" :key="opt.code" :label="`${opt.flag} ${opt.label}`" :name="opt.code">
        <div v-if="currentContent" class="content-form card-panel">
          <el-form :model="contentForm" label-width="120px">
            <el-form-item label="景点名称" :class="{ 'missing-field': !contentForm.spot_name }">
              <el-input v-model="contentForm.spot_name" :placeholder="`请输入${opt.label}景点名称`" />
            </el-form-item>
            <el-form-item label="简短介绍" :class="{ 'missing-field': !contentForm.short_description }">
              <el-input v-model="contentForm.short_description" type="textarea" :rows="2" maxlength="500" show-word-limit />
            </el-form-item>
            <el-form-item label="完整解说词" :class="{ 'missing-field': !contentForm.full_description }">
              <el-input v-model="contentForm.full_description" type="textarea" :rows="5" />
            </el-form-item>
            <el-form-item label="沉浸式叙事文本" :class="{ 'missing-field': !contentForm.narrative_text }">
              <el-input v-model="contentForm.narrative_text" type="textarea" :rows="6" placeholder="用于沉浸式导览体验的故事化文本" />
            </el-form-item>
            <el-form-item label="文化故事" :class="{ 'missing-field': !contentForm.cultural_story }">
              <el-input v-model="contentForm.cultural_story" type="textarea" :rows="4" />
            </el-form-item>
            <el-form-item label="历史背景" :class="{ 'missing-field': !contentForm.historical_background }">
              <el-input v-model="contentForm.historical_background" type="textarea" :rows="4" />
            </el-form-item>
            <el-form-item label="游览提示" :class="{ 'missing-field': !contentForm.tips }">
              <el-input v-model="contentForm.tips" type="textarea" :rows="2" maxlength="1024" show-word-limit />
            </el-form-item>
            <el-divider content-position="left">SEO 信息</el-divider>
            <el-form-item label="Meta标题">
              <el-input v-model="contentForm.meta_title" maxlength="255" show-word-limit />
            </el-form-item>
            <el-form-item label="Meta关键词">
              <el-input v-model="contentForm.meta_keywords" maxlength="512" show-word-limit />
            </el-form-item>
            <el-form-item label="Meta描述">
              <el-input v-model="contentForm.meta_description" type="textarea" :rows="2" maxlength="1024" show-word-limit />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :icon="Check" @click="handleSave">保存内容</el-button>
              <el-button :icon="Refresh" @click="loadContent">重置</el-button>
            </el-form-item>
          </el-form>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, reactive, watch, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { MagicStick, Check, Refresh } from '@element-plus/icons-vue'
import { getI18nContents, updateI18nContent, getTranslationProgress, batchTranslate } from '@/api/i18n'
import { LANGUAGE_OPTIONS } from '@/utils/constants'

const props = defineProps({ version: Object })

const activeLang = ref('zh-CN')
const progress = ref(null)
const contents = ref({})
const contentForm = reactive({
  spot_name: '', short_description: '', full_description: '',
  narrative_text: '', cultural_story: '', historical_background: '', tips: '',
  meta_title: '', meta_keywords: '', meta_description: ''
})

const currentContent = ref(null)

const loadProgress = async () => {
  if (!props.version?.id) return
  progress.value = await getTranslationProgress(props.version.id)
}

const loadContent = async () => {
  if (!props.version?.id) return
  const list = await getI18nContents(props.version.id)
  const map = {}
  list.forEach(c => { map[c.lang_code] = c })
  contents.value = map
  applyContent(activeLang.value)
}

const applyContent = (lang) => {
  const c = contents.value[lang]
  currentContent.value = c
  if (c) {
    Object.keys(contentForm).forEach(k => {
      contentForm[k] = c[k] || ''
    })
  } else {
    Object.keys(contentForm).forEach(k => { contentForm[k] = '' })
  }
}

watch(activeLang, applyContent)
watch(() => props.version?.id, async () => {
  await Promise.all([loadProgress(), loadContent()])
}, { immediate: true })

const handleSave = async () => {
  await updateI18nContent({
    version_id: props.version.id,
    lang_code: activeLang.value,
    ...contentForm
  })
  ElMessage.success('保存成功')
  await Promise.all([loadProgress(), loadContent()])
}

const handleBatchTranslate = async () => {
  await ElMessageBox.confirm(
    '将基于已完成的中文内容，自动填充其他语言的对应字段（仅填充空白字段），是否继续？',
    'AI翻译提示',
    { confirmButtonText: '开始翻译', cancelButtonText: '取消', type: 'info' }
  )
  try {
    const res = await batchTranslate({
      version_id: props.version.id,
      source_lang: 'zh-CN',
      target_langs: LANGUAGE_OPTIONS.filter(o => o.code !== 'zh-CN').map(o => o.code)
    })
    ElMessage.success('翻译处理完成')
    await Promise.all([loadProgress(), loadContent()])
  } catch (e) {}
}
</script>

<style lang="scss" scoped>
.i18n-editor { display: flex; flex-direction: column; gap: 16px; }
.lang-progress {
  padding: 16px;
  border-radius: 8px;
  border: 1px solid #e6e8eb;
  background: #fafbfc;
  &.is-complete { border-color: #67c23a; background: #f0f9eb; }
  &.is-warning { border-color: #e6a23c; background: #fdf6ec; }
}
.lang-label { font-weight: 600; font-size: 14px; }
.lang-status { font-size: 12px; color: #909399; }
.missing-list { margin-top: 8px; display: flex; flex-wrap: wrap; gap: 4px; }
.missing-tag {
  font-size: 12px;
  padding: 2px 8px;
  background: #fffbe6;
  border: 1px solid #ffe58f;
  color: #d46b08;
  border-radius: 4px;
}
.lang-tabs {
  background: #fff;
  border-radius: 8px;
  padding: 0 16px;
  :deep(.el-tabs__content) { padding: 16px 0; }
}
.content-form { background: transparent; padding: 0; }
</style>

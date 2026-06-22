<template>
  <div class="editor-page">
    <div class="editor-header">
      <div class="header-left">
        <el-button :icon="ArrowLeft" link @click="$router.back()">返回</el-button>
        <h2 class="spot-title">{{ spot?.default_name || '加载中...' }}</h2>
        <el-tag :type="SPOT_STATUS_MAP[spot?.status]?.type" effect="light" size="large">
          {{ SPOT_STATUS_MAP[spot?.status]?.label }}
        </el-tag>
      </div>
      <div class="header-right">
        <el-select v-model="selectedVersionId" style="width:180px" @change="handleVersionChange">
          <el-option v-for="v in versions" :key="v.id" :label="`${v.version_label} - ${VERSION_STATUS_MAP[v.status]?.label}`" :value="v.id" />
        </el-select>
        <el-button type="primary" :icon="Plus" @click="showNewVersionDialog = true">新建版本</el-button>
        <el-button type="warning" :icon="Iphone" @click="goPreview">手机预览</el-button>
        <el-button type="success" :icon="Promotion" @click="handlePublish">发布上线</el-button>
      </div>
    </div>

    <el-tabs v-model="activeTab" class="editor-tabs">
      <el-tab-pane label="基础信息" name="basic">
        <BasicInfoForm :spot="spot" :version="version" @saved="loadData" />
      </el-tab-pane>
      <el-tab-pane label="媒体素材" name="media">
        <MediaEditor :version="version" @reload="loadVersion" />
      </el-tab-pane>
      <el-tab-pane label="多语言内容" name="i18n">
        <I18nEditor :version="version" />
      </el-tab-pane>
      <el-tab-pane label="版本历史" name="history">
        <VersionHistory :versions="versions" @switch="selectedVersionId = $event" />
      </el-tab-pane>
    </el-tabs>

    <el-dialog v-model="showNewVersionDialog" title="创建新版本" width="500px">
      <el-form label-width="100px">
        <el-form-item label="基于版本">
          <el-select v-model="newVersionForm.base_version_id" placeholder="不选则为空版本" style="width:100%">
            <el-option v-for="v in versions" :key="v.id" :label="v.version_label" :value="v.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="变更说明">
          <el-input v-model="newVersionForm.change_summary" type="textarea" :rows="3" placeholder="请输入本次变更内容说明" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showNewVersionDialog = false">取消</el-button>
        <el-button type="primary" @click="handleCreateVersion">确认创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Plus, Iphone, Promotion } from '@element-plus/icons-vue'
import { getSpotDetail, getSpotVersions, createSpotVersion } from '@/api/scenic'
import { createPreview } from '@/api/publish'
import { SPOT_STATUS_MAP, VERSION_STATUS_MAP } from '@/utils/constants'
import BasicInfoForm from './components/BasicInfoForm.vue'
import MediaEditor from './components/MediaEditor.vue'
import I18nEditor from './components/I18nEditor.vue'
import VersionHistory from './components/VersionHistory.vue'

const route = useRoute()
const router = useRouter()
const spotId = route.params.id

const spot = ref(null)
const versions = ref([])
const version = ref(null)
const selectedVersionId = ref(null)
const activeTab = ref('basic')
const showNewVersionDialog = ref(false)
const newVersionForm = reactive({ base_version_id: null, change_summary: '' })

const loadData = async () => {
  const [spotData, versionData] = await Promise.all([
    getSpotDetail(spotId),
    getSpotVersions(spotId)
  ])
  spot.value = spotData
  versions.value = versionData
  if (versionData.length) {
    selectedVersionId.value = spotData.current_version_id || versionData[0].id
  }
}

const loadVersion = async () => {
  if (!selectedVersionId.value) return
  const all = await getSpotVersions(spotId)
  version.value = all.find(v => v.id === selectedVersionId.value) || all[0]
}

watch(selectedVersionId, loadVersion)

const handleVersionChange = () => {
  loadVersion()
}

const handleCreateVersion = async () => {
  await createSpotVersion(spotId, {
    change_summary: newVersionForm.change_summary,
    base_version_id: newVersionForm.base_version_id
  })
  ElMessage.success('版本创建成功')
  showNewVersionDialog.value = false
  Object.assign(newVersionForm, { base_version_id: null, change_summary: '' })
  await loadData()
}

const goPreview = async () => {
  try {
    const res = await createPreview({
      spot_id: spotId,
      version_id: selectedVersionId.value
    })
    if (res?.preview_url) {
      router.push(`/publish/preview/${spotId}?token=${res.preview_token}&v=${selectedVersionId.value}`)
    }
  } catch (e) {}
}

const handlePublish = async () => {
  router.push(`/publish`)
}

onMounted(async () => {
  await loadData()
  await loadVersion()
})
</script>

<style lang="scss" scoped>
.editor-page {
  padding: 0;
}
.editor-header {
  background: #fff;
  padding: 16px 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid #e6e8eb;
  flex-wrap: wrap;
  gap: 12px;
}
.header-left, .header-right {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}
.spot-title {
  margin: 0;
  font-size: 20px;
}
.editor-tabs {
  padding: 0 20px;
  background: #fff;
  margin-bottom: 0;
  :deep(.el-tabs__content) {
    padding: 20px 0;
  }
}
</style>

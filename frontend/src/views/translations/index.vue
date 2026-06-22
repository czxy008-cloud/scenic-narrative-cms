<template>
  <div class="page-container">
    <div class="toolbar">
      <div class="toolbar-left">
        <el-input v-model="searchKeyword" placeholder="搜索景点名称" :prefix-icon="Search" clearable style="width:240px" />
      </div>
    </div>

    <el-card>
      <el-table :data="list" v-loading="loading" stripe>
        <el-table-column prop="default_name" label="景点名称" min-width="180" />
        <el-table-column prop="version_label" label="当前版本" width="120" />
        <el-table-column label="翻译进度" width="260">
          <template #default="{ row }">
            <div class="inline-progress">
              <el-progress :percentage="row.progress?.average_progress || 0" :status="row.progress?.all_complete ? 'success' : ''" style="width:180px" />
              <span class="progress-label">{{ row.progress?.completed_languages || 0 }}/{{ row.progress?.total_languages || 4 }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="各语言状态" min-width="400">
          <template #default="{ row }">
            <div class="lang-badges">
              <el-tooltip v-for="(p, code) in row.progress?.details || {}" :key="code"
                :content="p.is_complete ? '已完成' : (p.missing_fields?.length ? `缺失: ${p.missing_fields.map(m => m.label).join('、')}` : `进度: ${p.progress}%`)"
                placement="top">
                <el-tag :type="p.is_complete ? 'success' : (p.progress > 0 ? 'warning' : 'info')" effect="light" style="margin-right:6px">
                  {{ LANGUAGE_LABELS[code] }}: {{ p.progress }}%
                </el-tag>
              </el-tooltip>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="140" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="goEditor(row)">编辑翻译</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Search } from '@element-plus/icons-vue'
import { getSpotList } from '@/api/scenic'
import { getTranslationProgress } from '@/api/i18n'
import { LANGUAGE_LABELS } from '@/utils/constants'

const router = useRouter()
const loading = ref(false)
const list = ref([])
const searchKeyword = ref('')

const loadData = async () => {
  loading.value = true
  try {
    const res = await getSpotList({ page_size: 100 })
    const spots = res?.results || []
    const withProgress = []
    for (const s of spots) {
      if (s.current_version_id) {
        try {
          const progress = await getTranslationProgress(s.current_version_id)
          withProgress.push({ ...s, version_label: `v${s.current_version_number}`, progress })
        } catch {
          withProgress.push({ ...s, version_label: `v${s.current_version_number}`, progress: null })
        }
      } else {
        withProgress.push({ ...s, version_label: '-', progress: null })
      }
    }
    list.value = withProgress
  } finally { loading.value = false }
}

const goEditor = (row) => {
  router.push(`/spots/${row.id}/editor`)
}

onMounted(loadData)
</script>

<style lang="scss" scoped>
.inline-progress {
  display: flex;
  align-items: center;
  gap: 8px;
  .progress-label {
    font-size: 12px;
    color: #606266;
  }
}
.lang-badges { display: flex; flex-wrap: wrap; }
</style>

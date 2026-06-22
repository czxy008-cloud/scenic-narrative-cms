<template>
  <div class="page-container">
    <div class="toolbar">
      <div class="toolbar-left">
        <el-select v-model="filterType" placeholder="发布类型" clearable style="width:140px" @change="loadData">
          <el-option v-for="(v, k) in PUBLISH_TYPE_MAP" :key="k" :label="v.label" :value="k" />
        </el-select>
        <el-select v-model="filterCdn" placeholder="CDN状态" clearable style="width:140px" @change="loadData">
          <el-option v-for="(v, k) in CDN_STATUS_MAP" :key="k" :label="v.label" :value="k" />
        </el-select>
      </div>
    </div>

    <el-card>
      <el-table :data="list" v-loading="loading" stripe>
        <el-table-column prop="spot_name" label="景点名称" min-width="160" />
        <el-table-column prop="version_label" label="版本" width="120" />
        <el-table-column label="类型" width="100">
          <template #default="{ row }">
            <el-tag :type="PUBLISH_TYPE_MAP[row.publish_type]?.type">
              {{ PUBLISH_TYPE_MAP[row.publish_type]?.label }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="CDN状态" width="110">
          <template #default="{ row }">
            <el-tag v-if="row.publish_type === 'release'" :type="CDN_STATUS_MAP[row.cdn_sync_status]?.type" effect="light">
              {{ CDN_STATUS_MAP[row.cdn_sync_status]?.label }}
            </el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column label="预览二维码" width="140">
          <template #default="{ row }">
            <el-image v-if="row.preview_qr_code" :src="row.preview_qr_code" style="width:80px;height:80px" fit="contain" :preview-src-list="[row.preview_qr_code]" />
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="operator_name" label="操作人" width="100" />
        <el-table-column prop="created_at" label="发布时间" width="160" />
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="{ row }">
            <el-button v-if="row.publish_type === 'preview'" type="primary" link size="small"
              @click="goPreview(row)">手机预览</el-button>
            <el-button v-if="row.publish_type === 'release'" type="warning" link size="small"
              @click="handleSyncCdn(row)" :disabled="row.cdn_sync_status === 'syncing'">
              {{ row.cdn_sync_status === 'syncing' ? '同步中...' : '同步CDN' }}
            </el-button>
            <el-button type="danger" link size="small" @click="handleOffline(row)">下线</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        style="margin-top:16px;justify-content:flex-end;display:flex"
        v-model:current-page="page"
        v-model:page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="loadData"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getPublishRecords, syncToCdn, unpublishSpot } from '@/api/publish'
import { PUBLISH_TYPE_MAP, CDN_STATUS_MAP } from '@/utils/constants'

const router = useRouter()
const loading = ref(false)
const list = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const filterType = ref('')
const filterCdn = ref('')

const loadData = async () => {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize.value }
    if (filterType.value) params.publish_type = filterType.value
    if (filterCdn.value) params.cdn_sync_status = filterCdn.value
    const res = await getPublishRecords(params)
    list.value = res?.results || []
    total.value = res?.count || 0
  } finally { loading.value = false }
}

const goPreview = (row) => {
  router.push(`/publish/preview/${row.spot_id}?token=${row.preview_token}&v=${row.version_id}`)
}

const handleSyncCdn = async (row) => {
  try {
    const res = await syncToCdn({ spot_id: row.spot_id, version_id: row.version_id })
    ElMessage.success(`同步完成: 成功${res.success}，失败${res.failed}`)
    loadData()
  } catch (e) {}
}

const handleOffline = (row) => {
  ElMessageBox.confirm(`确定下线景点"${row.spot_name}"？`, '敏感操作', {
    type: 'warning', confirmButtonText: '确认下线', cancelButtonText: '取消'
  }).then(async () => {
    try {
      await unpublishSpot({ spot_id: row.spot_id, confirm_code: '' })
      ElMessage.success('已下线')
      loadData()
    } catch (e) {}
  }).catch(() => {})
}

onMounted(loadData)
</script>

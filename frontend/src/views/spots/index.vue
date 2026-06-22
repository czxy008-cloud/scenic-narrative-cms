<template>
  <div class="page-container">
    <div class="toolbar">
      <div class="toolbar-left">
        <el-input v-model="searchQuery" placeholder="搜索景点名称/编码" :prefix-icon="Search" clearable style="width:280px" @clear="loadData" @keyup.enter="loadData" />
        <el-select v-model="filterStatus" placeholder="状态筛选" clearable style="width:140px" @change="loadData">
          <el-option v-for="(v, k) in SPOT_STATUS_MAP" :key="k" :label="v.label" :value="Number(k)" />
        </el-select>
        <el-button type="primary" :icon="Search" @click="loadData">查询</el-button>
      </div>
      <div class="toolbar-right">
        <el-button type="primary" :icon="Plus" @click="showCreateDialog = true">新建景点</el-button>
      </div>
    </div>

    <el-card>
      <el-table :data="list" v-loading="loading" stripe>
        <el-table-column prop="spot_code" label="景点编码" width="140" />
        <el-table-column label="封面" width="80">
          <template #default="{ row }">
            <el-image v-if="row.cover_image_url" :src="row.cover_image_url" style="width:50px;height:50px;border-radius:4px" fit="cover" />
            <el-icon v-else :size="32" color="#c0c4cc"><Picture /></el-icon>
          </template>
        </el-table-column>
        <el-table-column prop="default_name" label="名称" min-width="180" show-overflow-tooltip />
        <el-table-column prop="spot_type" label="类型" width="100" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="SPOT_STATUS_MAP[row.status]?.type" effect="light">
              {{ SPOT_STATUS_MAP[row.status]?.label }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="版本" width="140">
          <template #default="{ row }">
            <div class="version-info">
              <span>编辑: v{{ row.current_version_number || '-' }}</span>
              <span>发布: v{{ row.published_version_number || '-' }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="creator_name" label="创建人" width="100" />
        <el-table-column prop="created_at" label="创建时间" width="160" />
        <el-table-column label="操作" width="300" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link :icon="Edit" @click="goEditor(row)">内容编辑</el-button>
            <el-button type="warning" link @click="handleVersions(row)">版本</el-button>
            <el-button type="danger" link :icon="Delete" @click="handleDelete(row)" :disabled="row.status === 3">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        style="margin-top:16px;justify-content:flex-end;display:flex"
        v-model:current-page="page"
        v-model:page-size="pageSize"
        :total="total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @current-change="loadData"
        @size-change="loadData"
      />
    </el-card>

    <el-dialog v-model="showCreateDialog" title="新建景点" width="500px">
      <el-form :model="createForm" label-width="100px">
        <el-form-item label="景点编码" required>
          <el-input v-model="createForm.spot_code" placeholder="SP-XXXX" />
        </el-form-item>
        <el-form-item label="景点名称" required>
          <el-input v-model="createForm.default_name" placeholder="请输入景点名称" />
        </el-form-item>
        <el-form-item label="景点类型">
          <el-input v-model="createForm.spot_type" placeholder="如：古建筑、自然景观" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="handleCreate">确认创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Plus, Edit, Delete, Picture } from '@element-plus/icons-vue'
import { getSpotList, createSpot, deleteSpot } from '@/api/scenic'
import { SPOT_STATUS_MAP } from '@/utils/constants'

const router = useRouter()
const loading = ref(false)
const list = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const searchQuery = ref('')
const filterStatus = ref(null)
const showCreateDialog = ref(false)
const createForm = reactive({ spot_code: '', default_name: '', spot_type: '' })

const loadData = async () => {
  loading.value = true
  try {
    const params = {
      page: page.value,
      page_size: pageSize.value
    }
    if (searchQuery.value) params.search = searchQuery.value
    if (filterStatus.value !== null && filterStatus.value !== '') params.status = filterStatus.value
    const res = await getSpotList(params)
    list.value = res?.results || []
    total.value = res?.count || 0
  } finally {
    loading.value = false
  }
}

const goEditor = (row) => {
  router.push(`/spots/${row.id}/editor`)
}

const handleVersions = (row) => {
  router.push(`/spots/${row.id}/editor`)
}

const handleCreate = async () => {
  if (!createForm.spot_code || !createForm.default_name) {
    ElMessage.warning('请填写必填项')
    return
  }
  try {
    await createSpot(createForm)
    ElMessage.success('创建成功')
    showCreateDialog.value = false
    Object.assign(createForm, { spot_code: '', default_name: '', spot_type: '' })
    loadData()
  } catch (e) {}
}

const handleDelete = (row) => {
  ElMessageBox.confirm(`确定删除景点"${row.default_name}"？`, '提示', {
    type: 'warning', confirmButtonText: '确定删除', cancelButtonText: '取消'
  }).then(async () => {
    await deleteSpot(row.id)
    ElMessage.success('删除成功')
    loadData()
  }).catch(() => {})
}

onMounted(loadData)
</script>

<style lang="scss" scoped>
.version-info {
  display: flex;
  flex-direction: column;
  font-size: 12px;
  line-height: 1.6;
  color: #606266;
}
</style>

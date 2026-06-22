<template>
  <div class="page-container">
    <div class="toolbar">
      <div class="toolbar-left">
        <el-input v-model="searchUser" placeholder="搜索操作人" :prefix-icon="User" clearable style="width:180px" @keyup.enter="loadData" />
        <el-select v-model="filterAction" placeholder="操作类型" clearable style="width:140px" @change="loadData">
          <el-option label="创建" value="create" />
          <el-option label="更新" value="update" />
          <el-option label="删除" value="delete" />
          <el-option label="发布" value="publish" />
          <el-option label="登录" value="login" />
          <el-option label="上传" value="upload" />
        </el-select>
        <el-select v-model="filterResource" placeholder="资源类型" clearable style="width:140px" @change="loadData">
          <el-option label="景点" value="scenic" />
          <el-option label="素材" value="media" />
          <el-option label="多语言" value="i18n" />
          <el-option label="发布" value="publish" />
        </el-select>
        <el-switch v-model="onlySensitive" active-text="仅敏感操作" style="margin-left:8px" @change="loadData" />
        <el-button type="primary" :icon="Search" @click="loadData">查询</el-button>
      </div>
      <div class="toolbar-right">
        <el-button :icon="Download">导出日志</el-button>
      </div>
    </div>

    <el-card>
      <el-table :data="list" v-loading="loading" stripe>
        <el-table-column label="敏感" width="60">
          <template #default="{ row }">
            <el-icon v-if="row.is_sensitive" color="#f56c6c"><WarningFilled /></el-icon>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="username" label="操作人" width="120" />
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-tag size="small">{{ row.action_label || row.action }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="resource_type" label="资源类型" width="100" />
        <el-table-column prop="resource_name" label="资源名称" min-width="180" show-overflow-tooltip />
        <el-table-column prop="ip_address" label="IP地址" width="140" />
        <el-table-column prop="method" label="方法" width="70" />
        <el-table-column label="状态" width="80">
          <template #default="{ row }">
            <el-tag v-if="row.status_code" size="small" :type="row.status_code < 400 ? 'success' : 'danger'">
              {{ row.status_code }}
            </el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column label="耗时" width="80">
          <template #default="{ row }">{{ row.duration_ms ? row.duration_ms + 'ms' : '-' }}</template>
        </el-table-column>
        <el-table-column prop="created_at" label="操作时间" width="160" />
        <el-table-column label="操作" width="80" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="showDetail = row">详情</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        style="margin-top:16px;justify-content:flex-end;display:flex"
        v-model:current-page="page"
        v-model:page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next, jumper"
        @current-change="loadData"
      />
    </el-card>

    <el-dialog v-model="showDetail" title="操作详情" width="700px">
      <el-descriptions :column="2" border v-if="showDetail">
        <el-descriptions-item label="操作人">{{ showDetail.username }} (ID: {{ showDetail.user_id }})</el-descriptions-item>
        <el-descriptions-item label="操作时间">{{ showDetail.created_at }}</el-descriptions-item>
        <el-descriptions-item label="操作类型">{{ showDetail.action }}</el-descriptions-item>
        <el-descriptions-item label="资源类型">{{ showDetail.resource_type }}</el-descriptions-item>
        <el-descriptions-item label="资源ID" :span="2">{{ showDetail.resource_id }}</el-descriptions-item>
        <el-descriptions-item label="请求URL" :span="2">{{ showDetail.request_url }}</el-descriptions-item>
        <el-descriptions-item label="IP地址">{{ showDetail.ip_address }}</el-descriptions-item>
        <el-descriptions-item label="耗时">{{ showDetail.duration_ms }}ms</el-descriptions-item>
        <el-descriptions-item label="请求参数" :span="2">
          <pre style="max-height:200px;overflow:auto;margin:0">{{ JSON.stringify(showDetail.request_params, null, 2) }}</pre>
        </el-descriptions-item>
        <el-descriptions-item label="修改前" :span="2">
          <pre style="max-height:200px;overflow:auto;margin:0">{{ JSON.stringify(showDetail.old_value, null, 2) }}</pre>
        </el-descriptions-item>
        <el-descriptions-item label="修改后" :span="2">
          <pre style="max-height:200px;overflow:auto;margin:0">{{ JSON.stringify(showDetail.new_value, null, 2) }}</pre>
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { User, Search, Download, WarningFilled } from '@element-plus/icons-vue'
import { getAuditLogs } from '@/api/audit'

const loading = ref(false)
const list = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const searchUser = ref('')
const filterAction = ref('')
const filterResource = ref('')
const onlySensitive = ref(false)
const showDetail = ref(null)

const loadData = async () => {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize.value }
    if (searchUser.value) params.search = searchUser.value
    if (filterAction.value) params.action = filterAction.value
    if (filterResource.value) params.resource_type = filterResource.value
    if (onlySensitive.value) params.is_sensitive = 1
    const res = await getAuditLogs(params)
    list.value = res?.results || []
    total.value = res?.count || 0
  } finally { loading.value = false }
}

onMounted(loadData)
</script>

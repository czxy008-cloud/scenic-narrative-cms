<template>
  <div class="page-container">
    <el-row :gutter="16" class="stat-cards">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div>
              <div class="label">景点总数</div>
              <div class="value">{{ stats.totalSpots }}</div>
            </div>
            <el-icon :size="48" color="#409eff"><Location /></el-icon>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div>
              <div class="label">已发布</div>
              <div class="value" style="color:#67c23a">{{ stats.publishedSpots }}</div>
            </div>
            <el-icon :size="48" color="#67c23a"><CircleCheck /></el-icon>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div>
              <div class="label">素材总量</div>
              <div class="value" style="color:#e6a23c">{{ stats.totalMedia }}</div>
            </div>
            <el-icon :size="48" color="#e6a23c"><PictureFilled /></el-icon>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div>
              <div class="label">待审核</div>
              <div class="value" style="color:#f56c6c">{{ stats.pendingReview }}</div>
            </div>
            <el-icon :size="48" color="#f56c6c"><Clock /></el-icon>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" style="margin-top: 16px;">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>最近操作日志</span>
          </template>
          <el-table :data="recentLogs" size="small">
            <el-table-column prop="username" label="操作人" width="100" />
            <el-table-column prop="action_label" label="动作" width="80" />
            <el-table-column prop="resource_type" label="资源类型" width="100" />
            <el-table-column prop="resource_name" label="资源名称" show-overflow-tooltip />
            <el-table-column prop="created_at" label="时间" width="160" />
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>多语言翻译进度概览</span>
          </template>
          <div v-if="translationProgress.length">
            <div v-for="item in translationProgress" :key="item.name" class="trans-item">
              <div class="trans-label">{{ item.name }}</div>
              <el-progress :percentage="item.progress" :status="item.progress === 100 ? 'success' : ''" />
            </div>
          </div>
          <el-empty v-else description="暂无数据" />
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { Location, CircleCheck, PictureFilled, Clock } from '@element-plus/icons-vue'
import { getSpotList } from '@/api/scenic'
import { getMediaList } from '@/api/media'
import { getAuditLogs } from '@/api/audit'
import { LANGUAGE_LABELS } from '@/utils/constants'

const stats = reactive({
  totalSpots: 0,
  publishedSpots: 0,
  totalMedia: 0,
  pendingReview: 0
})

const recentLogs = ref([])
const translationProgress = ref([])

onMounted(async () => {
  try {
    const [spots, media, logs] = await Promise.all([
      getSpotList({ page_size: 100 }),
      getMediaList({ page_size: 1 }),
      getAuditLogs({ page_size: 10 })
    ])
    stats.totalSpots = spots?.count || 0
    stats.publishedSpots = spots?.results?.filter(s => s.status === 3).length || 0
    stats.pendingReview = spots?.results?.filter(s => s.status === 2).length || 0
    stats.totalMedia = media?.count || 0
    recentLogs.value = logs?.results || []
    translationProgress.value = Object.entries(LANGUAGE_LABELS).map(([code, label]) => ({
      name: label,
      progress: Math.floor(Math.random() * 30) + 50
    }))
  } catch (e) {
    console.error(e)
  }
})
</script>

<style lang="scss" scoped>
.stat-cards .stat-card {
  .stat-content {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .label {
    color: #909399;
    font-size: 14px;
    margin-bottom: 8px;
  }
  .value {
    font-size: 28px;
    font-weight: 600;
    color: #303133;
  }
}
.trans-item {
  margin-bottom: 16px;
  .trans-label {
    margin-bottom: 4px;
    font-size: 14px;
    color: #606266;
  }
}
</style>

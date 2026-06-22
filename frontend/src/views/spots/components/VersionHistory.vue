<template>
  <el-table :data="versions" stripe>
    <el-table-column prop="version_label" label="版本" width="120" />
    <el-table-column label="状态" width="100">
      <template #default="{ row }">
        <el-tag :type="VERSION_STATUS_MAP[row.status]?.type">{{ VERSION_STATUS_MAP[row.status]?.label }}</el-tag>
      </template>
    </el-table-column>
    <el-table-column prop="change_summary" label="变更说明" show-overflow-tooltip />
    <el-table-column prop="creator_name" label="创建人" width="100" />
    <el-table-column label="翻译进度" width="200">
      <template #default="{ row }">
        <el-progress
          :percentage="row.translation_progress?.average_progress || 0"
          :status="row.translation_progress?.all_complete ? 'success' : ''"
        />
        <div style="font-size:12px;color:#909399;margin-top:2px">
          {{ row.translation_progress?.completed_languages || 0 }}/{{ row.translation_progress?.total_languages || 4 }} 语言已完成
        </div>
      </template>
    </el-table-column>
    <el-table-column prop="created_at" label="创建时间" width="160" />
    <el-table-column label="操作" width="140">
      <template #default="{ row }">
        <el-button type="primary" link size="small" @click="$emit('switch', row.id)">切换</el-button>
      </template>
    </el-table-column>
  </el-table>
</template>

<script setup>
import { VERSION_STATUS_MAP } from '@/utils/constants'
defineProps({ versions: Array })
defineEmits(['switch'])
</script>

<template>
  <div class="media-editor">
    <div class="toolbar">
      <div class="toolbar-left">
        <el-radio-group v-model="currentRole" @change="loadRelations">
          <el-radio-button value="gallery">图集</el-radio-button>
          <el-radio-button value="cover">封面</el-radio-button>
          <el-radio-button value="narration">解说音频</el-radio-button>
          <el-radio-button value="background">背景音乐</el-radio-button>
          <el-radio-button value="video">视频</el-radio-button>
        </el-radio-group>
        <span style="color:#909399;margin-left:12px">
          共 {{ sortedMedia.length }} 项，可拖拽排序
        </span>
      </div>
      <div class="toolbar-right">
        <el-button type="primary" :icon="Plus" @click="showPicker = true">选择素材</el-button>
      </div>
    </div>

    <draggable
      v-if="currentRole === 'gallery'"
      v-model="sortedMedia"
      item-key="id"
      handle=".drag-handle"
      ghost-class="drag-ghost"
      :animation="200"
      @end="handleReorder"
    >
      <template #item="{ element, index }">
        <div class="media-item">
          <div class="drag-handle"><el-icon><Rank /></el-icon></div>
          <el-image v-if="element.media_type === 'image'" :src="element.media_url || element.thumbnail_url" fit="cover" class="media-thumb" />
          <div v-else class="media-thumb media-placeholder flex-center">
            <el-icon :size="32"><component :is="element.media_type === 'video' ? 'VideoCamera' : 'Headset'" /></el-icon>
          </div>
          <div class="media-info text-ellipsis">{{ element.media_title }}</div>
          <el-button class="remove-btn" type="danger" link :icon="Close" @click="removeMedia(element)" />
        </div>
      </template>
    </draggable>

    <div v-else class="single-role">
      <div v-for="item in sortedMedia" :key="item.id" class="single-item">
        <el-image v-if="item.media_type === 'image'" :src="item.media_url" fit="cover" class="single-thumb" />
        <div v-else class="single-thumb flex-center">
          <el-icon :size="32"><component :is="item.media_type === 'video' ? 'VideoCamera' : 'Headset'" /></el-icon>
        </div>
        <span class="media-title text-ellipsis">{{ item.media_title }}</span>
        <el-button type="danger" link :icon="Close" @click="removeMedia(item)" />
      </div>
      <el-empty v-if="!sortedMedia.length" description="暂未设置，请点击右上角选择素材" />
    </div>

    <el-dialog v-model="showPicker" title="选择素材" width="90%" top="5vh">
      <MediaPicker v-model="selectedMediaIds" :media-type="mapMediaType(currentRole)" :multiple="currentRole === 'gallery'" />
      <template #footer>
        <el-button @click="showPicker = false">取消</el-button>
        <el-button type="primary" @click="confirmSelect">确认选择</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, watch, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus, Close, Rank, VideoCamera, Headset } from '@element-plus/icons-vue'
import draggable from 'vuedraggable'
import MediaPicker from '@/components/MediaPicker.vue'
import { addMediaToVersion, removeMediaFromVersion, reorderVersionMedia, getVersionDetail } from '@/api/scenic'

const props = defineProps({ version: Object })
const emit = defineEmits(['reload'])

const currentRole = ref('gallery')
const showPicker = ref(false)
const selectedMediaIds = ref([])
const relations = ref([])

const sortedMedia = computed(() => [...relations.value].sort((a, b) => a.sort_order - b.sort_order))

const mapMediaType = (role) => {
  if (role === 'gallery' || role === 'cover') return 'image'
  if (role === 'narration' || role === 'background') return 'audio'
  if (role === 'video') return 'video'
  return null
}

const loadRelations = async () => {
  if (!props.version?.id) return
  const detail = await getVersionDetail(props.version.id)
  relations.value = (detail?.media_relations || []).filter(r => r.media_role === currentRole.value)
}

watch(() => props.version?.id, loadRelations, { immediate: true })

const handleReorder = async () => {
  const ids = sortedMedia.value.map(m => m.media_id)
  await reorderVersionMedia(props.version.id, { media_ids: ids, media_role: currentRole.value })
  ElMessage.success('排序已更新')
}

const removeMedia = async (item) => {
  await removeMediaFromVersion(props.version.id, { media_id: item.media_id, media_role: currentRole.value })
  ElMessage.success('已移除')
  loadRelations()
}

const confirmSelect = async () => {
  if (!selectedMediaIds.value.length) {
    ElMessage.warning('请选择素材')
    return
  }
  if (currentRole.value !== 'gallery') {
    for (const item of relations.value) {
      await removeMediaFromVersion(props.version.id, { media_id: item.media_id, media_role: currentRole.value })
    }
  }
  for (const id of selectedMediaIds.value) {
    try {
      await addMediaToVersion(props.version.id, { media_id: id, media_role: currentRole.value })
    } catch (e) {}
  }
  ElMessage.success('添加成功')
  showPicker.value = false
  selectedMediaIds.value = []
  loadRelations()
  emit('reload')
}
</script>

<style lang="scss" scoped>
.media-editor { padding: 0; }
.media-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: #fafbfc;
  border: 1px solid #e6e8eb;
  border-radius: 8px;
  margin-bottom: 8px;
}
.drag-handle {
  cursor: move;
  color: #c0c4cc;
  &:hover { color: #409eff; }
}
.media-thumb {
  width: 80px; height: 60px;
  border-radius: 6px;
  background: #f0f2f5;
}
.media-placeholder { color: #c0c4cc; }
.media-info { flex: 1; font-size: 14px; }
.remove-btn { flex-shrink: 0; }
.drag-ghost { opacity: 0.5; background: #e1f3d8; }

.single-role {
  background: #fafbfc;
  padding: 16px;
  border-radius: 8px;
  min-height: 120px;
}
.single-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: #fff;
  border: 1px solid #e6e8eb;
  border-radius: 8px;
  margin-bottom: 8px;
}
.single-thumb {
  width: 100px; height: 75px;
  border-radius: 6px;
  background: #f0f2f5;
}
.media-title { flex: 1; }
</style>

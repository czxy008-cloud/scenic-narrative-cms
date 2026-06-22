<template>
  <div class="media-picker">
    <div class="picker-toolbar">
      <el-input v-model="searchKeyword" placeholder="搜索素材" :prefix-icon="Search" clearable style="width:240px" @input="loadMedia" />
      <el-select v-model="filterType" placeholder="类型" clearable style="width:120px" @change="loadMedia">
        <el-option label="图片" value="image" />
        <el-option label="音频" value="audio" />
        <el-option label="视频" value="video" />
      </el-select>
      <el-cascader
        v-model="filterCategory"
        :options="categoryTree"
        :props="{ checkStrictly: true, value: 'id', label: 'name', children: 'children' }"
        placeholder="选择分类"
        clearable
        style="width:180px"
        @change="loadMedia"
      />
      <el-button type="primary" :icon="Upload" @click="showUploadDialog = true">上传新素材</el-button>
    </div>

    <div class="picker-content">
      <div class="category-sidebar">
        <div class="sidebar-title">分类</div>
        <el-tree
          ref="treeRef"
          :data="categoryTree"
          :props="{ label: 'name', children: 'children' }"
          node-key="id"
          :expand-on-click-node="false"
          :current-node-key="currentCategoryId"
          highlight-current
          @node-click="handleCategoryClick"
        />
      </div>

      <div class="media-grid-wrap">
        <el-empty v-if="!loading && !mediaList.length" description="暂无素材" />
        <div v-else class="media-grid">
          <div
            v-for="item in mediaList"
            :key="item.id"
            class="media-card"
            :class="{ 'is-selected': isSelected(item.id) }"
            @click="toggleSelect(item)"
          >
            <div class="check-wrap">
              <el-check-tag v-if="multiple" :checked="isSelected(item.id)" @change="toggleSelect(item)" />
              <el-radio v-else :model-value="isSelected(item.id)" @change="toggleSelect(item)" />
            </div>
            <div class="thumb">
              <el-image v-if="item.media_type === 'image'" :src="item.thumbnail_url || item.file_url" fit="cover" preview-src-list="[item.file_url]" />
              <div v-else class="type-placeholder flex-center">
                <el-icon :size="40" color="#909399"><component :is="MEDIA_TYPE_MAP[item.media_type]?.icon" /></el-icon>
              </div>
              <div class="type-badge">{{ MEDIA_TYPE_MAP[item.media_type]?.label }}</div>
            </div>
            <div class="info">
              <div class="title text-ellipsis">{{ item.title }}</div>
              <div class="meta">{{ item.file_size_formatted }} · {{ item.resolution || (item.duration ? item.duration + 's' : '') }}</div>
            </div>
          </div>
        </div>
        <el-pagination
          style="margin-top:16px;justify-content:center;display:flex"
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :total="total"
          layout="prev, pager, next"
          @current-change="loadMedia"
        />
      </div>
    </div>

    <el-dialog v-model="showUploadDialog" title="上传素材" width="500px">
      <el-upload
        drag
        action="#"
        :auto-upload="false"
        :file-list="fileList"
        :on-change="handleFileChange"
        multiple
      >
        <el-icon class="el-icon--upload" :size="40"><UploadFilled /></el-icon>
        <div class="el-upload__text">拖拽文件到此处，或<em>点击上传</em></div>
        <template #tip>
          <div class="el-upload__tip">
            支持图片(≤10MB)、音频(≤50MB)、视频(≤500MB)
          </div>
        </template>
      </el-upload>
      <template #footer>
        <el-button @click="showUploadDialog = false">取消</el-button>
        <el-button type="primary" :loading="uploading" @click="handleUpload">开始上传</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, watch, onMounted, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, Upload, UploadFilled } from '@element-plus/icons-vue'
import { getMediaList, getCategoryTree, uploadMedia, batchUploadMedia } from '@/api/media'
import { MEDIA_TYPE_MAP } from '@/utils/constants'

const props = defineProps({
  modelValue: { type: [Array, Number, String], default: () => [] },
  mediaType: { type: String, default: null },
  multiple: { type: Boolean, default: true }
})
const emit = defineEmits(['update:modelValue'])

const searchKeyword = ref('')
const filterType = ref(props.mediaType || '')
const filterCategory = ref([])
const currentCategoryId = ref(null)
const categoryTree = ref([])
const mediaList = ref([])
const page = ref(1)
const pageSize = ref(24)
const total = ref(0)
const loading = ref(false)
const selectedIds = ref([])
const showUploadDialog = ref(false)
const fileList = ref([])
const uploading = ref(false)

watch(() => props.modelValue, (v) => {
  selectedIds.value = Array.isArray(v) ? [...v] : (v ? [v] : [])
}, { immediate: true, deep: true })

watch(selectedIds, (ids) => {
  emit('update:modelValue', props.multiple ? ids : (ids[0] || null))
}, { deep: true })

const isSelected = (id) => selectedIds.value.includes(id)
const toggleSelect = (item) => {
  if (props.multiple) {
    const idx = selectedIds.value.indexOf(item.id)
    if (idx > -1) selectedIds.value.splice(idx, 1)
    else selectedIds.value.push(item.id)
  } else {
    selectedIds.value = isSelected(item.id) ? [] : [item.id]
  }
}

const handleCategoryClick = (node) => {
  currentCategoryId.value = node.id
  loadMedia()
}

const loadMedia = async () => {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize.value }
    if (searchKeyword.value) params.search = searchKeyword.value
    if (filterType.value) params.media_type = filterType.value
    if (currentCategoryId.value) params.category_id = currentCategoryId.value
    const res = await getMediaList(params)
    mediaList.value = res?.results || []
    total.value = res?.count || 0
  } finally { loading.value = false }
}

const loadCategories = async () => {
  try {
    categoryTree.value = await getCategoryTree()
  } catch (e) {}
}

const handleFileChange = (file, list) => {
  fileList.value = list
}

const handleUpload = async () => {
  if (!fileList.value.length) {
    ElMessage.warning('请选择文件')
    return
  }
  uploading.value = true
  try {
    if (fileList.value.length === 1) {
      const fd = new FormData()
      fd.append('file', fileList.value[0].raw)
      fd.append('title', fileList.value[0].name)
      if (currentCategoryId.value) fd.append('category_id', currentCategoryId.value)
      await uploadMedia(fd)
    } else {
      const fd = new FormData()
      fileList.value.forEach(f => fd.append('files', f.raw))
      if (currentCategoryId.value) fd.append('category_id', currentCategoryId.value)
      await batchUploadMedia(fd)
    }
    ElMessage.success('上传成功')
    showUploadDialog.value = false
    fileList.value = []
    loadMedia()
  } catch (e) {} finally { uploading.value = false }
}

onMounted(async () => {
  await loadCategories()
  await loadMedia()
})
</script>

<style lang="scss" scoped>
.media-picker {
  min-height: 500px;
  display: flex;
  flex-direction: column;
}
.picker-toolbar {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}
.picker-content {
  flex: 1;
  display: flex;
  gap: 16px;
  min-height: 400px;
}
.category-sidebar {
  width: 180px;
  border: 1px solid #e6e8eb;
  border-radius: 8px;
  padding: 12px;
  background: #fafbfc;
  overflow-y: auto;
  .sidebar-title {
    font-weight: 600;
    margin-bottom: 8px;
    font-size: 14px;
  }
}
.media-grid-wrap {
  flex: 1;
  overflow-y: auto;
}
.media-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: 12px;
}
.media-card {
  border: 2px solid transparent;
  border-radius: 8px;
  background: #fff;
  overflow: hidden;
  cursor: pointer;
  position: relative;
  transition: all 0.2s;
  &:hover {
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
    transform: translateY(-2px);
  }
  &.is-selected {
    border-color: #409eff;
    background: #ecf5ff;
  }
  .check-wrap {
    position: absolute;
    top: 8px;
    right: 8px;
    z-index: 2;
  }
}
.thumb {
  position: relative;
  aspect-ratio: 4 / 3;
  background: #f0f2f5;
  :deep(.el-image) { width: 100%; height: 100%; }
}
.type-placeholder { width: 100%; height: 100%; }
.type-badge {
  position: absolute;
  left: 8px;
  bottom: 8px;
  background: rgba(0,0,0,0.6);
  color: #fff;
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 4px;
}
.info {
  padding: 8px 10px;
  .title {
    font-size: 13px;
    font-weight: 500;
  }
  .meta {
    font-size: 12px;
    color: #909399;
    margin-top: 2px;
  }
}
</style>

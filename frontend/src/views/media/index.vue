<template>
  <div class="page-container">
    <div class="toolbar">
      <div class="toolbar-left">
        <el-input v-model="searchKeyword" placeholder="搜索素材名称" :prefix-icon="Search" clearable style="width:240px" @keyup.enter="loadMedia" @clear="loadMedia" />
        <el-select v-model="filterType" placeholder="类型" clearable style="width:120px" @change="loadMedia">
          <el-option v-for="(v, k) in MEDIA_TYPE_MAP" :key="k" :label="v.label" :value="k" />
        </el-select>
        <el-select v-model="filterCategory" placeholder="分类" clearable style="width:180px" @change="loadMedia">
          <el-option v-for="cat in flatCategories" :key="cat.id" :label="cat.name" :value="cat.id" />
        </el-select>
        <el-button type="primary" :icon="Search" @click="loadMedia">查询</el-button>
      </div>
      <div class="toolbar-right">
        <el-button type="primary" :icon="Upload" @click="showUploadDialog = true">上传素材</el-button>
        <el-button :icon="FolderAdd" @click="showCategoryDialog = true">分类管理</el-button>
      </div>
    </div>

    <el-row :gutter="16">
      <el-col :span="20" :offset="2">
        <div class="view-toolbar" style="margin-bottom:12px">
          <span style="color:#909399">共 {{ total }} 个素材</span>
        </div>

        <el-empty v-if="!loading && !mediaList.length" description="暂无素材" />
        <div v-else class="media-grid">
          <div v-for="item in mediaList" :key="item.id" class="media-card">
            <div class="thumb">
              <el-image v-if="item.media_type === 'image'" :src="item.thumbnail_url || item.file_url" fit="cover" preview-src-list="[item.file_url]" />
              <div v-else class="type-placeholder flex-center">
                <el-icon :size="48" color="#c0c4cc"><component :is="MEDIA_TYPE_MAP[item.media_type]?.icon" /></el-icon>
              </div>
              <div class="type-badge">
                <el-icon><component :is="MEDIA_TYPE_MAP[item.media_type]?.icon" /></el-icon>
                {{ MEDIA_TYPE_MAP[item.media_type]?.label }}
              </div>
            </div>
            <div class="info">
              <div class="title text-ellipsis" :title="item.title">{{ item.title }}</div>
              <div class="meta-row">
                <span>{{ item.file_size_formatted }}</span>
                <span v-if="item.resolution">{{ item.resolution }}</span>
                <span v-if="item.duration">{{ item.duration }}s</span>
              </div>
              <div class="meta-row meta-secondary">
                <span>{{ item.category_name || '未分类' }}</span>
                <el-tag v-if="item.is_compressed" size="small" type="success">已压缩</el-tag>
              </div>
            </div>
            <div class="actions">
              <el-button type="primary" link size="small" :icon="View">预览</el-button>
              <el-button type="primary" link size="small" :icon="Edit">编辑</el-button>
              <el-button type="danger" link size="small" :icon="Delete" @click="handleDelete(item)">删除</el-button>
            </div>
          </div>
        </div>

        <el-pagination
          style="margin-top:20px;justify-content:center;display:flex"
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[24, 48, 96]"
          layout="total, sizes, prev, pager, next, jumper"
          @current-change="loadMedia"
          @size-change="loadMedia"
        />
      </el-col>
    </el-row>

    <el-dialog v-model="showUploadDialog" title="上传素材" width="600px">
      <el-form label-width="100px">
        <el-form-item label="选择分类">
          <el-select v-model="uploadCategoryId" placeholder="请选择分类" style="width:100%">
            <el-option v-for="cat in flatCategories" :key="cat.id" :label="cat.name" :value="cat.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="自动压缩">
          <el-switch v-model="autoCompress" />
          <span style="margin-left:8px;color:#909399;font-size:12px">开启后图片将自动压缩并生成缩略图</span>
        </el-form-item>
      </el-form>
      <el-upload
        drag
        action="#"
        :auto-upload="false"
        :file-list="fileList"
        :on-change="(f, l) => fileList = l"
        multiple
      >
        <el-icon class="el-icon--upload" :size="40"><UploadFilled /></el-icon>
        <div class="el-upload__text">拖拽文件到此处，或<em>点击上传</em></div>
        <template #tip>
          <div class="el-upload__tip">
            图片 ≤ 10MB，音频 ≤ 50MB，视频 ≤ 500MB
          </div>
        </template>
      </el-upload>
      <template #footer>
        <el-button @click="showUploadDialog = false">取消</el-button>
        <el-button type="primary" :loading="uploading" @click="handleUpload">开始上传</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showCategoryDialog" title="分类管理" width="500px">
      <div class="category-tree">
        <el-tree
          :data="categoryTree"
          :props="{ label: 'name', children: 'children' }"
          node-key="id"
          default-expand-all
        >
          <template #default="{ node, data }">
            <span class="custom-tree-node">
              <span>{{ node.label }}</span>
              <span class="tree-actions">
                <el-button type="primary" link size="small" :icon="Plus">子分类</el-button>
                <el-button type="danger" link size="small" :icon="Delete">删除</el-button>
              </span>
            </span>
          </template>
        </el-tree>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Upload, UploadFilled, FolderAdd, View, Edit, Delete, Plus } from '@element-plus/icons-vue'
import { getMediaList, getCategoryTree, uploadMedia, batchUploadMedia, deleteMedia } from '@/api/media'
import { MEDIA_TYPE_MAP } from '@/utils/constants'

const searchKeyword = ref('')
const filterType = ref('')
const filterCategory = ref(null)
const mediaList = ref([])
const categoryTree = ref([])
const page = ref(1)
const pageSize = ref(24)
const total = ref(0)
const loading = ref(false)
const showUploadDialog = ref(false)
const showCategoryDialog = ref(false)
const fileList = ref([])
const uploadCategoryId = ref(null)
const autoCompress = ref(true)
const uploading = ref(false)

const flatten = (nodes, depth = 0) => {
  const res = []
  nodes.forEach(n => {
    res.push({ ...n, _depth: depth })
    if (n.children?.length) res.push(...flatten(n.children, depth + 1))
  })
  return res
}
const flatCategories = computed(() => flatten(categoryTree.value || []))

const loadMedia = async () => {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize.value }
    if (searchKeyword.value) params.search = searchKeyword.value
    if (filterType.value) params.media_type = filterType.value
    if (filterCategory.value) params.category_id = filterCategory.value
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
      if (uploadCategoryId.value) fd.append('category_id', uploadCategoryId.value)
      fd.append('auto_compress', autoCompress.value)
      await uploadMedia(fd)
    } else {
      const fd = new FormData()
      fileList.value.forEach(f => fd.append('files', f.raw))
      if (uploadCategoryId.value) fd.append('category_id', uploadCategoryId.value)
      await batchUploadMedia(fd)
    }
    ElMessage.success('上传成功')
    showUploadDialog.value = false
    fileList.value = []
    loadMedia()
  } catch (e) {} finally { uploading.value = false }
}

const handleDelete = (item) => {
  ElMessageBox.confirm(`确定删除素材"${item.title}"？`, '提示', {
    type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消'
  }).then(async () => {
    await deleteMedia(item.id)
    ElMessage.success('删除成功')
    loadMedia()
  }).catch(() => {})
}

onMounted(async () => {
  await loadCategories()
  await loadMedia()
})
</script>

<style lang="scss" scoped>
.media-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 16px;
}
.media-card {
  background: #fff;
  border: 1px solid #ebeef5;
  border-radius: 8px;
  overflow: hidden;
  transition: all 0.2s;
  &:hover {
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
    transform: translateY(-2px);
  }
}
.thumb {
  position: relative;
  aspect-ratio: 16 / 10;
  background: #f5f7fa;
  :deep(.el-image) { width: 100%; height: 100%; }
}
.type-placeholder { width: 100%; height: 100%; }
.type-badge {
  position: absolute;
  left: 8px;
  top: 8px;
  background: rgba(0,0,0,0.6);
  color: #fff;
  font-size: 12px;
  padding: 3px 10px;
  border-radius: 4px;
  display: flex;
  align-items: center;
  gap: 4px;
}
.info {
  padding: 12px;
  .title {
    font-size: 14px;
    font-weight: 500;
    color: #303133;
    margin-bottom: 6px;
  }
  .meta-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 12px;
    color: #606266;
    margin-top: 4px;
    gap: 6px;
  }
  .meta-secondary { color: #909399; }
}
.actions {
  display: flex;
  justify-content: space-around;
  padding: 8px 12px;
  border-top: 1px solid #f0f2f5;
}
.custom-tree-node {
  flex: 1;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-right: 8px;
}
.tree-actions { display: flex; gap: 4px; }
</style>

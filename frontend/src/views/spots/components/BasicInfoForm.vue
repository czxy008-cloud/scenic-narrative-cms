<template>
  <div class="card-panel" style="max-width:800px">
    <el-form :model="form" label-width="120px">
      <el-row :gutter="16">
        <el-col :span="12">
          <el-form-item label="景点编码">
            <el-input v-model="form.spot_code" disabled />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="景点类型">
            <el-input v-model="form.spot_type" placeholder="如：古建筑、自然景观" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="经度">
            <el-input-number v-model="form.longitude" :precision="6" :step="0.000001" controls-position="right" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="纬度">
            <el-input-number v-model="form.latitude" :precision="6" :step="0.000001" controls-position="right" />
          </el-form-item>
        </el-col>
        <el-col :span="24">
          <el-form-item label="封面图">
            <el-upload
              :show-file-list="false"
              :before-upload="handleCoverUpload"
              accept="image/*"
            >
              <div v-if="form.cover_image_url" class="cover-preview">
                <el-image :src="form.cover_image_url" style="width:160px;height:120px;border-radius:8px" fit="cover" />
                <div class="cover-mask">点击更换</div>
              </div>
              <el-button v-else type="primary" :icon="Upload">选择封面</el-button>
            </el-upload>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="排序">
            <el-input-number v-model="form.sort_order" :min="0" />
          </el-form-item>
        </el-col>
      </el-row>
      <el-form-item>
        <el-button type="primary" :icon="Check" @click="handleSave">保存修改</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { ref, reactive, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { Upload, Check } from '@element-plus/icons-vue'
import { updateSpot } from '@/api/scenic'
import { uploadMedia } from '@/api/media'

const props = defineProps({ spot: Object, version: Object })
const emit = defineEmits(['saved'])

const form = reactive({
  spot_code: '', default_name: '', spot_type: '',
  longitude: null, latitude: null, sort_order: 0,
  cover_image_id: null, cover_image_url: ''
})

watch(() => props.spot, (s) => {
  if (s) {
    Object.assign(form, {
      spot_code: s.spot_code, default_name: s.default_name, spot_type: s.spot_type,
      longitude: s.longitude, latitude: s.latitude, sort_order: s.sort_order,
      cover_image_id: s.cover_image_id, cover_image_url: s.cover_image_url
    })
  }
}, { immediate: true, deep: true })

const handleCoverUpload = async (file) => {
  const fd = new FormData()
  fd.append('file', file)
  fd.append('title', file.name)
  try {
    const res = await uploadMedia(fd)
    if (res?.asset) {
      form.cover_image_id = res.asset.id
      form.cover_image_url = res.asset.file_url
      ElMessage.success('封面上传成功')
    }
    return false
  } catch (e) { return false }
}

const handleSave = async () => {
  await updateSpot(props.spot.id, form)
  ElMessage.success('保存成功')
  emit('saved')
}
</script>

<style lang="scss" scoped>
.cover-preview {
  position: relative;
  display: inline-block;
  cursor: pointer;
  .cover-mask {
    position: absolute;
    inset: 0;
    background: rgba(0,0,0,0.5);
    color: #fff;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 8px;
    opacity: 0;
    transition: opacity 0.2s;
  }
  &:hover .cover-mask { opacity: 1; }
}
</style>

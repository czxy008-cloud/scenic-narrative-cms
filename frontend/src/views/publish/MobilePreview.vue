<template>
  <div class="preview-page">
    <div class="preview-header">
      <el-button :icon="ArrowLeft" link @click="$router.back()">返回</el-button>
      <h3>手机端模拟预览</h3>
      <div class="header-actions">
        <el-select v-model="deviceType" style="width:140px">
          <el-option label="iPhone 15" value="iphone" />
          <el-option label="华为 Mate" value="huawei" />
          <el-option label="Android通用" value="android" />
        </el-select>
        <el-button type="primary" :icon="PictureFilled" @click="showQR = true">查看二维码</el-button>
      </div>
    </div>

    <div class="preview-body flex-center">
      <div class="phone-frame" :class="deviceType">
        <div class="phone-notch"></div>
        <div class="phone-screen">
          <iframe v-if="iframeUrl" :src="iframeUrl" class="preview-iframe" sandbox="allow-scripts" />
          <div v-else class="preview-placeholder flex-center">
            <div class="placeholder-content">
              <el-icon :size="64" color="#c0c4cc"><Iphone /></el-icon>
              <p>加载预览内容...</p>
              <div class="mock-content">
                <h2>{{ spotData?.default_name || '景点名称' }}</h2>
                <div class="mock-cover"></div>
                <div class="mock-text-lines">
                  <div v-for="i in 6" :key="i" class="mock-line"></div>
                </div>
              </div>
            </div>
          </div>
        </div>
        <div class="phone-bar"></div>
      </div>

      <div class="preview-info card-panel" style="margin-left:40px">
        <h4 style="margin-top:0">预览信息</h4>
        <el-descriptions :column="1" border size="small">
          <el-descriptions-item label="景点">{{ spotData?.default_name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="版本">v{{ versionId }}</el-descriptions-item>
          <el-descriptions-item label="预览Token">{{ token }}</el-descriptions-item>
          <el-descriptions-item label="访问链接">
            <el-link type="primary" :href="previewUrl" target="_blank">{{ previewUrl }}</el-link>
          </el-descriptions-item>
        </el-descriptions>

        <el-divider />

        <h4>翻译完成度</h4>
        <div v-for="(p, code) in progress?.details || {}" :key="code" class="lang-progress">
          <div class="flex-between">
            <span>{{ LANGUAGE_LABELS[code] }}</span>
            <span>{{ p.progress }}%</span>
          </div>
          <el-progress :percentage="p.progress" :status="p.is_complete ? 'success' : ''" :stroke-width="8" />
        </div>
      </div>
    </div>

    <el-dialog v-model="showQR" title="扫码预览" width="360px">
      <div class="qr-container flex-center" style="padding:20px 0">
        <div v-if="qrCodeUrl">
          <el-image :src="qrCodeUrl" style="width:240px;height:240px" fit="contain" />
        </div>
        <div v-else class="qr-mock flex-center" style="width:240px;height:240px;border:1px solid #e6e8eb;border-radius:8px">
          <div style="text-align:center;color:#909399">
            <el-icon :size="48"><QrCode /></el-icon>
            <p>二维码生成中...</p>
          </div>
        </div>
      </div>
      <div style="text-align:center;color:#606266;font-size:13px">
        使用手机扫描二维码，即可查看实际渲染效果
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ArrowLeft, PictureFilled, Iphone, QrCode } from '@element-plus/icons-vue'
import { getSpotDetail } from '@/api/scenic'
import { getTranslationProgress } from '@/api/i18n'
import { createPreview } from '@/api/publish'
import { LANGUAGE_LABELS } from '@/utils/constants'

const route = useRoute()
const spotId = route.params.id
const token = route.query.token
const versionId = route.query.v

const deviceType = ref('iphone')
const showQR = ref(false)
const spotData = ref(null)
const progress = ref(null)
const previewUrl = ref('')
const qrCodeUrl = ref('')
const iframeUrl = ref('')

const loadData = async () => {
  try {
    spotData.value = await getSpotDetail(spotId)
    if (versionId) {
      progress.value = await getTranslationProgress(versionId)
    }
    if (!token && versionId) {
      const res = await createPreview({ spot_id: spotId, version_id: versionId })
      qrCodeUrl.value = res.qr_code_url
      previewUrl.value = res.preview_url
    } else {
      previewUrl.value = `https://preview.example.com/scenic/${spotId}?token=${token || ''}`
    }
  } catch (e) {}
}

onMounted(loadData)
</script>

<style lang="scss" scoped>
.preview-page {
  min-height: 100vh;
  background: #1e1e1e;
  color: #fff;
}
.preview-header {
  background: #2a2a2a;
  padding: 12px 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  h3 { margin: 0; color: #fff; font-size: 16px; }
  :deep(.el-button) { color: #fff; }
}
.header-actions { margin-left: auto; display: flex; gap: 8px; align-items: center; }

.preview-body {
  padding: 40px;
}

.phone-frame {
  width: 375px;
  height: 760px;
  background: #000;
  border-radius: 48px;
  padding: 14px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.5);
  position: relative;
  &.iphone {
    border-radius: 52px;
    .phone-notch {
      position: absolute;
      top: 20px;
      left: 50%;
      transform: translateX(-50%);
      width: 120px;
      height: 30px;
      background: #000;
      border-radius: 20px;
      z-index: 10;
    }
  }
}
.phone-screen {
  width: 100%;
  height: 100%;
  background: #fff;
  border-radius: 36px;
  overflow: hidden;
  position: relative;
}
.preview-iframe {
  width: 100%;
  height: 100%;
  border: 0;
}
.preview-placeholder {
  width: 100%;
  height: 100%;
  background: linear-gradient(180deg, #f5f7fa 0%, #e8ecf1 100%);
  color: #606266;
  flex-direction: column;
}
.placeholder-content {
  text-align: center;
  padding: 20px;
  width: 100%;
}
.mock-content {
  margin-top: 24px;
  text-align: left;
  padding: 0 16px;
  h2 { color: #303133; font-size: 20px; margin: 0 0 12px; }
}
.mock-cover {
  width: 100%;
  height: 180px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  margin-bottom: 16px;
}
.mock-text-lines { display: flex; flex-direction: column; gap: 8px; }
.mock-line {
  height: 14px;
  background: #e0e4ea;
  border-radius: 4px;
  &:nth-child(1) { width: 100%; }
  &:nth-child(2) { width: 95%; }
  &:nth-child(3) { width: 88%; }
  &:nth-child(4) { width: 100%; }
  &:nth-child(5) { width: 92%; }
  &:nth-child(6) { width: 70%; }
}
.phone-bar {
  position: absolute;
  bottom: 8px;
  left: 50%;
  transform: translateX(-50%);
  width: 120px;
  height: 4px;
  background: #333;
  border-radius: 2px;
}

.preview-info {
  width: 320px;
  color: #303133;
  h4 { color: #303133; }
}
.lang-progress {
  margin-bottom: 12px;
}
</style>

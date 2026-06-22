# 景区沉浸式导览内容管理系统 (Scenic Narrative CMS)

> 让文化故事真正活起来 —— 为景区打造的一站式沉浸式导览内容管理后台

## 📋 项目概览

本系统为景区提供完整的沉浸式导览内容生产与管理能力，基于 **Python Django + Vue3 + MySQL** 技术栈构建。

### 核心特性

| 模块 | 功能描述 |
|------|---------|
| **景点管理** | 景点基础信息维护、版本迭代管理（编辑→审核→发布→归档） |
| **媒体素材库** | 图片/音频/视频混合上传、自动压缩、缩略图生成、多级分类树形标签 |
| **多语言翻译** | 中英日韩四套解说词、翻译进度条、缺失项黄色预警高亮、AI批量翻译 |
| **可视化编辑** | 拖拽排序素材、Tab切换语言版本、实时保存 |
| **预览发布** | iPhone/Android手机端模拟视图、扫码预览、CDN一键同步 |
| **安全审计** | 全量操作审计日志、敏感操作二次确认码机制 |

---

## 🏗️ 技术架构

```
scenic-narrative-cms/
├── backend/                    # Django 后端
│   ├── config/                 # 项目配置 (settings, urls, wsgi, celery)
│   ├── apps/
│   │   ├── scenic/             # 景点与版本管理
│   │   ├── media/              # 媒体素材上传与分类
│   │   ├── i18n/               # 多语言内容
│   │   ├── audit/              # 审计日志 & 敏感操作确认
│   │   └── publish/            # 预览发布 & CDN同步
│   ├── common/                 # 公共服务层
│   │   ├── utils.py            # 文件处理/压缩/缩略图
│   │   ├── media_service.py    # 素材上传/排序/分类树服务
│   │   ├── i18n_service.py     # 多语言进度/翻译服务
│   │   ├── publish_service.py  # 版本迭代/发布/预览服务
│   │   └── cdn_service.py      # CDN上传 & 二维码生成
│   └── sql/                    # MySQL建表脚本 (含版本迁移)
└── frontend/                   # Vue3 前端
    ├── src/
    │   ├── layout/             # 后台布局 (侧边栏+顶栏)
    │   ├── views/              # 页面
    │   │   ├── login/          # 登录页
    │   │   ├── dashboard/      # 工作台概览
    │   │   ├── spots/          # 景点列表 & 编辑器
    │   │   ├── media/          # 素材库
    │   │   ├── translations/   # 多语言翻译总览
    │   │   ├── publish/        # 发布管理 + 手机模拟预览
    │   │   └── audit/          # 审计日志
    │   ├── components/         # 公共组件 (MediaPicker 素材选择器)
    │   ├── stores/             # Pinia状态管理
    │   ├── api/                # REST API 封装
    │   └── utils/              # 请求工具 & 常量配置
```

---

## 🗄️ 数据库设计

### 建表脚本

| 文件 | 版本 | 说明 |
|------|------|------|
| [sql/001_initial_schema.sql](backend/sql/001_initial_schema.sql) | v1.0.0 | 核心表结构（景点/版本/素材/多语言/发布/审计） |
| [sql/003_migration_v1.1.0.sql](backend/sql/003_migration_v1.1.0.sql) | v1.1.0 | 新增收藏夹、游览路线、反馈功能 |
| [sql/004_migration_v1.2.0.sql](backend/sql/004_migration_v1.2.0.sql) | v1.2.0 | 新增AI翻译任务、批量操作任务 |

### 版本迭代逻辑

通过 `content_version` 表实现内容版本管理：
- 每个景点可维护多个版本（`version_number` 递增）
- `base_version_id` 记录版本来源，便于回溯差异
- `snapshot_data` JSON字段存储版本创建时的完整快照
- 状态流转：`编辑中 → 待审核 → 已发布 → 已归档`
- `spot.current_version_id` 与 `spot.published_version_id` 双字段区分编辑版和线上版

### 核心表清单

- `scenic_spot` 景点主表
- `content_version` 内容版本（核心版本迭代表）
- `version_media_relation` 版本-素材关联（含拖拽排序 `sort_order`）
- `media_asset` 媒体素材（图片/音频/视频统一存储）
- `media_category` 素材分类（多级树形 `parent_id`+`path`）
- `content_i18n` 多语言内容（中英日韩四语言行）
- `publish_record` 发布记录（含预览二维码、CDN同步状态）
- `audit_log` 审计日志（全量操作记录）
- `sensitive_operation_confirm` 敏感操作二次确认
- `db_schema_version` 数据库结构版本追踪

---

## 🚀 快速开始

### 环境要求

- Python 3.10+
- Node.js 18+
- MySQL 8.0+
- Redis (可选，用于 Celery 异步任务)
- FFmpeg (可选，用于音视频处理)

### 后端启动

```bash
cd backend

# 1. 创建虚拟环境
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 导入数据库
mysql -u root -p < sql/001_initial_schema.sql
# (可选) 执行后续迁移脚本
mysql -u root -p < sql/003_migration_v1.1.0.sql
mysql -u root -p < sql/004_migration_v1.2.0.sql

# 4. 配置环境变量 (Windows PowerShell)
$env:DB_NAME="scenic_narrative_cms"
$env:DB_USER="root"
$env:DB_PASSWORD="your_password"
$env:DJANGO_SECRET_KEY="your-secret-key"

# 5. 启动服务
python manage.py runserver 0.0.0.0:8000
```

后端服务启动后可访问：
- API 文档：http://127.0.0.1:8000/swagger/
- Django Admin：http://127.0.0.1:8000/admin/

### 前端启动

```bash
cd frontend

# 1. 安装依赖
npm install
# 或: pnpm install / yarn

# 2. 启动开发服务器
npm run dev
```

访问 http://localhost:5173 进入登录页面。

> 默认后台测试账号：`admin` / 在 Django Admin 中自行设置密码

---

## 🔌 REST API 一览

### 景点模块 `/api/scenic/`

| 方法 | 路径 | 说明 |
|------|------|------|
| GET/POST | `/spots/` | 景点列表 / 创建景点 |
| GET/PUT/DELETE | `/spots/{id}/` | 景点详情 / 更新 / 删除 |
| GET/POST | `/spots/{id}/versions/` | 景点版本列表 / 新建版本 |
| POST | `/spots/{id}/submit-review/` | 提交审核 |
| GET | `/versions/{id}/` | 版本详情（含素材关联与翻译进度） |
| POST | `/versions/{id}/reorder-media/` | 拖拽重排素材 |
| POST | `/versions/{id}/add-media/` | 向版本添加素材 |
| POST | `/versions/{id}/remove-media/` | 从版本移除素材 |

### 素材模块 `/api/media/`

| 方法 | 路径 | 说明 |
|------|------|------|
| GET/POST | `/categories/` | 分类列表 / 新建分类 |
| GET | `/categories/tree/` | 多级分类树 |
| GET/DELETE | `/assets/`, `/assets/{id}/` | 素材 CRUD |
| POST | `/assets/upload/` | 单文件上传（自动压缩+缩略图） |
| POST | `/assets/batch-upload/` | 批量上传 |

### 多语言模块 `/api/i18n/`

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/contents/by-version/{version_id}/` | 获取某版本全部语言内容 |
| POST | `/contents/update-content/` | 更新某语言内容（自动计算进度） |
| GET | `/contents/progress/{version_id}/` | 获取翻译完成度 |
| POST | `/contents/batch-translate/` | AI批量翻译填充 |

### 发布模块 `/api/publish/`

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/records/` | 发布记录列表 |
| POST | `/records/publish/` | 正式发布（可选二次确认码） |
| POST | `/records/preview/` | 生成预览（返回二维码URL+预览Token） |
| POST | `/records/sync-cdn/` | 同步素材到CDN |
| POST | `/records/unpublish/` | 下线景点 |

### 审计模块 `/api/audit/`

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/logs/` | 审计日志列表（只读） |
| POST | `/confirmations/request/` | 申请敏感操作确认码 |
| POST | `/confirmations/approve/` | 确认敏感操作 |
| POST | `/confirmations/reject/` | 拒绝敏感操作 |

---

## 🖼️ 核心功能截图说明

### 1. 景点内容编辑器
- Tab 页切换：基础信息 / 媒体素材 / 多语言内容 / 版本历史
- 媒体素材支持拖拽排序（图集），区分封面/图集/解说/背景音乐/视频

### 2. 多语言翻译管理
- 进度条直观显示4个语种完成度
- 缺失字段自动高亮黄色背景（CSS类：`missing-field`）
- 支持 AI 一键翻译（基于源语言批量填充空白字段）

### 3. 手机端模拟预览
- 逼真的 iPhone 外壳样式，支持切换设备类型
- 生成二维码，运营人员用手机扫码即可查看实际渲染效果
- 预览Token有时效限制（默认24小时）

### 4. 审计日志
- 记录所有增删改查、登录、发布操作
- 敏感操作标红预警，支持按操作人/类型/资源过滤
- 完整保留请求参数、修改前后JSON快照

---

## 🔒 安全机制

1. **Token 认证**：REST API 使用 DRF TokenAuthentication
2. **CORS 防护**：django-cors-headers 限制跨域来源
3. **审计中间件**：`apps.audit.middleware.AuditLogMiddleware` 自动记录所有请求
4. **敏感操作二次确认**：发布/下线/删除等操作需通过邮件/短信发送确认码
5. **文件上传安全**：严格校验 MIME 类型、文件大小、MD5 去重
6. **密码加密**：Django PBKDF2 密码哈希

---

## ⚙️ 配置说明

### 关键环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `DJANGO_SECRET_KEY` | - | Django 密钥（生产环境必填） |
| `DJANGO_DEBUG` | `True` | 调试模式开关 |
| `DB_NAME` | `scenic_narrative_cms` | 数据库名 |
| `DB_USER` | `root` | 数据库用户 |
| `DB_PASSWORD` | - | 数据库密码 |
| `DB_HOST` | `127.0.0.1` | 数据库地址 |
| `CDN_ENABLED` | `False` | CDN 同步开关 |
| `CDN_ENDPOINT` | - | S3 兼容 CDN 端点 |
| `PREVIEW_BASE_URL` | - | 移动端预览 H5 地址 |
| `CELERY_BROKER` | `redis://localhost:6379/0` | Celery 队列地址 |

### 上传规格限制

在 `config/settings.py` → `UPLOAD_CONFIG` 中可调整：
- 图片最大 10MB，自动压缩至 1920px 宽度，质量 85%
- 音频最大 50MB
- 视频最大 500MB
- 缩略图默认 300×300

---

## 📄 License

内部项目，版权所有。

-- ============================================================
-- 景区沉浸式导览内容管理系统 - 数据库初始化脚本
-- 数据库版本: MySQL 8.0+
-- 字符集: utf8mb4
-- 包含内容版本迭代逻辑、多语言、媒体素材、审计日志等完整表结构
-- ============================================================

CREATE DATABASE IF NOT EXISTS `scenic_narrative_cms`
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE `scenic_narrative_cms`;

-- ============================================================
-- 1. 系统版本控制表 - 用于追踪数据库结构变更
-- ============================================================
DROP TABLE IF EXISTS `db_schema_version`;
CREATE TABLE `db_schema_version` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `version` VARCHAR(32) NOT NULL COMMENT '版本号，如v1.0.0',
    `description` VARCHAR(512) DEFAULT NULL COMMENT '版本描述',
    `script_name` VARCHAR(255) NOT NULL COMMENT '执行的脚本名称',
    `applied_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '执行时间',
    `applied_by` VARCHAR(64) DEFAULT NULL COMMENT '执行人',
    `checksum` VARCHAR(64) DEFAULT NULL COMMENT '脚本校验和',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_version` (`version`),
    KEY `idx_applied_at` (`applied_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='数据库结构版本控制表';

INSERT INTO `db_schema_version` (`version`, `description`, `script_name`, `applied_by`)
VALUES ('v1.0.0', '初始版本 - 核心表结构', '001_initial_schema.sql', 'system');

-- ============================================================
-- 2. 用户与权限相关表
-- ============================================================
DROP TABLE IF EXISTS `sys_user`;
CREATE TABLE `sys_user` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `username` VARCHAR(64) NOT NULL COMMENT '用户名',
    `password` VARCHAR(255) NOT NULL COMMENT '密码（加密）',
    `real_name` VARCHAR(64) DEFAULT NULL COMMENT '真实姓名',
    `email` VARCHAR(128) DEFAULT NULL COMMENT '邮箱',
    `phone` VARCHAR(32) DEFAULT NULL COMMENT '手机号',
    `avatar` VARCHAR(512) DEFAULT NULL COMMENT '头像URL',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态: 1=正常, 0=禁用',
    `is_superuser` TINYINT NOT NULL DEFAULT 0 COMMENT '是否超级管理员',
    `last_login_at` DATETIME DEFAULT NULL COMMENT '最后登录时间',
    `last_login_ip` VARCHAR(64) DEFAULT NULL COMMENT '最后登录IP',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_username` (`username`),
    KEY `idx_email` (`email`),
    KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='系统用户表';

DROP TABLE IF EXISTS `sys_role`;
CREATE TABLE `sys_role` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `name` VARCHAR(64) NOT NULL COMMENT '角色名称',
    `code` VARCHAR(64) NOT NULL COMMENT '角色编码',
    `description` VARCHAR(255) DEFAULT NULL COMMENT '描述',
    `status` TINYINT NOT NULL DEFAULT 1,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_code` (`code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='系统角色表';

DROP TABLE IF EXISTS `sys_user_role`;
CREATE TABLE `sys_user_role` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `user_id` BIGINT UNSIGNED NOT NULL,
    `role_id` BIGINT UNSIGNED NOT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_user_role` (`user_id`, `role_id`),
    KEY `idx_role_id` (`role_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户角色关联表';

-- ============================================================
-- 3. 媒体素材分类 - 多级树形结构
-- ============================================================
DROP TABLE IF EXISTS `media_category`;
CREATE TABLE `media_category` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `parent_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '父分类ID，NULL表示顶级',
    `name` VARCHAR(128) NOT NULL COMMENT '分类名称',
    `code` VARCHAR(64) NOT NULL COMMENT '分类编码',
    `level` INT NOT NULL DEFAULT 1 COMMENT '层级深度',
    `path` VARCHAR(1024) DEFAULT NULL COMMENT '层级路径，如/1/5/12/',
    `sort_order` INT NOT NULL DEFAULT 0 COMMENT '排序',
    `icon` VARCHAR(255) DEFAULT NULL COMMENT '分类图标',
    `description` VARCHAR(512) DEFAULT NULL,
    `status` TINYINT NOT NULL DEFAULT 1,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_code` (`code`),
    KEY `idx_parent_id` (`parent_id`),
    KEY `idx_level` (`level`),
    KEY `idx_sort` (`sort_order`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='媒体素材分类表（多级树形）';

-- ============================================================
-- 4. 媒体素材表 - 支持图片/音频/视频混合管理
-- ============================================================
DROP TABLE IF EXISTS `media_asset`;
CREATE TABLE `media_asset` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `category_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '分类ID',
    `media_type` VARCHAR(16) NOT NULL COMMENT '类型: image/audio/video',
    `title` VARCHAR(255) NOT NULL COMMENT '素材标题',
    `description` TEXT DEFAULT NULL COMMENT '素材描述',
    `file_name` VARCHAR(255) NOT NULL COMMENT '原始文件名',
    `file_path` VARCHAR(512) NOT NULL COMMENT '存储路径',
    `file_url` VARCHAR(1024) NOT NULL COMMENT '访问URL',
    `thumbnail_url` VARCHAR(1024) DEFAULT NULL COMMENT '缩略图URL',
    `file_size` BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '文件大小(字节)',
    `mime_type` VARCHAR(64) DEFAULT NULL COMMENT 'MIME类型',
    `width` INT DEFAULT NULL COMMENT '图片/视频宽度',
    `height` INT DEFAULT NULL COMMENT '图片/视频高度',
    `duration` INT DEFAULT NULL COMMENT '音视频时长(秒)',
    `md5_hash` VARCHAR(32) DEFAULT NULL COMMENT '文件MD5，用于去重',
    `tags` JSON DEFAULT NULL COMMENT '标签数组，如["自然","山水"]',
    `meta_data` JSON DEFAULT NULL COMMENT '扩展元数据',
    `uploader_id` BIGINT UNSIGNED NOT NULL COMMENT '上传者ID',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '1=正常, 2=审核中, 0=已删除',
    `is_compressed` TINYINT NOT NULL DEFAULT 0 COMMENT '是否已压缩',
    `cdn_url` VARCHAR(1024) DEFAULT NULL COMMENT 'CDN同步后的URL',
    `cdn_synced_at` DATETIME DEFAULT NULL COMMENT 'CDN同步时间',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_category` (`category_id`),
    KEY `idx_media_type` (`media_type`),
    KEY `idx_uploader` (`uploader_id`),
    KEY `idx_status` (`status`),
    KEY `idx_created` (`created_at`),
    KEY `idx_md5` (`md5_hash`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='媒体素材表';

-- ============================================================
-- 5. 景区/景点表 - 核心内容实体，含版本控制
-- ============================================================
DROP TABLE IF EXISTS `scenic_spot`;
CREATE TABLE `scenic_spot` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `spot_code` VARCHAR(64) NOT NULL COMMENT '景点唯一编码',
    `default_name` VARCHAR(255) NOT NULL COMMENT '默认名称（用于后台展示）',
    `spot_type` VARCHAR(32) DEFAULT NULL COMMENT '景点类型: 景点/建筑/文物/展厅等',
    `parent_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '父级景点ID，支持区域分组',
    `longitude` DECIMAL(10, 6) DEFAULT NULL COMMENT '经度',
    `latitude` DECIMAL(10, 6) DEFAULT NULL COMMENT '纬度',
    `cover_image_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '封面图素材ID',
    `sort_order` INT NOT NULL DEFAULT 0,
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '1=草稿, 2=待审核, 3=已发布, 0=已下线',
    `current_version_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '当前生效版本ID',
    `published_version_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '已发布版本ID',
    `creator_id` BIGINT UNSIGNED NOT NULL,
    `published_at` DATETIME DEFAULT NULL COMMENT '发布时间',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_spot_code` (`spot_code`),
    KEY `idx_parent` (`parent_id`),
    KEY `idx_status` (`status`),
    KEY `idx_creator` (`creator_id`),
    KEY `idx_sort` (`sort_order`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='景区/景点主表';

-- ============================================================
-- 6. 内容版本表 - 核心版本迭代逻辑
-- ============================================================
DROP TABLE IF EXISTS `content_version`;
CREATE TABLE `content_version` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `spot_id` BIGINT UNSIGNED NOT NULL COMMENT '关联景点ID',
    `version_number` INT NOT NULL DEFAULT 1 COMMENT '版本号，递增',
    `version_label` VARCHAR(64) DEFAULT NULL COMMENT '版本标签，如v1.0.2',
    `change_summary` VARCHAR(512) DEFAULT NULL COMMENT '变更说明',
    `base_version_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '基于哪个版本创建',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '1=编辑中, 2=待审核, 3=已发布, 4=已归档',
    `cover_image_id` BIGINT UNSIGNED DEFAULT NULL,
    `narration_audio_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '解说音频ID',
    `background_audio_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '背景音乐ID',
    `video_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '关联视频ID',
    `creator_id` BIGINT UNSIGNED NOT NULL COMMENT '创建者',
    `reviewer_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '审核者',
    `reviewed_at` DATETIME DEFAULT NULL COMMENT '审核时间',
    `review_comment` VARCHAR(1024) DEFAULT NULL COMMENT '审核意见',
    `snapshot_data` JSON DEFAULT NULL COMMENT '内容快照，便于回溯',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_spot_version` (`spot_id`, `version_number`),
    KEY `idx_spot_id` (`spot_id`),
    KEY `idx_status` (`status`),
    KEY `idx_creator` (`creator_id`),
    KEY `idx_base_version` (`base_version_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='内容版本表（版本迭代核心）';

-- ============================================================
-- 7. 版本与素材关联表 - 支持拖拽排序
-- ============================================================
DROP TABLE IF EXISTS `version_media_relation`;
CREATE TABLE `version_media_relation` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `version_id` BIGINT UNSIGNED NOT NULL,
    `media_id` BIGINT UNSIGNED NOT NULL,
    `media_role` VARCHAR(32) NOT NULL DEFAULT 'gallery' COMMENT '角色: cover/gallery/narration/background/video',
    `sort_order` INT NOT NULL DEFAULT 0 COMMENT '拖拽排序值',
    `caption_i18n` JSON DEFAULT NULL COMMENT '图片说明多语言',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_version_media_role` (`version_id`, `media_id`, `media_role`),
    KEY `idx_version` (`version_id`),
    KEY `idx_media` (`media_id`),
    KEY `idx_sort` (`sort_order`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='版本与媒体素材关联表（支持排序）';

-- ============================================================
-- 8. 多语言内容表 - 中英日韩四套解说词
-- ============================================================
DROP TABLE IF EXISTS `content_i18n`;
CREATE TABLE `content_i18n` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `version_id` BIGINT UNSIGNED NOT NULL COMMENT '关联版本ID',
    `lang_code` VARCHAR(16) NOT NULL COMMENT '语言: zh-CN/en-US/ja-JP/ko-KR',
    `spot_name` VARCHAR(255) DEFAULT NULL COMMENT '景点名称',
    `short_description` VARCHAR(512) DEFAULT NULL COMMENT '简短介绍',
    `full_description` TEXT DEFAULT NULL COMMENT '完整解说词',
    `narrative_text` MEDIUMTEXT DEFAULT NULL COMMENT '沉浸式叙事文本',
    `cultural_story` MEDIUMTEXT DEFAULT NULL COMMENT '文化故事',
    `historical_background` MEDIUMTEXT DEFAULT NULL COMMENT '历史背景',
    `tips` VARCHAR(1024) DEFAULT NULL COMMENT '游览提示',
    `meta_title` VARCHAR(255) DEFAULT NULL COMMENT 'SEO标题',
    `meta_keywords` VARCHAR(512) DEFAULT NULL COMMENT 'SEO关键词',
    `meta_description` VARCHAR(1024) DEFAULT NULL COMMENT 'SEO描述',
    `translator_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '翻译者',
    `translation_status` TINYINT NOT NULL DEFAULT 0 COMMENT '0=未开始, 1=翻译中, 2=已完成, 3=需要修订',
    `translation_progress` INT NOT NULL DEFAULT 0 COMMENT '翻译进度百分比 0-100',
    `reviewed_at` DATETIME DEFAULT NULL,
    `reviewer_id` BIGINT UNSIGNED DEFAULT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_version_lang` (`version_id`, `lang_code`),
    KEY `idx_version` (`version_id`),
    KEY `idx_lang` (`lang_code`),
    KEY `idx_trans_status` (`translation_status`),
    KEY `idx_translator` (`translator_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='多语言内容表';

-- ============================================================
-- 9. 发布记录表
-- ============================================================
DROP TABLE IF EXISTS `publish_record`;
CREATE TABLE `publish_record` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `spot_id` BIGINT UNSIGNED NOT NULL,
    `version_id` BIGINT UNSIGNED NOT NULL,
    `publish_type` VARCHAR(16) NOT NULL DEFAULT 'release' COMMENT 'release=正式发布, preview=预览发布',
    `cdn_synced` TINYINT NOT NULL DEFAULT 0 COMMENT '是否同步到CDN',
    `cdn_sync_status` VARCHAR(16) DEFAULT NULL COMMENT 'CDN同步状态: pending/syncing/success/failed',
    `cdn_sync_log` TEXT DEFAULT NULL COMMENT 'CDN同步日志',
    `cdn_synced_at` DATETIME DEFAULT NULL,
    `preview_qr_code` VARCHAR(1024) DEFAULT NULL COMMENT '预览二维码图片URL',
    `preview_token` VARCHAR(128) DEFAULT NULL COMMENT '预览访问令牌',
    `preview_expires_at` DATETIME DEFAULT NULL COMMENT '预览过期时间',
    `operator_id` BIGINT UNSIGNED NOT NULL COMMENT '操作人',
    `remark` VARCHAR(512) DEFAULT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_spot` (`spot_id`),
    KEY `idx_version` (`version_id`),
    KEY `idx_operator` (`operator_id`),
    KEY `idx_created` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='发布记录表';

-- ============================================================
-- 10. 敏感操作二次确认表
-- ============================================================
DROP TABLE IF EXISTS `sensitive_operation_confirm`;
CREATE TABLE `sensitive_operation_confirm` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `operation_type` VARCHAR(64) NOT NULL COMMENT '操作类型: publish/unpublish/delete/role_change等',
    `target_type` VARCHAR(32) NOT NULL COMMENT '目标类型: spot/version/media/user',
    `target_id` BIGINT UNSIGNED NOT NULL COMMENT '目标ID',
    `operation_data` JSON DEFAULT NULL COMMENT '操作参数快照',
    `requester_id` BIGINT UNSIGNED NOT NULL COMMENT '申请人',
    `approver_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '审批人',
    `confirm_code` VARCHAR(32) NOT NULL COMMENT '确认码，通过邮件/短信发送',
    `confirm_code_expires` DATETIME NOT NULL COMMENT '确认码过期时间',
    `status` TINYINT NOT NULL DEFAULT 0 COMMENT '0=待确认, 1=已确认, 2=已拒绝, 3=已过期',
    `confirmed_at` DATETIME DEFAULT NULL,
    `reject_reason` VARCHAR(512) DEFAULT NULL,
    `ip_address` VARCHAR(64) DEFAULT NULL,
    `user_agent` VARCHAR(512) DEFAULT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_confirm_code` (`confirm_code`),
    KEY `idx_requester` (`requester_id`),
    KEY `idx_status` (`status`),
    KEY `idx_target` (`target_type`, `target_id`),
    KEY `idx_created` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='敏感操作二次确认表';

-- ============================================================
-- 11. 审计日志表 - 记录所有后台操作
-- ============================================================
DROP TABLE IF EXISTS `audit_log`;
CREATE TABLE `audit_log` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `user_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '操作人ID，未登录为NULL',
    `username` VARCHAR(64) DEFAULT NULL COMMENT '操作人用户名（冗余便于查询）',
    `action` VARCHAR(64) NOT NULL COMMENT '动作: create/update/delete/login/logout/publish等',
    `resource_type` VARCHAR(64) NOT NULL COMMENT '资源类型: spot/version/media/user/role等',
    `resource_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '资源ID',
    `resource_name` VARCHAR(255) DEFAULT NULL COMMENT '资源名称（冗余）',
    `method` VARCHAR(16) DEFAULT NULL COMMENT 'HTTP方法: GET/POST/PUT/DELETE',
    `request_url` VARCHAR(1024) DEFAULT NULL,
    `request_params` JSON DEFAULT NULL COMMENT '请求参数',
    `old_value` JSON DEFAULT NULL COMMENT '修改前数据',
    `new_value` JSON DEFAULT NULL COMMENT '修改后数据',
    `ip_address` VARCHAR(64) DEFAULT NULL,
    `user_agent` VARCHAR(512) DEFAULT NULL,
    `status_code` INT DEFAULT NULL COMMENT '响应状态码',
    `error_message` TEXT DEFAULT NULL,
    `duration_ms` INT DEFAULT NULL COMMENT '请求耗时(毫秒)',
    `is_sensitive` TINYINT NOT NULL DEFAULT 0 COMMENT '是否敏感操作',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_user` (`user_id`),
    KEY `idx_action` (`action`),
    KEY `idx_resource` (`resource_type`, `resource_id`),
    KEY `idx_created` (`created_at`),
    KEY `idx_sensitive` (`is_sensitive`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='审计日志表';

-- ============================================================
-- 插入基础数据
-- ============================================================

INSERT INTO `sys_user` (`username`, `password`, `real_name`, `email`, `is_superuser`, `status`)
VALUES ('admin', 'pbkdf2_sha256$260000$change_me$change_me', '系统管理员', 'admin@example.com', 1, 1);

INSERT INTO `sys_role` (`name`, `code`, `description`, `status`) VALUES
('超级管理员', 'super_admin', '拥有所有权限', 1),
('内容管理员', 'content_admin', '管理景点内容与素材', 1),
('翻译员', 'translator', '负责多语言翻译', 1),
('审核员', 'reviewer', '负责内容审核与发布', 1),
('运营人员', 'operator', '负责内容运营发布', 1);

INSERT INTO `media_category` (`parent_id`, `name`, `code`, `level`, `path`, `sort_order`, `description`, `status`) VALUES
(NULL, '自然风光', 'nature', 1, '/1/', 1, '自然景观类素材', 1),
(NULL, '人文历史', 'culture', 1, '/2/', 2, '人文历史类素材', 1),
(NULL, '建筑景观', 'architecture', 1, '/3/', 3, '建筑类素材', 1),
(1, '山水风景', 'nature_mountain', 2, '/1/4/', 1, '山水景观', 1),
(1, '植物花卉', 'nature_plant', 2, '/1/5/', 2, '植物花卉', 1),
(2, '文物古迹', 'culture_relic', 2, '/2/6/', 1, '文物古迹', 1),
(2, '民俗风情', 'culture_folk', 2, '/2/7/', 2, '民俗风情', 1),
(3, '古典建筑', 'arch_classical', 2, '/3/8/', 1, '古典建筑', 1),
(3, '现代建筑', 'arch_modern', 2, '/3/9/', 2, '现代建筑', 1);

INSERT INTO `db_schema_version` (`version`, `description`, `script_name`, `applied_by`)
VALUES ('v1.0.1', '插入基础初始化数据', '002_seed_data.sql', 'system');

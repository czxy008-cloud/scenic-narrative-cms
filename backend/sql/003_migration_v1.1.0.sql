-- ============================================================
-- 数据库版本迁移脚本 v1.1.0
-- 新增：媒体素材收藏夹、景点游览路线、内容评论反馈
-- ============================================================

INSERT INTO `db_schema_version` (`version`, `description`, `script_name`, `applied_by`)
VALUES ('v1.1.0', '新增收藏夹、游览路线、反馈功能', '003_migration_v1.1.0.sql', 'system');

-- 媒体收藏夹
CREATE TABLE IF NOT EXISTS `media_favorite` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `user_id` BIGINT UNSIGNED NOT NULL,
    `media_id` BIGINT UNSIGNED NOT NULL,
    `folder_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '收藏文件夹ID',
    `remark` VARCHAR(255) DEFAULT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_user_media` (`user_id`, `media_id`),
    KEY `idx_user` (`user_id`),
    KEY `idx_folder` (`folder_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='素材收藏夹';

-- 游览路线
CREATE TABLE IF NOT EXISTS `tour_route` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `route_code` VARCHAR(64) NOT NULL,
    `default_name` VARCHAR(255) NOT NULL,
    `estimated_duration` INT DEFAULT NULL COMMENT '预计时长(分钟)',
    `distance` DECIMAL(10, 2) DEFAULT NULL COMMENT '距离(米)',
    `difficulty` TINYINT DEFAULT 1 COMMENT '难度1-5',
    `cover_image_id` BIGINT UNSIGNED DEFAULT NULL,
    `status` TINYINT NOT NULL DEFAULT 1,
    `creator_id` BIGINT UNSIGNED NOT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_route_code` (`route_code`),
    KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='游览路线表';

CREATE TABLE IF NOT EXISTS `tour_route_spot` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `route_id` BIGINT UNSIGNED NOT NULL,
    `spot_id` BIGINT UNSIGNED NOT NULL,
    `sort_order` INT NOT NULL DEFAULT 0,
    `stay_time` INT DEFAULT NULL COMMENT '建议停留时间(分钟)',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_route_spot` (`route_id`, `spot_id`),
    KEY `idx_route` (`route_id`),
    KEY `idx_sort` (`sort_order`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='路线景点关联表';

-- 内容反馈
CREATE TABLE IF NOT EXISTS `content_feedback` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `spot_id` BIGINT UNSIGNED NOT NULL,
    `version_id` BIGINT UNSIGNED DEFAULT NULL,
    `lang_code` VARCHAR(16) DEFAULT NULL,
    `feedback_type` VARCHAR(32) DEFAULT NULL COMMENT 'translation_error/content_error/suggestion',
    `content` TEXT NOT NULL,
    `reporter_id` BIGINT UNSIGNED DEFAULT NULL,
    `status` TINYINT NOT NULL DEFAULT 0 COMMENT '0=待处理,1=处理中,2=已解决',
    `handler_id` BIGINT UNSIGNED DEFAULT NULL,
    `handle_note` VARCHAR(512) DEFAULT NULL,
    `handled_at` DATETIME DEFAULT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_spot` (`spot_id`),
    KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='内容反馈表';

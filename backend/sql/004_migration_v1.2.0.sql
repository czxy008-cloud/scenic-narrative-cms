-- ============================================================
-- 数据库版本迁移脚本 v1.2.0
-- 新增：AI翻译任务队列、批量操作任务
-- ============================================================

INSERT INTO `db_schema_version` (`version`, `description`, `script_name`, `applied_by`)
VALUES ('v1.2.0', '新增AI翻译任务、批量操作', '004_migration_v1.2.0.sql', 'system');

-- AI翻译任务
CREATE TABLE IF NOT EXISTS `ai_translation_task` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `task_name` VARCHAR(255) NOT NULL,
    `version_id` BIGINT UNSIGNED NOT NULL,
    `source_lang` VARCHAR(16) NOT NULL,
    `target_langs` JSON NOT NULL COMMENT '目标语言数组',
    `fields_to_translate` JSON NOT NULL COMMENT '待翻译字段列表',
    `status` VARCHAR(16) NOT NULL DEFAULT 'pending' COMMENT 'pending/processing/completed/failed',
    `progress` INT NOT NULL DEFAULT 0,
    `total_items` INT DEFAULT 0,
    `completed_items` INT DEFAULT 0,
    `error_message` TEXT DEFAULT NULL,
    `result_data` JSON DEFAULT NULL,
    `creator_id` BIGINT UNSIGNED NOT NULL,
    `started_at` DATETIME DEFAULT NULL,
    `completed_at` DATETIME DEFAULT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_version` (`version_id`),
    KEY `idx_status` (`status`),
    KEY `idx_creator` (`creator_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI翻译任务表';

-- 批量操作任务
CREATE TABLE IF NOT EXISTS `batch_operation_task` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `task_type` VARCHAR(32) NOT NULL COMMENT 'publish/unpublish/delete/cdn_sync',
    `target_type` VARCHAR(32) NOT NULL,
    `target_ids` JSON NOT NULL COMMENT '批量目标ID数组',
    `status` VARCHAR(16) NOT NULL DEFAULT 'pending',
    `progress` INT NOT NULL DEFAULT 0,
    `total_count` INT DEFAULT 0,
    `success_count` INT DEFAULT 0,
    `failed_count` INT DEFAULT 0,
    `failed_details` JSON DEFAULT NULL,
    `creator_id` BIGINT UNSIGNED NOT NULL,
    `started_at` DATETIME DEFAULT NULL,
    `completed_at` DATETIME DEFAULT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_type` (`task_type`),
    KEY `idx_status` (`status`),
    KEY `idx_creator` (`creator_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='批量操作任务表';

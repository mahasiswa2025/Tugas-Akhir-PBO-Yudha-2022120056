-- ============================================================
-- SKRIP DATABASE HOME WORKOUT - LATIHAN RUMAHAN
-- Tugas Akhir Pemrograman Berorientasi Objek (PBO)
-- ============================================================

CREATE DATABASE IF NOT EXISTS `home_workout_db` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `home_workout_db`;

CREATE TABLE IF NOT EXISTS `users` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `username` VARCHAR(50) NOT NULL UNIQUE,
    `password_hash` VARCHAR(255) NOT NULL,
    `full_name` VARCHAR(100) NOT NULL,
    `age` INT NOT NULL,
    `weight_kg` DECIMAL(5,2) NOT NULL,
    `height_cm` DECIMAL(5,2) NOT NULL,
    `gender` ENUM('Laki-laki', 'Perempuan') DEFAULT 'Laki-laki',
    `goal` VARCHAR(100) DEFAULT 'Menjaga Kebugaran',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `workout_categories` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `code` VARCHAR(30) NOT NULL UNIQUE,
    `name` VARCHAR(100) NOT NULL,
    `description` TEXT,
    `difficulty` ENUM('Pemula', 'Menengah', 'Lanjutan') DEFAULT 'Pemula',
    `duration_minutes` INT NOT NULL,
    `estimated_calories` INT NOT NULL,
    `accent_color` VARCHAR(20) DEFAULT '#3B82F6'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `exercises` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `category_id` INT NOT NULL,
    `name` VARCHAR(100) NOT NULL,
    `muscle_group` VARCHAR(100) NOT NULL,
    `duration_sec` INT NOT NULL,
    `calories_per_min` DECIMAL(5,2) NOT NULL,
    `animation_type` VARCHAR(50) NOT NULL,
    `instructions` TEXT,
    CONSTRAINT `fk_ex_category` FOREIGN KEY (`category_id`) REFERENCES `workout_categories` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `workout_logs` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `user_id` INT NOT NULL,
    `category_id` INT NOT NULL,
    `workout_date` DATE NOT NULL,
    `duration_seconds` INT NOT NULL,
    `calories_burned` DECIMAL(7,2) NOT NULL,
    `exercises_completed` INT NOT NULL,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_log_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_log_cat` FOREIGN KEY (`category_id`) REFERENCES `workout_categories` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

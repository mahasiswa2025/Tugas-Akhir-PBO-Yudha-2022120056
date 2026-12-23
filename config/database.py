"""
Modul Konfigurasi & Koneksi Database MySQL
Menerapkan Singleton Pattern dan Enkapsulasi untuk manajemen koneksi.
"""

import mysql.connector
from mysql.connector import Error


class DatabaseConfig:
    """Menyimpan kredensial konfigurasi database MySQL."""

    def __init__(self, host="localhost", user="root", password="", database="home_workout_db", port=3306):
        self._host = host
        self._user = user
        self._password = password
        self._database = database
        self._port = port

    @property
    def host(self) -> str:
        return self._host

    @property
    def user(self) -> str:
        return self._user

    @property
    def password(self) -> str:
        return self._password

    @property
    def database(self) -> str:
        return self._database

    @property
    def port(self) -> int:
        return self._port


class DatabaseConnection:
    """
    Singleton Class untuk mengelola koneksi database MySQL.
    """
    _instance = None

    def __new__(cls, config: DatabaseConfig = None):
        if cls._instance is None:
            cls._instance = super(DatabaseConnection, cls).__new__(cls)
            cls._instance._config = config or DatabaseConfig()
            cls._instance._connection = None
        return cls._instance

    def get_connection(self):
        """Membuka koneksi baru atau mengembalikan koneksi yang sedang aktif."""
        try:
            if self._connection is None or not self._connection.is_connected():
                self._connection = mysql.connector.connect(
                    host=self._config.host,
                    user=self._config.user,
                    password=self._config.password,
                    database=self._config.database,
                    port=self._config.port
                )
            return self._connection
        except Error as e:
            raise ConnectionError(
                f"Gagal terhubung ke MySQL Database '{self._config.database}'.\n"
                f"Pastikan MySQL (Laragon/XAMPP) sudah dijalankan!\n"
                f"Detail Error: {e}"
            )

    def close(self):
        """Menutup koneksi database."""
        if self._connection and self._connection.is_connected():
            self._connection.close()
            self._connection = None


def init_database(config: DatabaseConfig = None) -> bool:
    """
    Menginisialisasi database, tabel, dan data awal latihan secara otomatis.
    """
    cfg = config or DatabaseConfig()
    try:
        conn = mysql.connector.connect(
            host=cfg.host,
            user=cfg.user,
            password=cfg.password,
            port=cfg.port
        )
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{cfg.database}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
        cursor.execute(f"USE `{cfg.database}`;")

        # 1. Tabel Users
        cursor.execute("""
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
        """)

        # 2. Tabel Kategori Latihan
        cursor.execute("""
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
        """)

        # 3. Tabel Gerakan Latihan (Exercises)
        cursor.execute("""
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
        """)

        # 4. Tabel Riwayat Latihan (Workout Logs)
        cursor.execute("""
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
        """)

        # Seed Kategori Latihan jika masih kosong
        cursor.execute("SELECT COUNT(*) FROM `workout_categories`;")
        (cat_count,) = cursor.fetchone()
        if cat_count == 0:
            categories_data = [
                ('full_body', 'Latihan Seluruh Tubuh', 'Membentuk otot dan meningkatkan stamina tubuh secara menyeluruh tanpa alat.', 'Pemula', 12, 130, '#3B82F6'),
                ('abs', 'Latihan Perut (Sixpack)', 'Fokus mengencangkan otot perut atas, bawah, dan samping.', 'Menengah', 10, 110, '#EF4444'),
                ('chest_arms', 'Latihan Dada & Lengan', 'Memperkuat otot dada, bahu, bisep, dan trisep di rumah.', 'Menengah', 12, 125, '#F59E0B'),
                ('legs', 'Latihan Kaki & Pinggul', 'Melatih kekuatan otot paha, betis, dan pinggul agar lebih kencang.', 'Pemula', 10, 115, '#10B981'),
                ('lose_fat', 'Pembakaran Lemak Cepat', 'Latihan kardio intensitas tinggi (HIIT) untuk membakar lemak maksimal.', 'Lanjutan', 15, 190, '#8B5CF6')
            ]
            cursor.executemany("""
                INSERT INTO `workout_categories` (`code`, `name`, `description`, `difficulty`, `duration_minutes`, `estimated_calories`, `accent_color`)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, categories_data)

            # Ambil ID kategori yang baru saja dibuat
            cursor.execute("SELECT id, code FROM `workout_categories`;")
            cat_map = {code: cid for cid, code in cursor.fetchall()}

            exercises_data = [
                # Full Body
                (cat_map['full_body'], 'Jumping Jacks', 'Seluruh Tubuh & Kardio', 30, 10.5, 'jumping_jacks', 'Berdiri tegak, lompat sambil membuka kaki dan mengangkat kedua tangan ke atas kepala.'),
                (cat_map['full_body'], 'Push Up Standar', 'Dada, Bahu & Trisep', 30, 8.5, 'push_up', 'Posisi tengkurap bertumpu pada tangan dan ujung kaki, turunkan dada lalu dorong ke atas.'),
                (cat_map['full_body'], 'Squat Dasar', 'Paha & Pinggul', 30, 8.0, 'squat', 'Buka kaki selebar bahu, turunkan pinggul seperti akan duduk, lalu berdiri kembali.'),
                (cat_map['full_body'], 'Plank Tahan', 'Otot Inti & Perut', 30, 6.0, 'plank', 'Tahan tubuh lurus bertumpu pada siku dan ujung kaki selama durasi penuh.'),

                # Abs
                (cat_map['abs'], 'Abdominal Crunches', 'Perut Bagian Atas', 30, 7.5, 'crunches', 'Berbaring telentang dengan lutut ditekuk, angkat bahu ke arah lutut perlahan.'),
                (cat_map['abs'], 'Sit Up Penuh', 'Otot Perut Menyeluruh', 30, 8.5, 'sit_up', 'Berbaring telentang, angkat seluruh tubuh bagian atas hingga posisi duduk.'),
                (cat_map['abs'], 'Mountain Climber', 'Perut & Kardio', 30, 11.0, 'mountain_climber', 'Posisi plank tangan, tarik lutut kanan dan kiri ke arah dada secara bergantian dan cepat.'),
                (cat_map['abs'], 'Plank Tahan', 'Otot Inti & Pinggang', 30, 6.5, 'plank', 'Jaga punggung tetap lurus, kencangkan otot perut selama menahan posisi.'),

                # Chest & Arms
                (cat_map['chest_arms'], 'Push Up Standar', 'Otot Dada & Trisep', 30, 8.5, 'push_up', 'Jaga siku sedikit merapat ke tubuh saat menurunkan badan.'),
                (cat_map['chest_arms'], 'Incline Push Up', 'Dada Bawah & Bahu', 30, 7.5, 'push_up', 'Letakkan tangan di permukaan lebih tinggi (seperti tepi sofa/kursi) untuk variasi ringan.'),
                (cat_map['chest_arms'], 'Jumping Jacks', 'Pemanasan Bahu & Lengan', 30, 10.0, 'jumping_jacks', 'Gerakkan lengan secara penuh dari samping paha hingga tepuk tangan di atas kepala.'),

                # Legs
                (cat_map['legs'], 'Squat Dasar', 'Paha Depan & Bokong', 30, 8.5, 'squat', 'Pastikan lutut tidak melewati ujung jari kaki saat menurunkan pinggul.'),
                (cat_map['legs'], 'Forward Lunges', 'Paha & Keseimbangan', 30, 9.0, 'lunge', 'Langkahkan satu kaki ke depan dan tekuk kedua lutut membentuk sudut 90 derajat.'),
                (cat_map['legs'], 'High Knees', 'Betis & Kardio', 30, 11.5, 'high_knees', 'Lari di tempat sambil mengangkat lutut setinggi pinggul secara bergantian.'),

                # Lose Fat
                (cat_map['lose_fat'], 'High Knees Cepat', 'Kardio & Kaki', 30, 12.0, 'high_knees', 'Angkat lutut setinggi mungkin dengan tempo cepat untuk memicu detak jantung.'),
                (cat_map['lose_fat'], 'Burpees', 'Seluruh Tubuh (HIIT)', 30, 14.0, 'burpees', 'Dari berdiri, turun ke posisi push up, kembali jongkok, lalu lompat ke atas.'),
                (cat_map['lose_fat'], 'Mountain Climber', 'Perut & Pembakaran Lemak', 30, 11.5, 'mountain_climber', 'Pertahankan ritme cepat seperti berlari dalam posisi plank.'),
                (cat_map['lose_fat'], 'Jumping Jacks', 'Kardio Penutup', 30, 10.5, 'jumping_jacks', 'Lompat dengan ritme stabil hingga waktu habis.')
            ]
            cursor.executemany("""
                INSERT INTO `exercises` (`category_id`, `name`, `muscle_group`, `duration_sec`, `calories_per_min`, `animation_type`, `instructions`)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, exercises_data)

        conn.commit()
        cursor.close()
        conn.close()
        return True
    except Error as e:
        print(f"[Error Inisialisasi Database]: {e}")
        return False

"""
Modul Workout Repository (Kategori, Gerakan, & Riwayat Latihan ke MySQL)
"""

from datetime import date
from typing import List, Optional, Dict
from models.workout import WorkoutCategory, Exercise, WorkoutLog
from .base_repository import BaseRepository


class WorkoutRepository(BaseRepository):
    """Mengelola data program latihan, gerakan, dan catatan progres pengguna."""

    def get_all(self) -> List[WorkoutCategory]:
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM workout_categories ORDER BY id ASC")
        rows = cursor.fetchall()
        cursor.close()
        return [
            WorkoutCategory(
                code=r["code"],
                name=r["name"],
                description=r["description"],
                difficulty=r["difficulty"],
                duration_minutes=r["duration_minutes"],
                estimated_calories=r["estimated_calories"],
                accent_color=r["accent_color"],
                id=r["id"]
            )
            for r in rows
        ]

    def get_by_id(self, entity_id: int) -> Optional[WorkoutCategory]:
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM workout_categories WHERE id = %s", (entity_id,))
        r = cursor.fetchone()
        cursor.close()
        if not r:
            return None
        return WorkoutCategory(
            code=r["code"],
            name=r["name"],
            description=r["description"],
            difficulty=r["difficulty"],
            duration_minutes=r["duration_minutes"],
            estimated_calories=r["estimated_calories"],
            accent_color=r["accent_color"],
            id=r["id"]
        )

    def get_exercises_by_category(self, category_id: int) -> List[Exercise]:
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM exercises WHERE category_id = %s ORDER BY id ASC", (category_id,))
        rows = cursor.fetchall()
        cursor.close()
        return [
            Exercise(
                category_id=r["category_id"],
                name=r["name"],
                muscle_group=r["muscle_group"],
                duration_sec=r["duration_sec"],
                calories_per_min=float(r["calories_per_min"]),
                animation_type=r["animation_type"],
                instructions=r["instructions"],
                id=r["id"]
            )
            for r in rows
        ]

    def save_log(self, log: WorkoutLog) -> bool:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO workout_logs (user_id, category_id, workout_date, duration_seconds, calories_burned, exercises_completed)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (log.user_id, log.category_id, log.workout_date, log.duration_seconds,
                  log.calories_burned, log.exercises_completed))
            conn.commit()
            log.id = cursor.lastrowid
            return True
        finally:
            cursor.close()

    def get_today_stats(self, user_id: int) -> Dict[str, float]:
        """Mengambil statistik latihan hari ini (Selesai, Kalori, Waktu)."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                IFNULL(SUM(exercises_completed), 0),
                IFNULL(SUM(calories_burned), 0),
                IFNULL(SUM(duration_seconds), 0)
            FROM workout_logs
            WHERE user_id = %s AND workout_date = %s
        """, (user_id, date.today()))
        exercises_done, calories, seconds = cursor.fetchone()
        cursor.close()
        return {
            "exercises_completed": int(exercises_done or 0),
            "calories_burned": float(calories or 0.0),
            "duration_seconds": int(seconds or 0)
        }

    def get_total_stats(self, user_id: int) -> Dict[str, float]:
        """Mengambil statistik keseluruhan pengguna."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                COUNT(*),
                IFNULL(SUM(exercises_completed), 0),
                IFNULL(SUM(calories_burned), 0),
                IFNULL(SUM(duration_seconds), 0)
            FROM workout_logs
            WHERE user_id = %s
        """, (user_id,))
        sessions, exercises_done, calories, seconds = cursor.fetchone()
        cursor.close()
        return {
            "total_sessions": int(sessions or 0),
            "exercises_completed": int(exercises_done or 0),
            "calories_burned": float(calories or 0.0),
            "duration_seconds": int(seconds or 0)
        }

    def get_user_logs(self, user_id: int, limit: int = 20) -> List[WorkoutLog]:
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT l.*, c.name AS category_name
            FROM workout_logs l
            JOIN workout_categories c ON l.category_id = c.id
            WHERE l.user_id = %s
            ORDER BY l.id DESC
            LIMIT %s
        """, (user_id, limit))
        rows = cursor.fetchall()
        cursor.close()
        return [
            WorkoutLog(
                user_id=r["user_id"],
                category_id=r["category_id"],
                duration_seconds=r["duration_seconds"],
                calories_burned=float(r["calories_burned"]),
                exercises_completed=r["exercises_completed"],
                workout_date=r["workout_date"],
                category_name=r["category_name"],
                id=r["id"]
            )
            for r in rows
        ]

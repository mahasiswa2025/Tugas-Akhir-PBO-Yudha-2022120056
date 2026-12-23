"""
Modul User Repository (Autentikasi & Manajemen Profil Pengguna ke MySQL)
"""

from typing import List, Optional
from models.user import User
from .base_repository import BaseRepository


class UserRepository(BaseRepository):
    """Mengelola registrasi, login, dan pembaruan profil pengguna di MySQL."""

    def get_all(self) -> List[User]:
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users ORDER BY id DESC")
        rows = cursor.fetchall()
        cursor.close()
        return [self._row_to_user(r) for r in rows]

    def get_by_id(self, entity_id: int) -> Optional[User]:
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE id = %s", (entity_id,))
        row = cursor.fetchone()
        cursor.close()
        return self._row_to_user(row) if row else None

    def get_by_username(self, username: str) -> Optional[User]:
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username = %s", (username.strip().lower(),))
        row = cursor.fetchone()
        cursor.close()
        return self._row_to_user(row) if row else None

    def authenticate(self, username: str, raw_password: str) -> Optional[User]:
        """Memverifikasi username dan password."""
        user = self.get_by_username(username)
        if not user:
            return None
        hashed = User.hash_password(raw_password)
        if user.password_hash == hashed:
            return user
        return None

    def register(self, user: User) -> User:
        """Mendaftarkan pengguna baru ke MySQL."""
        if self.get_by_username(user.username):
            raise ValueError(f"Username '{user.username}' sudah terdaftar. Gunakan username lain.")

        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO users (username, password_hash, full_name, age, weight_kg, height_cm, gender, goal)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (user.username, user.password_hash, user.full_name, user.age,
                  user.weight_kg, user.height_cm, user.gender, user.goal))
            conn.commit()
            user.id = cursor.lastrowid
            return user
        finally:
            cursor.close()

    def update_profile(self, user: User) -> bool:
        """Memperbarui data fisik dan target pengguna."""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE users
                SET full_name = %s, age = %s, weight_kg = %s, height_cm = %s, gender = %s, goal = %s
                WHERE id = %s
            """, (user.full_name, user.age, user.weight_kg, user.height_cm, user.gender, user.goal, user.id))
            conn.commit()
            return cursor.rowcount > 0
        finally:
            cursor.close()

    @staticmethod
    def _row_to_user(row: dict) -> User:
        return User(
            username=row["username"],
            password_hash=row["password_hash"],
            full_name=row["full_name"],
            age=row["age"],
            weight_kg=float(row["weight_kg"]),
            height_cm=float(row["height_cm"]),
            gender=row["gender"],
            goal=row["goal"],
            id=row["id"]
        )

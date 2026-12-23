"""
Modul Model Latihan (WorkoutCategory, Exercise, WorkoutLog)
"""

from datetime import date
from .base import BaseModel


class WorkoutCategory(BaseModel):
    """Merepresentasikan program/kategori latihan (misal: Latihan Perut, Seluruh Tubuh)."""

    def __init__(self, code: str, name: str, description: str, difficulty: str,
                 duration_minutes: int, estimated_calories: int, accent_color: str = "#3B82F6", id=None):
        super().__init__(id=id)
        self._code = code
        self._name = name
        self._description = description
        self._difficulty = difficulty
        self._duration_minutes = int(duration_minutes)
        self._estimated_calories = int(estimated_calories)
        self._accent_color = accent_color

    @property
    def code(self) -> str:
        return self._code

    @property
    def name(self) -> str:
        return self._name

    @property
    def description(self) -> str:
        return self._description

    @property
    def difficulty(self) -> str:
        return self._difficulty

    @property
    def duration_minutes(self) -> int:
        return self._duration_minutes

    @property
    def estimated_calories(self) -> int:
        return self._estimated_calories

    @property
    def accent_color(self) -> str:
        return self._accent_color

    def get_summary(self) -> str:
        return f"{self.name} ({self.difficulty} • {self.duration_minutes} Menit)"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "code": self.code,
            "name": self.name,
            "description": self.description,
            "difficulty": self.difficulty,
            "duration_minutes": self.duration_minutes,
            "estimated_calories": self.estimated_calories,
            "accent_color": self.accent_color
        }


class Exercise(BaseModel):
    """Merepresentasikan satu gerakan latihan beserta durasi dan animasinya."""

    def __init__(self, category_id: int, name: str, muscle_group: str,
                 duration_sec: int, calories_per_min: float, animation_type: str,
                 instructions: str = "", id=None):
        super().__init__(id=id)
        self._category_id = category_id
        self._name = name
        self._muscle_group = muscle_group
        self._duration_sec = int(duration_sec)
        self._calories_per_min = float(calories_per_min)
        self._animation_type = animation_type
        self._instructions = instructions

    @property
    def category_id(self) -> int:
        return self._category_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def muscle_group(self) -> str:
        return self._muscle_group

    @property
    def duration_sec(self) -> int:
        return self._duration_sec

    @property
    def calories_per_min(self) -> float:
        return self._calories_per_min

    @property
    def animation_type(self) -> str:
        return self._animation_type

    @property
    def instructions(self) -> str:
        return self._instructions

    def estimate_calories(self, seconds_done: int = None) -> float:
        secs = seconds_done if seconds_done is not None else self._duration_sec
        return round((secs / 60.0) * self._calories_per_min, 2)

    def get_summary(self) -> str:
        return f"{self.name} ({self.duration_sec} dtk)"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "category_id": self.category_id,
            "name": self.name,
            "muscle_group": self.muscle_group,
            "duration_sec": self.duration_sec,
            "calories_per_min": self.calories_per_min,
            "animation_type": self.animation_type,
            "instructions": self.instructions
        }


class WorkoutLog(BaseModel):
    """Merepresentasikan catatan riwayat latihan yang telah diselesaikan pengguna."""

    def __init__(self, user_id: int, category_id: int, duration_seconds: int,
                 calories_burned: float, exercises_completed: int,
                 workout_date=None, category_name: str = "", id=None):
        super().__init__(id=id)
        self._user_id = user_id
        self._category_id = category_id
        self._duration_seconds = int(duration_seconds)
        self._calories_burned = float(calories_burned)
        self._exercises_completed = int(exercises_completed)
        self._workout_date = workout_date or date.today()
        self._category_name = category_name

    @property
    def user_id(self) -> int:
        return self._user_id

    @property
    def category_id(self) -> int:
        return self._category_id

    @property
    def duration_seconds(self) -> int:
        return self._duration_seconds

    @property
    def calories_burned(self) -> float:
        return self._calories_burned

    @property
    def exercises_completed(self) -> int:
        return self._exercises_completed

    @property
    def workout_date(self):
        return self._workout_date

    @property
    def category_name(self) -> str:
        return self._category_name

    def get_summary(self) -> str:
        return f"{self.category_name} - {self.calories_burned:.1f} kkal ({self.workout_date})"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "category_id": self.category_id,
            "workout_date": str(self.workout_date),
            "duration_seconds": self.duration_seconds,
            "calories_burned": self.calories_burned,
            "exercises_completed": self.exercises_completed
        }

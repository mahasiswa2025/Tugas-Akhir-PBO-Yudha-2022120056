"""
Modul Person & User (PBO - Inheritance, Encapsulation, Polymorphism)
"""

import hashlib
from .base import BaseModel


class Person(BaseModel):
    """Parent Class yang merepresentasikan identitas dasar seseorang."""

    def __init__(self, full_name: str, age: int, gender: str = "Laki-laki", id=None):
        super().__init__(id=id)
        self._full_name = ""
        self._age = 18
        self._gender = "Laki-laki"

        self.full_name = full_name
        self.age = age
        self.gender = gender

    @property
    def full_name(self) -> str:
        return self._full_name

    @full_name.setter
    def full_name(self, value: str):
        if not value or not value.strip():
            raise ValueError("Nama lengkap tidak boleh kosong.")
        self._full_name = value.strip()

    @property
    def age(self) -> int:
        return self._age

    @age.setter
    def age(self, value: int):
        val = int(value)
        if val < 10 or val > 100:
            raise ValueError("Umur harus berada di antara 10 hingga 100 tahun.")
        self._age = val

    @property
    def gender(self) -> str:
        return self._gender

    @gender.setter
    def gender(self, value: str):
        if value not in ("Laki-laki", "Perempuan"):
            raise ValueError("Jenis kelamin harus 'Laki-laki' atau 'Perempuan'.")
        self._gender = value

    def get_role(self) -> str:
        return "Individu"

    def get_summary(self) -> str:
        return f"{self.full_name} ({self.age} tahun)"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "full_name": self.full_name,
            "age": self.age,
            "gender": self.gender
        }


class User(Person):
    """
    Child Class dari Person untuk Pengguna Aplikasi Home Workout.
    Menyimpan data fisik (berat, tinggi) serta kalkulasi BMI & kebutuhan kalori.
    """

    def __init__(self, username: str, password_hash: str, full_name: str,
                 age: int, weight_kg: float, height_cm: float,
                 gender: str = "Laki-laki", goal: str = "Menjaga Kebugaran", id=None):
        super().__init__(full_name=full_name, age=age, gender=gender, id=id)
        self._username = ""
        self._password_hash = password_hash
        self._weight_kg = 60.0
        self._height_cm = 170.0
        self._goal = goal

        self.username = username
        self.weight_kg = weight_kg
        self.height_cm = height_cm

    @property
    def username(self) -> str:
        return self._username

    @username.setter
    def username(self, value: str):
        clean = value.strip().lower()
        if len(clean) < 3:
            raise ValueError("Username minimal 3 karakter.")
        if " " in clean:
            raise ValueError("Username tidak boleh mengandung spasi.")
        self._username = clean

    @property
    def password_hash(self) -> str:
        return self._password_hash

    @property
    def weight_kg(self) -> float:
        return self._weight_kg

    @weight_kg.setter
    def weight_kg(self, value: float):
        val = float(value)
        if val < 25 or val > 300:
            raise ValueError("Berat badan harus antara 25 kg hingga 300 kg.")
        self._weight_kg = round(val, 2)

    @property
    def height_cm(self) -> float:
        return self._height_cm

    @height_cm.setter
    def height_cm(self, value: float):
        val = float(value)
        if val < 100 or val > 250:
            raise ValueError("Tinggi badan harus antara 100 cm hingga 250 cm.")
        self._height_cm = round(val, 2)

    @property
    def goal(self) -> str:
        return self._goal

    @goal.setter
    def goal(self, value: str):
        self._goal = value.strip() if value else "Menjaga Kebugaran"

    @staticmethod
    def hash_password(raw_password: str) -> str:
        if not raw_password or len(raw_password) < 4:
            raise ValueError("Kata sandi minimal 4 karakter.")
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()

    def calculate_bmi(self) -> float:
        """Menghitung Indeks Massa Tubuh (BMI)."""
        height_m = self._height_cm / 100.0
        return round(self._weight_kg / (height_m ** 2), 1)

    def get_bmi_category(self) -> tuple:
        """Mengembalikan kategori BMI dan warna indikatornya."""
        bmi = self.calculate_bmi()
        if bmi < 18.5:
            return ("Berat Badan Kurang", "#38BDF8")
        elif bmi < 25.0:
            return ("Normal / Ideal", "#10B981")
        elif bmi < 30.0:
            return ("Kelebihan Berat Badan", "#F59E0B")
        else:
            return ("Obesitas", "#EF4444")

    def calculate_daily_bmr(self) -> int:
        """Menghitung kebutuhan kalori basal (Mifflin-St Jeor Equation)."""
        if self._gender == "Laki-laki":
            bmr = (10 * self._weight_kg) + (6.25 * self._height_cm) - (5 * self._age) + 5
        else:
            bmr = (10 * self._weight_kg) + (6.25 * self._height_cm) - (5 * self._age) - 161
        return int(round(bmr))

    # Polymorphism: Override
    def get_role(self) -> str:
        return "Anggota Latihan Rumahan"

    def get_summary(self) -> str:
        return f"@{self.username} - {self.full_name} (BMI: {self.calculate_bmi()})"

    def to_dict(self) -> dict:
        data = super().to_dict()
        data.update({
            "username": self.username,
            "weight_kg": self.weight_kg,
            "height_cm": self.height_cm,
            "goal": self.goal,
            "bmi": self.calculate_bmi()
        })
        return data

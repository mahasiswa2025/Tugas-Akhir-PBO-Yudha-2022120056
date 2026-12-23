"""
Unit Test untuk Menguji Prinsip PBO pada Model Home Workout
"""

import unittest
from models.user import Person, User
from models.workout import Exercise


class TestHomeWorkoutModels(unittest.TestCase):

    def test_inheritance_and_polymorphism_user(self):
        pw_hash = User.hash_password("rahasia123")
        user = User(
            username="budi_fit",
            password_hash=pw_hash,
            full_name="Budi Santoso",
            age=22,
            weight_kg=70.0,
            height_cm=175.0,
            gender="Laki-laki"
        )
        self.assertIsInstance(user, Person)
        self.assertEqual(user.get_role(), "Anggota Latihan Rumahan")
        self.assertEqual(user.calculate_bmi(), 22.9)
        self.assertEqual(user.get_bmi_category()[0], "Normal / Ideal")

    def test_encapsulation_validation(self):
        pw_hash = User.hash_password("1234")
        with self.assertRaises(ValueError):
            User("ab", pw_hash, "Budi", 22, 70, 175)  # Username < 3 char
        with self.assertRaises(ValueError):
            User("budi", pw_hash, "Budi", 5, 70, 175)  # Umur < 10
        with self.assertRaises(ValueError):
            User("budi", pw_hash, "Budi", 22, 10, 175)  # Berat < 25 kg

    def test_exercise_calorie_estimation(self):
        ex = Exercise(1, "Burpees", "Seluruh Tubuh", 30, 14.0, "burpees")
        self.assertEqual(ex.estimate_calories(30), 7.0)


if __name__ == "__main__":
    unittest.main()

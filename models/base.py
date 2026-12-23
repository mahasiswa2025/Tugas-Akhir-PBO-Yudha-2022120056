"""
Modul Abstraksi Model Dasar (PBO - Abstraction & Encapsulation)
"""

from abc import ABC, abstractmethod


class BaseModel(ABC):
    """Kelas Abstrak Dasar untuk seluruh entitas dalam sistem."""

    def __init__(self, id=None):
        self._id = id

    @property
    def id(self):
        return self._id

    @id.setter
    def id(self, value):
        if value is not None and not isinstance(value, int):
            raise ValueError("ID harus bertipe integer.")
        self._id = value

    @abstractmethod
    def to_dict(self) -> dict:
        """Mengubah objek menjadi dictionary."""
        pass

    @abstractmethod
    def get_summary(self) -> str:
        """Mengembalikan ringkasan identitas entitas."""
        pass

    def __str__(self):
        return f"[{self.__class__.__name__}] {self.get_summary()}"

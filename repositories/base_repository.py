"""
Modul Interface Base Repository (PBO - Data Access Layer Abstraction)
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from config.database import DatabaseConnection


class BaseRepository(ABC):
    """Kelas Abstrak Repository untuk kontrak operasi CRUD."""

    def __init__(self):
        self._db = DatabaseConnection()

    def get_connection(self):
        return self._db.get_connection()

    @abstractmethod
    def get_all(self) -> List:
        pass

    @abstractmethod
    def get_by_id(self, entity_id: int) -> Optional[object]:
        pass

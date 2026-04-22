from abc import ABC, abstractmethod
from typing import List, Optional
from app.modules.estados.domain.entities import Estado

class IEstadoRepository(ABC):
    @abstractmethod
    async def get_by_id(self, estado_id: int) -> Optional[Estado]:
        pass

    @abstractmethod
    async def get_by_sigla(self, sigla: str) -> Optional[Estado]:
        pass

    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Estado]:
        pass

    @abstractmethod
    async def create(self, estado: Estado) -> Estado:
        pass

    @abstractmethod
    async def update(self, estado_id: int, estado: Estado) -> Estado:
        pass

    @abstractmethod
    async def delete(self, estado_id: int) -> None:
        pass


from abc import ABC, abstractmethod
from typing import List, Optional
from app.modules.municipios.domain.entities import Municipio


class IEstadoValidator(ABC):
    """Contrato para validação de existência de um estado."""

    @abstractmethod
    async def exists(self, estado_id: int) -> bool:
        pass


class IMunicipioRepository(ABC):
    @abstractmethod
    async def get_by_id(self, municipio_id: int) -> Optional[Municipio]:
        pass

    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Municipio]:
        pass

    @abstractmethod
    async def get_by_estado_id(self, estado_id: int) -> List[Municipio]:
        pass

    @abstractmethod
    async def create(self, municipio: Municipio) -> Municipio:
        pass

    @abstractmethod
    async def update(self, municipio_id: int, municipio: Municipio) -> Municipio:
        pass

    @abstractmethod
    async def delete(self, municipio_id: int) -> None:
        pass


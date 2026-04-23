"""
Adapters do módulo municipios.

Implementações concretas de interfaces da camada de aplicação
que dependem de serviços externos a este módulo.
"""

from app.modules.estados.infrastructure.repositories import EstadoRepository
from app.modules.municipios.application.interfaces import IEstadoValidator


class EstadoValidatorAdapter(IEstadoValidator):
    """Implementação de IEstadoValidator que consulta
    o repositório de estados para verificar existência."""

    def __init__(self, estado_repo: EstadoRepository):
        self.estado_repo = estado_repo

    async def exists(self, estado_id: int) -> bool:
        estado = await self.estado_repo.get_by_id(estado_id)
        return estado is not None

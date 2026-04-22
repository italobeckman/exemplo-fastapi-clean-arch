from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.estados.domain.entities import Estado
from app.modules.estados.application.interfaces import IEstadoRepository
from app.modules.estados.infrastructure.models import EstadoModel

class EstadoRepository(IEstadoRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_entity(self, model: EstadoModel) -> Estado:
        return Estado(id=model.id, nome=model.nome, sigla=model.sigla)

    def _to_model(self, entity: Estado) -> EstadoModel:
        return EstadoModel(id=entity.id, nome=entity.nome, sigla=entity.sigla)

    async def get_by_id(self, estado_id: int) -> Optional[Estado]:
        stmt = select(EstadoModel).where(EstadoModel.id == estado_id)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()
        if model:
            return self._to_entity(model)
        return None

    async def get_by_sigla(self, sigla: str) -> Optional[Estado]:
        stmt = select(EstadoModel).where(EstadoModel.sigla == sigla)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()
        if model:
            return self._to_entity(model)
        return None

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Estado]:
        stmt = select(EstadoModel).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        models = result.scalars().all()
        return [self._to_entity(m) for m in models]

    async def create(self, estado: Estado) -> Estado:
        model = EstadoModel(nome=estado.nome, sigla=estado.sigla)
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_entity(model)

    async def update(self, estado_id: int, estado: Estado) -> Estado:
        stmt = select(EstadoModel).where(EstadoModel.id == estado_id)
        result = await self.session.execute(stmt)
        model = result.scalar_one()
        model.nome = estado.nome
        model.sigla = estado.sigla
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_entity(model)

    async def delete(self, estado_id: int) -> None:
        stmt = select(EstadoModel).where(EstadoModel.id == estado_id)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()
        if model:
            await self.session.delete(model)
            await self.session.commit()

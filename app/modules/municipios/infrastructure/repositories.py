from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.municipios.domain.entities import Municipio
from app.modules.municipios.application.interfaces import IMunicipioRepository
from app.modules.municipios.infrastructure.models import MunicipioModel

class MunicipioRepository(IMunicipioRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_entity(self, model: MunicipioModel) -> Municipio:
        return Municipio(id=model.id, nome=model.nome, estado_id=model.estado_id)

    async def get_by_id(self, municipio_id: int) -> Optional[Municipio]:
        stmt = select(MunicipioModel).where(MunicipioModel.id == municipio_id)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()
        if model:
            return self._to_entity(model)
        return None

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Municipio]:
        stmt = select(MunicipioModel).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        models = result.scalars().all()
        return [self._to_entity(m) for m in models]

    async def get_by_estado_id(self, estado_id: int) -> List[Municipio]:
        stmt = select(MunicipioModel).where(MunicipioModel.estado_id == estado_id)
        result = await self.session.execute(stmt)
        models = result.scalars().all()
        return [self._to_entity(m) for m in models]

    async def create(self, municipio: Municipio) -> Municipio:
        model = MunicipioModel(nome=municipio.nome, estado_id=municipio.estado_id)
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_entity(model)

    async def update(self, municipio_id: int, municipio: Municipio) -> Municipio:
        stmt = select(MunicipioModel).where(MunicipioModel.id == municipio_id)
        result = await self.session.execute(stmt)
        model = result.scalar_one()
        model.nome = municipio.nome
        model.estado_id = municipio.estado_id
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_entity(model)

    async def delete(self, municipio_id: int) -> None:
        stmt = select(MunicipioModel).where(MunicipioModel.id == municipio_id)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()
        if model:
            await self.session.delete(model)
            await self.session.commit()

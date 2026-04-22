from typing import List
from app.modules.municipios.domain.entities import Municipio
from app.modules.municipios.domain.exceptions import MunicipioNaoEncontradoError
from app.modules.municipios.application.interfaces import IMunicipioRepository
from app.modules.municipios.application.dtos import CreateMunicipioDTO, MunicipioDTO, UpdateMunicipioDTO
from app.modules.estados.application.interfaces import IEstadoRepository
from app.modules.estados.domain.exceptions import EstadoNaoEncontradoError

class CriarMunicipioUseCase:
    def __init__(self, municipio_repo: IMunicipioRepository, estado_repo: IEstadoRepository):
        self.municipio_repo = municipio_repo
        self.estado_repo = estado_repo

    async def execute(self, dto: CreateMunicipioDTO) -> MunicipioDTO:
        # Regra: Só pode criar município se o estado existir
        estado = await self.estado_repo.get_by_id(dto.estado_id)
        if not estado:
            raise EstadoNaoEncontradoError(dto.estado_id)

        novo_municipio = Municipio(nome=dto.nome, estado_id=dto.estado_id)
        municipio_criado = await self.municipio_repo.create(novo_municipio)
        
        return MunicipioDTO(id=municipio_criado.id, nome=municipio_criado.nome, estado_id=municipio_criado.estado_id)

class ListarMunicipiosUseCase:
    def __init__(self, repository: IMunicipioRepository):
        self.repository = repository

    async def execute(self, skip: int = 0, limit: int = 100) -> List[MunicipioDTO]:
        municipios = await self.repository.get_all(skip=skip, limit=limit)
        return [MunicipioDTO(id=m.id, nome=m.nome, estado_id=m.estado_id) for m in municipios]

class ObterMunicipioUseCase:
    def __init__(self, repository: IMunicipioRepository):
        self.repository = repository

    async def execute(self, municipio_id: int) -> MunicipioDTO:
        municipio = await self.repository.get_by_id(municipio_id)
        if not municipio:
            raise MunicipioNaoEncontradoError(municipio_id)
        return MunicipioDTO(id=municipio.id, nome=municipio.nome, estado_id=municipio.estado_id)

class ListarMunicipiosPorEstadoUseCase:
    def __init__(self, municipio_repo: IMunicipioRepository, estado_repo: IEstadoRepository):
        self.municipio_repo = municipio_repo
        self.estado_repo = estado_repo

    async def execute(self, estado_id: int) -> List[MunicipioDTO]:
        estado = await self.estado_repo.get_by_id(estado_id)
        if not estado:
            raise EstadoNaoEncontradoError(estado_id)
        
        municipios = await self.municipio_repo.get_by_estado_id(estado_id)
        return [MunicipioDTO(id=m.id, nome=m.nome, estado_id=m.estado_id) for m in municipios]

class AtualizarMunicipioUseCase:
    def __init__(self, municipio_repo: IMunicipioRepository, estado_repo: IEstadoRepository):
        self.municipio_repo = municipio_repo
        self.estado_repo = estado_repo

    async def execute(self, municipio_id: int, dto: UpdateMunicipioDTO) -> MunicipioDTO:
        municipio = await self.municipio_repo.get_by_id(municipio_id)
        if not municipio:
            raise MunicipioNaoEncontradoError(municipio_id)

        if dto.estado_id != municipio.estado_id:
            estado = await self.estado_repo.get_by_id(dto.estado_id)
            if not estado:
                raise EstadoNaoEncontradoError(dto.estado_id)

        municipio.nome = dto.nome
        municipio.estado_id = dto.estado_id

        municipio_atualizado = await self.municipio_repo.update(municipio_id, municipio)
        return MunicipioDTO(id=municipio_atualizado.id, nome=municipio_atualizado.nome, estado_id=municipio_atualizado.estado_id)

class DeletarMunicipioUseCase:
    def __init__(self, repository: IMunicipioRepository):
        self.repository = repository

    async def execute(self, municipio_id: int) -> None:
        municipio = await self.repository.get_by_id(municipio_id)
        if not municipio:
            raise MunicipioNaoEncontradoError(municipio_id)
        await self.repository.delete(municipio_id)

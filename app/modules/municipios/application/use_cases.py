from typing import List
from app.modules.municipios.domain.entities import Municipio
from app.modules.municipios.domain.exceptions import MunicipioNaoEncontradoError, EstadoInvalidoError
from app.modules.municipios.application.interfaces import IMunicipioRepository, IEstadoValidator
from app.modules.municipios.application.dtos import CreateMunicipioDTO, MunicipioDTO, UpdateMunicipioDTO

class CriarMunicipioUseCase:
    def __init__(self, municipio_repo: IMunicipioRepository, estado_validator: IEstadoValidator):
        self.municipio_repo = municipio_repo
        self.estado_validator = estado_validator

    async def execute(self, dto: CreateMunicipioDTO) -> MunicipioDTO:
        # Regra: Só pode criar município se o estado existir
        if not await self.estado_validator.exists(dto.estado_id):
            raise EstadoInvalidoError(dto.estado_id)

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
    def __init__(self, municipio_repo: IMunicipioRepository, estado_validator: IEstadoValidator):
        self.municipio_repo = municipio_repo
        self.estado_validator = estado_validator

    async def execute(self, estado_id: int) -> List[MunicipioDTO]:
        if not await self.estado_validator.exists(estado_id):
            raise EstadoInvalidoError(estado_id)
        
        municipios = await self.municipio_repo.get_by_estado_id(estado_id)
        return [MunicipioDTO(id=m.id, nome=m.nome, estado_id=m.estado_id) for m in municipios]

class AtualizarMunicipioUseCase:
    def __init__(self, municipio_repo: IMunicipioRepository, estado_validator: IEstadoValidator):
        self.municipio_repo = municipio_repo
        self.estado_validator = estado_validator

    async def execute(self, municipio_id: int, dto: UpdateMunicipioDTO) -> MunicipioDTO:
        municipio = await self.municipio_repo.get_by_id(municipio_id)
        if not municipio:
            raise MunicipioNaoEncontradoError(municipio_id)

        if dto.estado_id != municipio.estado_id:
            if not await self.estado_validator.exists(dto.estado_id):
                raise EstadoInvalidoError(dto.estado_id)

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

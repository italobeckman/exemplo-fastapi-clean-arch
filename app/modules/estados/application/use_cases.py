from typing import List
from app.modules.estados.domain.entities import Estado
from app.modules.estados.domain.exceptions import EstadoNaoEncontradoError, EstadoJaExisteError
from app.modules.estados.application.interfaces import IEstadoRepository
from app.modules.estados.application.dtos import CreateEstadoDTO, EstadoDTO, UpdateEstadoDTO

class CriarEstadoUseCase:
    def __init__(self, repository: IEstadoRepository):
        self.repository = repository

    async def execute(self, dto: CreateEstadoDTO) -> EstadoDTO:
        # Regra de negócio: Sigla deve ser única
        estado_existente = await self.repository.get_by_sigla(dto.sigla.upper())
        if estado_existente:
            raise EstadoJaExisteError(dto.sigla.upper())

        novo_estado = Estado(nome=dto.nome, sigla=dto.sigla.upper())
        estado_criado = await self.repository.create(novo_estado)
        
        return EstadoDTO(id=estado_criado.id, nome=estado_criado.nome, sigla=estado_criado.sigla)

class ListarEstadosUseCase:
    def __init__(self, repository: IEstadoRepository):
        self.repository = repository

    async def execute(self, skip: int = 0, limit: int = 100) -> List[EstadoDTO]:
        estados = await self.repository.get_all(skip=skip, limit=limit)
        return [EstadoDTO(id=e.id, nome=e.nome, sigla=e.sigla) for e in estados]

class ObterEstadoUseCase:
    def __init__(self, repository: IEstadoRepository):
        self.repository = repository

    async def execute(self, estado_id: int) -> EstadoDTO:
        estado = await self.repository.get_by_id(estado_id)
        if not estado:
            raise EstadoNaoEncontradoError(estado_id)
        return EstadoDTO(id=estado.id, nome=estado.nome, sigla=estado.sigla)

class AtualizarEstadoUseCase:
    def __init__(self, repository: IEstadoRepository):
        self.repository = repository

    async def execute(self, estado_id: int, dto: UpdateEstadoDTO) -> EstadoDTO:
        estado = await self.repository.get_by_id(estado_id)
        if not estado:
            raise EstadoNaoEncontradoError(estado_id)

        # Se mudou a sigla, garantir que não existe outro com a mesma sigla
        if dto.sigla.upper() != estado.sigla:
            estado_existente = await self.repository.get_by_sigla(dto.sigla.upper())
            if estado_existente:
                raise EstadoJaExisteError(dto.sigla.upper())

        estado.nome = dto.nome
        estado.sigla = dto.sigla.upper()

        estado_atualizado = await self.repository.update(estado_id, estado)
        return EstadoDTO(id=estado_atualizado.id, nome=estado_atualizado.nome, sigla=estado_atualizado.sigla)

class DeletarEstadoUseCase:
    def __init__(self, repository: IEstadoRepository):
        self.repository = repository

    async def execute(self, estado_id: int) -> None:
        estado = await self.repository.get_by_id(estado_id)
        if not estado:
            raise EstadoNaoEncontradoError(estado_id)
        await self.repository.delete(estado_id)

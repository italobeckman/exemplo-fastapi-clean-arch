from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db_session
from app.modules.estados.presentation.schemas import EstadoResponse, EstadoCreateRequest, EstadoUpdateRequest
from app.modules.estados.infrastructure.repositories import EstadoRepository
from app.modules.estados.application.use_cases import (
    CriarEstadoUseCase,
    ListarEstadosUseCase,
    ObterEstadoUseCase,
    AtualizarEstadoUseCase,
    DeletarEstadoUseCase,
)
from app.modules.estados.application.dtos import CreateEstadoDTO, UpdateEstadoDTO

router = APIRouter(prefix="/estados", tags=["Estados"])

# Dependency Injection Builders
def get_estado_repository(session: AsyncSession = Depends(get_db_session)) -> EstadoRepository:
    return EstadoRepository(session)

def get_criar_estado_use_case(repo: EstadoRepository = Depends(get_estado_repository)) -> CriarEstadoUseCase:
    return CriarEstadoUseCase(repo)

def get_listar_estados_use_case(repo: EstadoRepository = Depends(get_estado_repository)) -> ListarEstadosUseCase:
    return ListarEstadosUseCase(repo)

def get_obter_estado_use_case(repo: EstadoRepository = Depends(get_estado_repository)) -> ObterEstadoUseCase:
    return ObterEstadoUseCase(repo)

def get_atualizar_estado_use_case(repo: EstadoRepository = Depends(get_estado_repository)) -> AtualizarEstadoUseCase:
    return AtualizarEstadoUseCase(repo)

def get_deletar_estado_use_case(repo: EstadoRepository = Depends(get_estado_repository)) -> DeletarEstadoUseCase:
    return DeletarEstadoUseCase(repo)


@router.post("/", response_model=EstadoResponse, status_code=status.HTTP_201_CREATED)
async def criar_estado(
    request: EstadoCreateRequest,
    use_case: CriarEstadoUseCase = Depends(get_criar_estado_use_case),
):
    dto = CreateEstadoDTO(nome=request.nome, sigla=request.sigla)
    result = await use_case.execute(dto)
    return result


@router.get("/", response_model=List[EstadoResponse])
async def listar_estados(
    skip: int = 0,
    limit: int = 100,
    use_case: ListarEstadosUseCase = Depends(get_listar_estados_use_case),
):
    return await use_case.execute(skip=skip, limit=limit)


@router.get("/{estado_id}", response_model=EstadoResponse)
async def obter_estado(
    estado_id: int,
    use_case: ObterEstadoUseCase = Depends(get_obter_estado_use_case),
):
    return await use_case.execute(estado_id)


@router.put("/{estado_id}", response_model=EstadoResponse)
async def atualizar_estado(
    estado_id: int,
    request: EstadoUpdateRequest,
    use_case: AtualizarEstadoUseCase = Depends(get_atualizar_estado_use_case),
):
    dto = UpdateEstadoDTO(nome=request.nome, sigla=request.sigla)
    return await use_case.execute(estado_id, dto)


@router.delete("/{estado_id}", status_code=status.HTTP_204_NO_CONTENT)
async def deletar_estado(
    estado_id: int,
    use_case: DeletarEstadoUseCase = Depends(get_deletar_estado_use_case),
):
    await use_case.execute(estado_id)

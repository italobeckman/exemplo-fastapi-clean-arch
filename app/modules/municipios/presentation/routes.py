from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db_session
from app.modules.municipios.presentation.schemas import MunicipioResponse, MunicipioCreateRequest, MunicipioUpdateRequest
from app.modules.municipios.infrastructure.repositories import MunicipioRepository
from app.modules.municipios.infrastructure.adapters import EstadoValidatorAdapter
from app.modules.estados.infrastructure.repositories import EstadoRepository
from app.modules.municipios.application.use_cases import (
    CriarMunicipioUseCase,
    ListarMunicipiosUseCase,
    ObterMunicipioUseCase,
    ListarMunicipiosPorEstadoUseCase,
    AtualizarMunicipioUseCase,
    DeletarMunicipioUseCase,
)
from app.modules.municipios.application.dtos import CreateMunicipioDTO, UpdateMunicipioDTO

router = APIRouter(prefix="/municipios", tags=["Municípios"])

# Dependency Injection Builders
def get_municipio_repository(session: AsyncSession = Depends(get_db_session)) -> MunicipioRepository:
    return MunicipioRepository(session)

def get_estado_validator(session: AsyncSession = Depends(get_db_session)) -> EstadoValidatorAdapter:
    return EstadoValidatorAdapter(EstadoRepository(session))

def get_criar_municipio_use_case(
    municipio_repo: MunicipioRepository = Depends(get_municipio_repository),
    estado_validator: EstadoValidatorAdapter = Depends(get_estado_validator),
) -> CriarMunicipioUseCase:
    return CriarMunicipioUseCase(municipio_repo, estado_validator)

def get_listar_municipios_use_case(repo: MunicipioRepository = Depends(get_municipio_repository)) -> ListarMunicipiosUseCase:
    return ListarMunicipiosUseCase(repo)

def get_obter_municipio_use_case(repo: MunicipioRepository = Depends(get_municipio_repository)) -> ObterMunicipioUseCase:
    return ObterMunicipioUseCase(repo)

def get_listar_municipios_por_estado_use_case(
    municipio_repo: MunicipioRepository = Depends(get_municipio_repository),
    estado_validator: EstadoValidatorAdapter = Depends(get_estado_validator),
) -> ListarMunicipiosPorEstadoUseCase:
    return ListarMunicipiosPorEstadoUseCase(municipio_repo, estado_validator)

def get_atualizar_municipio_use_case(
    municipio_repo: MunicipioRepository = Depends(get_municipio_repository),
    estado_validator: EstadoValidatorAdapter = Depends(get_estado_validator),
) -> AtualizarMunicipioUseCase:
    return AtualizarMunicipioUseCase(municipio_repo, estado_validator)

def get_deletar_municipio_use_case(repo: MunicipioRepository = Depends(get_municipio_repository)) -> DeletarMunicipioUseCase:
    return DeletarMunicipioUseCase(repo)


@router.post("/", response_model=MunicipioResponse, status_code=status.HTTP_201_CREATED)
async def criar_municipio(
    request: MunicipioCreateRequest,
    use_case: CriarMunicipioUseCase = Depends(get_criar_municipio_use_case),
):
    dto = CreateMunicipioDTO(nome=request.nome, estado_id=request.estado_id)
    result = await use_case.execute(dto)
    return result


@router.get("/", response_model=List[MunicipioResponse])
async def listar_municipios(
    skip: int = 0,
    limit: int = 100,
    use_case: ListarMunicipiosUseCase = Depends(get_listar_municipios_use_case),
):
    return await use_case.execute(skip=skip, limit=limit)


@router.get("/{municipio_id}", response_model=MunicipioResponse)
async def obter_municipio(
    municipio_id: int,
    use_case: ObterMunicipioUseCase = Depends(get_obter_municipio_use_case),
):
    return await use_case.execute(municipio_id)


@router.get("/estado/{estado_id}", response_model=List[MunicipioResponse])
async def listar_municipios_por_estado(
    estado_id: int,
    use_case: ListarMunicipiosPorEstadoUseCase = Depends(get_listar_municipios_por_estado_use_case),
):
    return await use_case.execute(estado_id)


@router.put("/{municipio_id}", response_model=MunicipioResponse)
async def atualizar_municipio(
    municipio_id: int,
    request: MunicipioUpdateRequest,
    use_case: AtualizarMunicipioUseCase = Depends(get_atualizar_municipio_use_case),
):
    dto = UpdateMunicipioDTO(nome=request.nome, estado_id=request.estado_id)
    return await use_case.execute(municipio_id, dto)


@router.delete("/{municipio_id}", status_code=status.HTTP_204_NO_CONTENT)
async def deletar_municipio(
    municipio_id: int,
    use_case: DeletarMunicipioUseCase = Depends(get_deletar_municipio_use_case),
):
    await use_case.execute(municipio_id)

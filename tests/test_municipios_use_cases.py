import pytest
from unittest.mock import AsyncMock

from app.modules.municipios.domain.entities import Municipio
from app.modules.municipios.domain.exceptions import MunicipioNaoEncontradoError
from app.modules.estados.domain.entities import Estado
from app.modules.estados.domain.exceptions import EstadoNaoEncontradoError
from app.modules.municipios.application.dtos import CreateMunicipioDTO, UpdateMunicipioDTO
from app.modules.municipios.application.use_cases import (
    CriarMunicipioUseCase,
    ListarMunicipiosUseCase,
    ObterMunicipioUseCase,
    ListarMunicipiosPorEstadoUseCase,
    AtualizarMunicipioUseCase,
    DeletarMunicipioUseCase,
)


# ===================== Fixtures =====================

@pytest.fixture
def mock_municipio_repo():
    return AsyncMock()


@pytest.fixture
def mock_estado_repo():
    return AsyncMock()


@pytest.fixture
def estado_sp():
    return Estado(id=1, nome="São Paulo", sigla="SP")


@pytest.fixture
def estado_rj():
    return Estado(id=2, nome="Rio de Janeiro", sigla="RJ")


@pytest.fixture
def municipio_campinas():
    return Municipio(id=1, nome="Campinas", estado_id=1)


@pytest.fixture
def municipio_santos():
    return Municipio(id=2, nome="Santos", estado_id=1)


@pytest.fixture
def municipio_niteroi():
    return Municipio(id=3, nome="Niterói", estado_id=2)


# ===================== CriarMunicipioUseCase =====================

class TestCriarMunicipioUseCase:

    @pytest.mark.asyncio
    async def test_criar_municipio_com_sucesso(self, mock_municipio_repo, mock_estado_repo, estado_sp, municipio_campinas):
        mock_estado_repo.get_by_id.return_value = estado_sp
        mock_municipio_repo.create.return_value = municipio_campinas

        use_case = CriarMunicipioUseCase(mock_municipio_repo, mock_estado_repo)
        dto = CreateMunicipioDTO(nome="Campinas", estado_id=1)
        result = await use_case.execute(dto)

        assert result.id == 1
        assert result.nome == "Campinas"
        assert result.estado_id == 1
        mock_estado_repo.get_by_id.assert_awaited_once_with(1)
        mock_municipio_repo.create.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_criar_municipio_estado_inexistente(self, mock_municipio_repo, mock_estado_repo):
        mock_estado_repo.get_by_id.return_value = None

        use_case = CriarMunicipioUseCase(mock_municipio_repo, mock_estado_repo)
        dto = CreateMunicipioDTO(nome="Cidade Fantasma", estado_id=999)

        with pytest.raises(EstadoNaoEncontradoError):
            await use_case.execute(dto)

        mock_municipio_repo.create.assert_not_awaited()


# ===================== ListarMunicipiosUseCase =====================

class TestListarMunicipiosUseCase:

    @pytest.mark.asyncio
    async def test_listar_municipios_retorna_lista(self, mock_municipio_repo, municipio_campinas, municipio_santos):
        mock_municipio_repo.get_all.return_value = [municipio_campinas, municipio_santos]

        use_case = ListarMunicipiosUseCase(mock_municipio_repo)
        result = await use_case.execute(skip=0, limit=100)

        assert len(result) == 2
        assert result[0].nome == "Campinas"
        assert result[1].nome == "Santos"
        mock_municipio_repo.get_all.assert_awaited_once_with(skip=0, limit=100)

    @pytest.mark.asyncio
    async def test_listar_municipios_retorna_lista_vazia(self, mock_municipio_repo):
        mock_municipio_repo.get_all.return_value = []

        use_case = ListarMunicipiosUseCase(mock_municipio_repo)
        result = await use_case.execute()

        assert result == []

    @pytest.mark.asyncio
    async def test_listar_municipios_com_paginacao(self, mock_municipio_repo, municipio_santos):
        mock_municipio_repo.get_all.return_value = [municipio_santos]

        use_case = ListarMunicipiosUseCase(mock_municipio_repo)
        result = await use_case.execute(skip=1, limit=1)

        assert len(result) == 1
        mock_municipio_repo.get_all.assert_awaited_once_with(skip=1, limit=1)


# ===================== ObterMunicipioUseCase =====================

class TestObterMunicipioUseCase:

    @pytest.mark.asyncio
    async def test_obter_municipio_existente(self, mock_municipio_repo, municipio_campinas):
        mock_municipio_repo.get_by_id.return_value = municipio_campinas

        use_case = ObterMunicipioUseCase(mock_municipio_repo)
        result = await use_case.execute(1)

        assert result.id == 1
        assert result.nome == "Campinas"
        assert result.estado_id == 1
        mock_municipio_repo.get_by_id.assert_awaited_once_with(1)

    @pytest.mark.asyncio
    async def test_obter_municipio_inexistente(self, mock_municipio_repo):
        mock_municipio_repo.get_by_id.return_value = None

        use_case = ObterMunicipioUseCase(mock_municipio_repo)

        with pytest.raises(MunicipioNaoEncontradoError):
            await use_case.execute(999)


# ===================== ListarMunicipiosPorEstadoUseCase =====================

class TestListarMunicipiosPorEstadoUseCase:

    @pytest.mark.asyncio
    async def test_listar_municipios_por_estado_com_sucesso(
        self, mock_municipio_repo, mock_estado_repo, estado_sp, municipio_campinas, municipio_santos
    ):
        mock_estado_repo.get_by_id.return_value = estado_sp
        mock_municipio_repo.get_by_estado_id.return_value = [municipio_campinas, municipio_santos]

        use_case = ListarMunicipiosPorEstadoUseCase(mock_municipio_repo, mock_estado_repo)
        result = await use_case.execute(1)

        assert len(result) == 2
        assert all(m.estado_id == 1 for m in result)
        mock_estado_repo.get_by_id.assert_awaited_once_with(1)
        mock_municipio_repo.get_by_estado_id.assert_awaited_once_with(1)

    @pytest.mark.asyncio
    async def test_listar_municipios_por_estado_inexistente(self, mock_municipio_repo, mock_estado_repo):
        mock_estado_repo.get_by_id.return_value = None

        use_case = ListarMunicipiosPorEstadoUseCase(mock_municipio_repo, mock_estado_repo)

        with pytest.raises(EstadoNaoEncontradoError):
            await use_case.execute(999)

        mock_municipio_repo.get_by_estado_id.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_listar_municipios_por_estado_sem_municipios(
        self, mock_municipio_repo, mock_estado_repo, estado_rj
    ):
        mock_estado_repo.get_by_id.return_value = estado_rj
        mock_municipio_repo.get_by_estado_id.return_value = []

        use_case = ListarMunicipiosPorEstadoUseCase(mock_municipio_repo, mock_estado_repo)
        result = await use_case.execute(2)

        assert result == []


# ===================== AtualizarMunicipioUseCase =====================

class TestAtualizarMunicipioUseCase:

    @pytest.mark.asyncio
    async def test_atualizar_municipio_com_sucesso(
        self, mock_municipio_repo, mock_estado_repo, municipio_campinas
    ):
        municipio_atualizado = Municipio(id=1, nome="Campinas Atualizado", estado_id=1)
        mock_municipio_repo.get_by_id.return_value = municipio_campinas
        mock_municipio_repo.update.return_value = municipio_atualizado

        use_case = AtualizarMunicipioUseCase(mock_municipio_repo, mock_estado_repo)
        dto = UpdateMunicipioDTO(nome="Campinas Atualizado", estado_id=1)
        result = await use_case.execute(1, dto)

        assert result.nome == "Campinas Atualizado"
        assert result.estado_id == 1
        mock_municipio_repo.update.assert_awaited_once()
        # Não deve verificar estado se o estado_id não mudou
        mock_estado_repo.get_by_id.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_atualizar_municipio_inexistente(self, mock_municipio_repo, mock_estado_repo):
        mock_municipio_repo.get_by_id.return_value = None

        use_case = AtualizarMunicipioUseCase(mock_municipio_repo, mock_estado_repo)
        dto = UpdateMunicipioDTO(nome="Teste", estado_id=1)

        with pytest.raises(MunicipioNaoEncontradoError):
            await use_case.execute(999, dto)

        mock_municipio_repo.update.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_atualizar_municipio_para_estado_inexistente(
        self, mock_municipio_repo, mock_estado_repo, municipio_campinas
    ):
        mock_municipio_repo.get_by_id.return_value = municipio_campinas
        mock_estado_repo.get_by_id.return_value = None

        use_case = AtualizarMunicipioUseCase(mock_municipio_repo, mock_estado_repo)
        dto = UpdateMunicipioDTO(nome="Campinas", estado_id=999)

        with pytest.raises(EstadoNaoEncontradoError):
            await use_case.execute(1, dto)

        mock_municipio_repo.update.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_atualizar_municipio_mudando_estado(
        self, mock_municipio_repo, mock_estado_repo, municipio_campinas, estado_rj
    ):
        municipio_atualizado = Municipio(id=1, nome="Campinas", estado_id=2)
        mock_municipio_repo.get_by_id.return_value = municipio_campinas
        mock_estado_repo.get_by_id.return_value = estado_rj
        mock_municipio_repo.update.return_value = municipio_atualizado

        use_case = AtualizarMunicipioUseCase(mock_municipio_repo, mock_estado_repo)
        dto = UpdateMunicipioDTO(nome="Campinas", estado_id=2)
        result = await use_case.execute(1, dto)

        assert result.estado_id == 2
        mock_estado_repo.get_by_id.assert_awaited_once_with(2)
        mock_municipio_repo.update.assert_awaited_once()


# ===================== DeletarMunicipioUseCase =====================

class TestDeletarMunicipioUseCase:

    @pytest.mark.asyncio
    async def test_deletar_municipio_com_sucesso(self, mock_municipio_repo, municipio_campinas):
        mock_municipio_repo.get_by_id.return_value = municipio_campinas

        use_case = DeletarMunicipioUseCase(mock_municipio_repo)
        await use_case.execute(1)

        mock_municipio_repo.delete.assert_awaited_once_with(1)

    @pytest.mark.asyncio
    async def test_deletar_municipio_inexistente(self, mock_municipio_repo):
        mock_municipio_repo.get_by_id.return_value = None

        use_case = DeletarMunicipioUseCase(mock_municipio_repo)

        with pytest.raises(MunicipioNaoEncontradoError):
            await use_case.execute(999)

        mock_municipio_repo.delete.assert_not_awaited()

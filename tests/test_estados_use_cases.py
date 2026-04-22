import pytest
from unittest.mock import AsyncMock

from app.modules.estados.domain.entities import Estado
from app.modules.estados.domain.exceptions import EstadoNaoEncontradoError, EstadoJaExisteError
from app.modules.estados.application.dtos import CreateEstadoDTO, UpdateEstadoDTO
from app.modules.estados.application.use_cases import (
    CriarEstadoUseCase,
    ListarEstadosUseCase,
    ObterEstadoUseCase,
    AtualizarEstadoUseCase,
    DeletarEstadoUseCase,
)


# ===================== Fixtures =====================

@pytest.fixture
def mock_estado_repo():
    repo = AsyncMock()
    return repo


@pytest.fixture
def estado_sp():
    return Estado(id=1, nome="São Paulo", sigla="SP")


@pytest.fixture
def estado_rj():
    return Estado(id=2, nome="Rio de Janeiro", sigla="RJ")


# ===================== CriarEstadoUseCase =====================

class TestCriarEstadoUseCase:

    @pytest.mark.asyncio
    async def test_criar_estado_com_sucesso(self, mock_estado_repo, estado_sp):
        mock_estado_repo.get_by_sigla.return_value = None
        mock_estado_repo.create.return_value = estado_sp

        use_case = CriarEstadoUseCase(mock_estado_repo)
        dto = CreateEstadoDTO(nome="São Paulo", sigla="sp")
        result = await use_case.execute(dto)

        assert result.id == 1
        assert result.nome == "São Paulo"
        assert result.sigla == "SP"
        mock_estado_repo.get_by_sigla.assert_awaited_once_with("SP")
        mock_estado_repo.create.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_criar_estado_sigla_duplicada(self, mock_estado_repo, estado_sp):
        mock_estado_repo.get_by_sigla.return_value = estado_sp

        use_case = CriarEstadoUseCase(mock_estado_repo)
        dto = CreateEstadoDTO(nome="São Paulo", sigla="sp")

        with pytest.raises(EstadoJaExisteError):
            await use_case.execute(dto)

        mock_estado_repo.create.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_criar_estado_converte_sigla_para_upper(self, mock_estado_repo, estado_sp):
        mock_estado_repo.get_by_sigla.return_value = None
        mock_estado_repo.create.return_value = estado_sp

        use_case = CriarEstadoUseCase(mock_estado_repo)
        dto = CreateEstadoDTO(nome="São Paulo", sigla="sp")
        await use_case.execute(dto)

        # Verifica que o estado criado foi passado com sigla em maiúsculas
        args = mock_estado_repo.create.call_args[0][0]
        assert args.sigla == "SP"


# ===================== ListarEstadosUseCase =====================

class TestListarEstadosUseCase:

    @pytest.mark.asyncio
    async def test_listar_estados_retorna_lista(self, mock_estado_repo, estado_sp, estado_rj):
        mock_estado_repo.get_all.return_value = [estado_sp, estado_rj]

        use_case = ListarEstadosUseCase(mock_estado_repo)
        result = await use_case.execute(skip=0, limit=100)

        assert len(result) == 2
        assert result[0].sigla == "SP"
        assert result[1].sigla == "RJ"
        mock_estado_repo.get_all.assert_awaited_once_with(skip=0, limit=100)

    @pytest.mark.asyncio
    async def test_listar_estados_retorna_lista_vazia(self, mock_estado_repo):
        mock_estado_repo.get_all.return_value = []

        use_case = ListarEstadosUseCase(mock_estado_repo)
        result = await use_case.execute()

        assert result == []

    @pytest.mark.asyncio
    async def test_listar_estados_com_paginacao(self, mock_estado_repo, estado_rj):
        mock_estado_repo.get_all.return_value = [estado_rj]

        use_case = ListarEstadosUseCase(mock_estado_repo)
        result = await use_case.execute(skip=1, limit=1)

        assert len(result) == 1
        mock_estado_repo.get_all.assert_awaited_once_with(skip=1, limit=1)


# ===================== ObterEstadoUseCase =====================

class TestObterEstadoUseCase:

    @pytest.mark.asyncio
    async def test_obter_estado_existente(self, mock_estado_repo, estado_sp):
        mock_estado_repo.get_by_id.return_value = estado_sp

        use_case = ObterEstadoUseCase(mock_estado_repo)
        result = await use_case.execute(1)

        assert result.id == 1
        assert result.nome == "São Paulo"
        mock_estado_repo.get_by_id.assert_awaited_once_with(1)

    @pytest.mark.asyncio
    async def test_obter_estado_inexistente(self, mock_estado_repo):
        mock_estado_repo.get_by_id.return_value = None

        use_case = ObterEstadoUseCase(mock_estado_repo)

        with pytest.raises(EstadoNaoEncontradoError):
            await use_case.execute(999)


# ===================== AtualizarEstadoUseCase =====================

class TestAtualizarEstadoUseCase:

    @pytest.mark.asyncio
    async def test_atualizar_estado_com_sucesso(self, mock_estado_repo, estado_sp):
        estado_atualizado = Estado(id=1, nome="São Paulo Atualizado", sigla="SP")
        mock_estado_repo.get_by_id.return_value = estado_sp
        mock_estado_repo.update.return_value = estado_atualizado

        use_case = AtualizarEstadoUseCase(mock_estado_repo)
        dto = UpdateEstadoDTO(nome="São Paulo Atualizado", sigla="SP")
        result = await use_case.execute(1, dto)

        assert result.nome == "São Paulo Atualizado"
        assert result.sigla == "SP"
        mock_estado_repo.update.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_atualizar_estado_inexistente(self, mock_estado_repo):
        mock_estado_repo.get_by_id.return_value = None

        use_case = AtualizarEstadoUseCase(mock_estado_repo)
        dto = UpdateEstadoDTO(nome="Teste", sigla="TE")

        with pytest.raises(EstadoNaoEncontradoError):
            await use_case.execute(999, dto)

        mock_estado_repo.update.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_atualizar_estado_com_sigla_duplicada(self, mock_estado_repo, estado_sp, estado_rj):
        mock_estado_repo.get_by_id.return_value = estado_sp
        mock_estado_repo.get_by_sigla.return_value = estado_rj

        use_case = AtualizarEstadoUseCase(mock_estado_repo)
        dto = UpdateEstadoDTO(nome="São Paulo", sigla="RJ")

        with pytest.raises(EstadoJaExisteError):
            await use_case.execute(1, dto)

        mock_estado_repo.update.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_atualizar_estado_mantendo_mesma_sigla(self, mock_estado_repo, estado_sp):
        estado_atualizado = Estado(id=1, nome="São Paulo Novo Nome", sigla="SP")
        mock_estado_repo.get_by_id.return_value = estado_sp
        mock_estado_repo.update.return_value = estado_atualizado

        use_case = AtualizarEstadoUseCase(mock_estado_repo)
        dto = UpdateEstadoDTO(nome="São Paulo Novo Nome", sigla="SP")
        result = await use_case.execute(1, dto)

        assert result.nome == "São Paulo Novo Nome"
        # Não deve verificar duplicidade quando a sigla não muda
        mock_estado_repo.get_by_sigla.assert_not_awaited()


# ===================== DeletarEstadoUseCase =====================

class TestDeletarEstadoUseCase:

    @pytest.mark.asyncio
    async def test_deletar_estado_com_sucesso(self, mock_estado_repo, estado_sp):
        mock_estado_repo.get_by_id.return_value = estado_sp

        use_case = DeletarEstadoUseCase(mock_estado_repo)
        await use_case.execute(1)

        mock_estado_repo.delete.assert_awaited_once_with(1)

    @pytest.mark.asyncio
    async def test_deletar_estado_inexistente(self, mock_estado_repo):
        mock_estado_repo.get_by_id.return_value = None

        use_case = DeletarEstadoUseCase(mock_estado_repo)

        with pytest.raises(EstadoNaoEncontradoError):
            await use_case.execute(999)

        mock_estado_repo.delete.assert_not_awaited()

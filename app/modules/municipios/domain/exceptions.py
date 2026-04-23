from app.core.exceptions import NotFoundException, BusinessRuleException


class MunicipioNaoEncontradoError(NotFoundException):
    def __init__(self, municipio_id: int):
        super().__init__(f"Município com ID {municipio_id} não foi encontrado.")


class EstadoInvalidoError(BusinessRuleException):
    """Exceção para referência a um estado inválido ou inexistente."""

    def __init__(self, estado_id: int):
        super().__init__(f"Estado com ID {estado_id} não é válido ou não existe.")

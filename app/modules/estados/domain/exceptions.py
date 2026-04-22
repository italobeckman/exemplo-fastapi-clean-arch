from app.core.exceptions import NotFoundException, BusinessRuleException

class EstadoNaoEncontradoError(NotFoundException):
    def __init__(self, estado_id: int):
        super().__init__(f"Estado com ID {estado_id} não foi encontrado.")

class EstadoJaExisteError(BusinessRuleException):
    def __init__(self, sigla: str):
        super().__init__(f"Já existe um estado com a sigla {sigla}.")

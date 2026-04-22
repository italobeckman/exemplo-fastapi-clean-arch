from app.core.exceptions import NotFoundException

class MunicipioNaoEncontradoError(NotFoundException):
    def __init__(self, municipio_id: int):
        super().__init__(f"Município com ID {municipio_id} não foi encontrado.")

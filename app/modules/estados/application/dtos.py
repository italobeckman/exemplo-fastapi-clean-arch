from dataclasses import dataclass
from typing import Optional

@dataclass
class EstadoDTO:
    id: int
    nome: str
    sigla: str

@dataclass
class CreateEstadoDTO:
    nome: str
    sigla: str

@dataclass
class UpdateEstadoDTO:
    nome: str
    sigla: str

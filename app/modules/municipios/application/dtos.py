from dataclasses import dataclass
from typing import Optional

@dataclass
class MunicipioDTO:
    id: int
    nome: str
    estado_id: int

@dataclass
class CreateMunicipioDTO:
    nome: str
    estado_id: int

@dataclass
class UpdateMunicipioDTO:
    nome: str
    estado_id: int

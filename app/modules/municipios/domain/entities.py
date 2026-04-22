from dataclasses import dataclass
from typing import Optional

@dataclass
class Municipio:
    nome: str
    estado_id: int
    id: Optional[int] = None

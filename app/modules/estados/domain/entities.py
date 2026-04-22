from dataclasses import dataclass
from typing import Optional

@dataclass
class Estado:
    nome: str
    sigla: str
    id: Optional[int] = None

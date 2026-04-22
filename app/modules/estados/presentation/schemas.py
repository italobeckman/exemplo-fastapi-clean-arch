from pydantic import BaseModel, Field

class EstadoBase(BaseModel):
    nome: str = Field(..., min_length=2, max_length=100)
    sigla: str = Field(..., min_length=2, max_length=2)

class EstadoCreateRequest(EstadoBase):
    pass

class EstadoResponse(EstadoBase):
    id: int

    class Config:
        from_attributes = True

class EstadoUpdateRequest(EstadoBase):
    pass


from pydantic import BaseModel, Field

class MunicipioBase(BaseModel):
    nome: str = Field(..., min_length=2, max_length=100)
    estado_id: int

class MunicipioCreateRequest(MunicipioBase):
    pass

class MunicipioResponse(MunicipioBase):
    id: int

    class Config:
        from_attributes = True

class MunicipioUpdateRequest(MunicipioBase):
    pass


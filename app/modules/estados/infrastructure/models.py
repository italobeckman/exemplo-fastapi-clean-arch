from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

class EstadoModel(Base):
    __tablename__ = "estados"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nome: Mapped[str] = mapped_column(String(100), nullable=False)
    sigla: Mapped[str] = mapped_column(String(2), unique=True, index=True, nullable=False)

    # Relacionamento será preenchido depois no modelo de município
    municipios = relationship("MunicipioModel", back_populates="estado", cascade="all, delete-orphan")

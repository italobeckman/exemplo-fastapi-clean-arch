from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

class MunicipioModel(Base):
    __tablename__ = "municipios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nome: Mapped[str] = mapped_column(String(100), nullable=False)
    estado_id: Mapped[int] = mapped_column(ForeignKey("estados.id", ondelete="CASCADE"), nullable=False)

    estado = relationship("EstadoModel", back_populates="municipios")

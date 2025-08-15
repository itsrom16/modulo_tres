from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import String, Integer, Boolean

class Base(DeclarativeBase):
    pass

class Libro(Base):
    __tablename__ = "libros"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    titulo: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    autor: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    genero: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    leido: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    def __repr__(self) -> str:
        estado = "Leído" if self.leido else "No leído"
        return f"<Libro id={self.id} '{self.titulo}' de {self.autor} | {self.genero} | {estado}>"

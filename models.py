from sqlalchemy.orm import DeclarativeBase, relationship
from sqlalchemy import Column, Integer, String, Numeric, Text, ForeignKey

class Base(DeclarativeBase):
    pass


class Ingrediente(Base):
    __tablename__ = "ingredientes"

    id = Column(Integer, primary_key=True)
    nombre = Column(String(50))
    costo = Column(Numeric(10, 2))
    comentarios = Column(Text)


class Receta(Base):
    __tablename__ = "recetas"

    id = Column(Integer, primary_key=True)
    nombre = Column(String(100), nullable=False)
    descripcion = Column(Text, nullable=True)
    fermentacion_inicial = Column(Integer, nullable=True)  # in minutes
    fermentacion_final = Column(Integer, nullable=True)    # in minutes
    descanso_mesa = Column(Integer, nullable=True)          # in minutes
    temperatura_horneado = Column(Integer, nullable=True)   # in °C
    tiempo_horneado = Column(Integer, nullable=True)        # in minutes
    barniz_corte = Column(Text, nullable=True)

    # Relationships
    ingredientes = relationship("RecetaIngrediente", back_populates="receta", cascade="all, delete-orphan")


class RecetaIngrediente(Base):
    __tablename__ = "recetas_ingredientes"

    id = Column(Integer, primary_key=True)
    receta_id = Column(Integer, ForeignKey("recetas.id", ondelete="CASCADE"), nullable=False)
    ingrediente_id = Column(Integer, ForeignKey("ingredientes.id"), nullable=False)
    porcentaje = Column(Numeric(5, 2), nullable=False)  # Baker's percentage (e.g. 100.0, 48.0, 2.5)

    # Relationships
    receta = relationship("Receta", back_populates="ingredientes")
    ingrediente = relationship("Ingrediente")


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)  # 'admin' or 'invitado'

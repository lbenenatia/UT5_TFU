from sqlalchemy import Column, Integer, String, Numeric, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class Menu(Base):
    __tablename__ = "menus"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)

    productos = relationship("Producto", back_populates="menu")

    def mostrar_productos(self):
        return [p for p in self.productos if p.disponible and p.stock > 0]


class Producto(Base):
    __tablename__ = "productos"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    precio = Column(Numeric(10, 2), nullable=False)
    disponible = Column(Boolean, default=True)
    stock = Column(Integer, default=0)
    menu_id = Column(Integer, ForeignKey("menus.id"), nullable=True)

    menu = relationship("Menu", back_populates="productos")

from sqlalchemy import Column, Integer, DateTime, ForeignKey
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base
from models.enums import EstadoPedido


class Pedido(Base):
    __tablename__ = "pedidos"

    id = Column(Integer, primary_key=True, index=True)
    estado = Column(SAEnum(EstadoPedido), default=EstadoPedido.CREADO, nullable=False)
    fecha_hora = Column(DateTime, default=datetime.now)
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=True)

    cliente = relationship("Cliente")
    lineas = relationship("LineaPedido", back_populates="pedido", cascade="all, delete-orphan")
    pago = relationship("Pago", back_populates="pedido", uselist=False)

    def calcular_total(self) -> float:
        return round(sum(linea.calcular_subtotal() for linea in self.lineas), 2)

    def avanzar_estado(self):
        orden = [
            EstadoPedido.CREADO,
            EstadoPedido.REGISTRADO,
            EstadoPedido.EN_PREPARACION,
            EstadoPedido.LISTO,
            EstadoPedido.ENTREGADO,
        ]
        if self.estado in orden:
            idx = orden.index(self.estado)
            if idx < len(orden) - 1:
                self.estado = orden[idx + 1]


class LineaPedido(Base):
    __tablename__ = "lineas_pedido"

    id = Column(Integer, primary_key=True, index=True)
    cantidad = Column(Integer, nullable=False)
    pedido_id = Column(Integer, ForeignKey("pedidos.id"), nullable=False)
    producto_id = Column(Integer, ForeignKey("productos.id"), nullable=False)

    pedido = relationship("Pedido", back_populates="lineas")
    producto = relationship("Producto")

    def calcular_subtotal(self) -> float:
        return self.cantidad * float(self.producto.precio)

    def modificar_cantidad(self, nueva_cantidad: int):
        self.cantidad = nueva_cantidad

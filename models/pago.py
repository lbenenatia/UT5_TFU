from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base
from models.enums import EstadoPago


class Pago(Base):
    __tablename__ = "pagos"

    id = Column(Integer, primary_key=True, index=True)
    monto = Column(Numeric(10, 2), nullable=False)
    cambio = Column(Numeric(10, 2), default=0)
    metodo = Column(String, nullable=False)
    estado = Column(SAEnum(EstadoPago), nullable=False)
    fecha_hora = Column(DateTime, default=datetime.now)
    pedido_id = Column(Integer, ForeignKey("pedidos.id"), nullable=False)

    pedido = relationship("Pedido", back_populates="pago")

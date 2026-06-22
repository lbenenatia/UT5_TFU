# Importar todos los modelos para que SQLAlchemy los registre correctamente
from models.cliente import Cliente
from models.producto import Producto, Menu
from models.pedido import Pedido, LineaPedido
from models.pago import Pago
from models.enums import EstadoPedido, EstadoPago, MetodoPagoEnum

__all__ = [
    "Cliente",
    "Producto",
    "Menu",
    "Pedido",
    "LineaPedido",
    "Pago",
    "EstadoPedido",
    "EstadoPago",
    "MetodoPagoEnum",
]

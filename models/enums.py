from enum import Enum


class EstadoPedido(str, Enum):
    CREADO = "CREADO"
    REGISTRADO = "REGISTRADO"
    RECHAZADO = "RECHAZADO"
    EN_PREPARACION = "EN_PREPARACION"
    LISTO = "LISTO"
    ENTREGADO = "ENTREGADO"


class EstadoPago(str, Enum):
    APROBADO = "APROBADO"
    RECHAZADO = "RECHAZADO"


class MetodoPagoEnum(str, Enum):
    EFECTIVO = "EFECTIVO"
    TARJETA = "TARJETA"
    MERCADO_PAGO = "MERCADO_PAGO"

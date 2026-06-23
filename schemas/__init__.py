from pydantic import BaseModel, ConfigDict, Field
from typing import List, Optional
from datetime import datetime
from models.enums import EstadoPedido, EstadoPago


# ── Producto ──────────────────────────────────────────────────────────────────

class ProductoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    precio: float
    disponible: bool
    stock: int


class ProductoCreate(BaseModel):
    nombre: str
    precio: float
    stock: int
    disponible: bool = True


class ProductoUpdate(BaseModel):
    nombre: Optional[str] = None
    precio: Optional[float] = None
    stock: Optional[int] = None
    disponible: Optional[bool] = None


# ── Menu ──────────────────────────────────────────────────────────────────────

class MenuOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    productos: List[ProductoOut] = []


class MenuCreate(BaseModel):
    nombre: str


# ── Cliente ───────────────────────────────────────────────────────────────────

class ClienteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str


class ClienteCreate(BaseModel):
    nombre: str


# ── Pedido ────────────────────────────────────────────────────────────────────

class LineaPedidoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    cantidad: int
    producto_id: int
    subtotal: float = 0.0


class PedidoOut(BaseModel):
    id: int
    estado: EstadoPedido
    fecha_hora: datetime
    lineas: List[LineaPedidoOut] = []
    total: float = 0.0


class PedidoCreate(BaseModel):
    cliente_id: Optional[int] = None


class AgregarProductoRequest(BaseModel):
    producto_id: int
    cantidad: int


class ModificarCantidadRequest(BaseModel):
    nueva_cantidad: int = Field(ge=0)


# ── Pago ──────────────────────────────────────────────────────────────────────

class ProcesarPagoRequest(BaseModel):
    metodo: str              # EFECTIVO | TARJETA | MERCADO_PAGO
    monto_recibido: Optional[float] = None  # Requerido solo para EFECTIVO


class PagoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    monto: float
    cambio: float
    metodo: str
    estado: EstadoPago
    fecha_hora: datetime

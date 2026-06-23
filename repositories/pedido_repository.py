"""
Patrón de diseño: Repository
-----------------------------
PedidoRepository abstrae el acceso a la base de datos para Pedido y Pago.
Centraliza toda la lógica de persistencia en un solo lugar.
"""

from sqlalchemy.orm import Session
from typing import List, Optional
from models.pedido import Pedido, LineaPedido
from models.producto import Producto
from models.pago import Pago
from models.cliente import Cliente
from models.enums import EstadoPedido, EstadoPago


class PedidoRepository:
    def __init__(self, db: Session):
        self.db = db

    # ── Pedido ────────────────────────────────────────────────────────────────

    def obtener_todos_los_pedidos(self) -> List[Pedido]:
        return self.db.query(Pedido).order_by(Pedido.fecha_hora.desc()).all()

    def obtener_pedido_por_id(self, pedido_id: int) -> Optional[Pedido]:
        return self.db.query(Pedido).filter(Pedido.id == pedido_id).first()

    def obtener_productos_de_pedido(self, pedido_id: int) -> List[Producto]:
        pedido = self.obtener_pedido_por_id(pedido_id)
        if not pedido:
            return []
        return [linea.producto for linea in pedido.lineas]

    def guardar_pedido(self, pedido: Pedido) -> Pedido:
        self.db.add(pedido)
        self.db.commit()
        self.db.refresh(pedido)
        return pedido

    def actualizar_estado(self, pedido: Pedido, estado: EstadoPedido) -> Pedido:
        pedido.estado = estado
        self.db.commit()
        self.db.refresh(pedido)
        return pedido

    def cancelar_pedido(self, pedido_id: int) -> bool:
        pedido = self.obtener_pedido_por_id(pedido_id)
        if not pedido:
            return False
        self.db.delete(pedido)
        self.db.commit()
        return True

    # ── Líneas / Productos ────────────────────────────────────────────────────

    def agregar_producto(self, pedido: Pedido, producto: Producto, cantidad: int) -> Pedido:
        """Agrega un producto al pedido. Si ya existe, suma la cantidad."""
        linea_existente = next(
            (l for l in pedido.lineas if l.producto_id == producto.id), None
        )
        if linea_existente:
            linea_existente.cantidad += cantidad
        else:
            linea = LineaPedido(
                pedido_id=pedido.id,
                producto_id=producto.id,
                cantidad=cantidad,
            )
            self.db.add(linea)
        self.db.commit()
        self.db.refresh(pedido)
        return pedido

    def modificar_cantidad(self, pedido: Pedido, producto_id: int, nueva_cantidad: int) -> Pedido:
        """Reemplaza la cantidad de un producto en el pedido.

        Si la nueva cantidad es 0, el producto se elimina del pedido.
        """
        linea = next((l for l in pedido.lineas if l.producto_id == producto_id), None)
        if linea:
            if nueva_cantidad == 0:
                self.db.delete(linea)
            else:
                linea.modificar_cantidad(nueva_cantidad)
            self.db.commit()
            self.db.refresh(pedido)
        return pedido

    # ── Pago ──────────────────────────────────────────────────────────────────

    def registrar_pago(
        self,
        pedido_id: int,
        monto: float,
        metodo: str,
        estado: EstadoPago,
        cambio: float = 0.0,
    ) -> Pago:
        pago = Pago(
            pedido_id=pedido_id,
            monto=monto,
            metodo=metodo,
            estado=estado,
            cambio=cambio,
        )
        self.db.add(pago)
        self.db.commit()
        self.db.refresh(pago)
        return pago

    # ── Cliente ───────────────────────────────────────────────────────────────

    def obtener_o_crear_cliente(self, nombre: str) -> Cliente:
        cliente = self.db.query(Cliente).filter(Cliente.nombre == nombre).first()
        if not cliente:
            cliente = Cliente(nombre=nombre)
            self.db.add(cliente)
            self.db.commit()
            self.db.refresh(cliente)
        return cliente

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models.pedido import Pedido
from models.enums import EstadoPedido, EstadoPago
from repositories.pedido_repository import PedidoRepository
from repositories.producto_repository import ProductoRepository
from patterns.metodo_pago import MetodoPagoFactory, PagoEfectivo
from schemas import (
    PedidoOut,
    PedidoCreate,
    AgregarProductoRequest,
    ModificarCantidadRequest,
    ProcesarPagoRequest,
    PagoOut,
)

router = APIRouter()


def _serializar_pedido(pedido: Pedido) -> dict:
    lineas = [
        {
            "id": l.id,
            "cantidad": l.cantidad,
            "producto_id": l.producto_id,
            "subtotal": l.calcular_subtotal(),
        }
        for l in pedido.lineas
    ]
    return {
        "id": pedido.id,
        "estado": pedido.estado,
        "fecha_hora": pedido.fecha_hora,
        "lineas": lineas,
        "total": pedido.calcular_total(),
    }


# ══════════════════════════════════════════════════════════════════════════════
# PUC 2 — Registrar el pedido en el sistema
# ══════════════════════════════════════════════════════════════════════════════

@router.get(
    "/",
    response_model=List[PedidoOut],
    summary="[PUC2] Listar pedidos pendientes",
    description="Devuelve todos los pedidos con sus productos, cantidades e importes. "
                "El cajero los visualiza para atenderlos en orden.",
)
def obtener_todos_los_pedidos(db: Session = Depends(get_db)):
    repo = PedidoRepository(db)
    return [_serializar_pedido(p) for p in repo.obtener_todos_los_pedidos()]


@router.post(
    "/",
    response_model=PedidoOut,
    status_code=201,
    summary="[PUC2] Crear nuevo pedido",
)
def crear_pedido(data: PedidoCreate, db: Session = Depends(get_db)):
    repo = PedidoRepository(db)
    pedido = Pedido(cliente_id=data.cliente_id)
    return _serializar_pedido(repo.guardar_pedido(pedido))


@router.get(
    "/{pedido_id}",
    response_model=PedidoOut,
    summary="[PUC2] Ver detalle de un pedido",
    description="Muestra los productos, cantidades y subtotal del pedido. "
                "Permite validar la información antes del pago.",
)
def obtener_pedido(pedido_id: int, db: Session = Depends(get_db)):
    repo = PedidoRepository(db)
    pedido = repo.obtener_pedido_por_id(pedido_id)
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    return _serializar_pedido(pedido)


@router.put(
    "/{pedido_id}/aceptar",
    response_model=PedidoOut,
    summary="[PUC2] Aceptar pedido",
    description="El cajero acepta el pedido. Pasa a estado REGISTRADO.",
)
def aceptar_pedido(pedido_id: int, db: Session = Depends(get_db)):
    repo = PedidoRepository(db)
    pedido = repo.obtener_pedido_por_id(pedido_id)
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    if pedido.estado != EstadoPedido.CREADO:
        raise HTTPException(
            status_code=400,
            detail=f"Solo se puede aceptar un pedido en estado CREADO. Estado actual: {pedido.estado}"
        )
    return _serializar_pedido(repo.actualizar_estado(pedido, EstadoPedido.REGISTRADO))


@router.put(
    "/{pedido_id}/rechazar",
    response_model=PedidoOut,
    summary="[PUC2] Rechazar pedido",
    description="El cajero rechaza el pedido. Pasa a estado RECHAZADO.",
)
def rechazar_pedido(pedido_id: int, db: Session = Depends(get_db)):
    repo = PedidoRepository(db)
    pedido = repo.obtener_pedido_por_id(pedido_id)
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    if pedido.estado not in [EstadoPedido.CREADO, EstadoPedido.REGISTRADO]:
        raise HTTPException(
            status_code=400,
            detail=f"No se puede rechazar un pedido en estado {pedido.estado}"
        )
    return _serializar_pedido(repo.actualizar_estado(pedido, EstadoPedido.RECHAZADO))


@router.put(
    "/{pedido_id}/deshacer-rechazo",
    response_model=PedidoOut,
    summary="[PUC2] Deshacer rechazo",
    description="Revierte el rechazo del pedido. El frontend muestra esta opción "
                "durante 30 segundos tras el rechazo. Vuelve a estado CREADO.",
)
def deshacer_rechazo(pedido_id: int, db: Session = Depends(get_db)):
    repo = PedidoRepository(db)
    pedido = repo.obtener_pedido_por_id(pedido_id)
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    if pedido.estado != EstadoPedido.RECHAZADO:
        raise HTTPException(
            status_code=400,
            detail="Solo se puede deshacer el rechazo de un pedido RECHAZADO"
        )
    return _serializar_pedido(repo.actualizar_estado(pedido, EstadoPedido.CREADO))


@router.post(
    "/{pedido_id}/productos",
    response_model=PedidoOut,
    summary="[PUC2] Agregar producto al pedido",
    description="Agrega un producto al pedido verificando stock disponible.",
)
def agregar_producto(pedido_id: int, request: AgregarProductoRequest, db: Session = Depends(get_db)):
    pedido_repo = PedidoRepository(db)
    producto_repo = ProductoRepository(db)

    pedido = pedido_repo.obtener_pedido_por_id(pedido_id)
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")

    producto = producto_repo.obtener_producto_por_id(request.producto_id)
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    if not producto.disponible:
        raise HTTPException(status_code=400, detail="El producto no está disponible")

    stock = producto_repo.obtener_stock(request.producto_id)
    if stock < request.cantidad:
        raise HTTPException(
            status_code=400,
            detail=f"Stock insuficiente. Disponible: {stock}, solicitado: {request.cantidad}"
        )

    return _serializar_pedido(pedido_repo.agregar_producto(pedido, producto, request.cantidad))


@router.put(
    "/{pedido_id}/productos/{producto_id}",
    response_model=PedidoOut,
    summary="[PUC2] Modificar cantidad de un producto",
    description="El cajero usa los botones − y + para ajustar la cantidad. "
                "Verifica stock antes de confirmar. Si la cantidad llega a 0, "
                "el producto se elimina del pedido.",
)
def modificar_cantidad(
    pedido_id: int,
    producto_id: int,
    request: ModificarCantidadRequest,
    db: Session = Depends(get_db),
):
    pedido_repo = PedidoRepository(db)
    producto_repo = ProductoRepository(db)

    pedido = pedido_repo.obtener_pedido_por_id(pedido_id)
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")

    stock = producto_repo.obtener_stock(producto_id)
    if stock < request.nueva_cantidad:
        raise HTTPException(
            status_code=400,
            detail=f"Stock insuficiente. Disponible: {stock}, solicitado: {request.nueva_cantidad}"
        )

    return _serializar_pedido(pedido_repo.modificar_cantidad(pedido, producto_id, request.nueva_cantidad))


@router.delete(
    "/{pedido_id}",
    summary="[PUC2] Cancelar pedido",
    description="El cajero cancela el pedido desde la pantalla de detalle.",
)
def cancelar_pedido(pedido_id: int, db: Session = Depends(get_db)):
    repo = PedidoRepository(db)
    if not repo.cancelar_pedido(pedido_id):
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    return {"message": f"Pedido {pedido_id} cancelado exitosamente"}


# ══════════════════════════════════════════════════════════════════════════════
# PUC 3 — Procesar pago electrónico
# ══════════════════════════════════════════════════════════════════════════════

@router.post(
    "/{pedido_id}/pago",
    response_model=PagoOut,
    summary="[PUC3] Procesar pago",
    description="Procesa el pago del pedido con el método seleccionado.\n\n"
                "- **TARJETA**: simula terminal POS (Pantallas 4-7)\n"
                "- **MERCADO_PAGO**: simula API externa (Pantallas 8-10)\n"
                "- **EFECTIVO**: requiere `monto_recibido`, devuelve el cambio (Pantallas 11-12)\n\n"
                "Si el pago es aprobado, el pedido pasa automáticamente a EN_PREPARACION.",
)
def procesar_pago(pedido_id: int, request: ProcesarPagoRequest, db: Session = Depends(get_db)):
    repo = PedidoRepository(db)

    pedido = repo.obtener_pedido_por_id(pedido_id)
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    if pedido.pago and pedido.pago.estado == EstadoPago.APROBADO:
        raise HTTPException(status_code=400, detail="Este pedido ya tiene un pago aprobado")
    if not pedido.lineas:
        raise HTTPException(status_code=400, detail="El pedido no tiene productos")

    total = pedido.calcular_total()
    metodo_str = request.metodo.upper()

    try:
        metodo = MetodoPagoFactory.crear(metodo_str)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if metodo_str == "EFECTIVO":
        if request.monto_recibido is None:
            raise HTTPException(status_code=400, detail="Para efectivo se debe indicar 'monto_recibido'")
        if request.monto_recibido < total:
            raise HTTPException(
                status_code=400,
                detail=f"Monto insuficiente. Total: {total}, recibido: {request.monto_recibido}"
            )

    monto = request.monto_recibido if request.monto_recibido else total
    aprobado = metodo.procesar(monto)
    estado_pago = EstadoPago.APROBADO if aprobado else EstadoPago.RECHAZADO
    cambio = 0.0

    if metodo_str == "EFECTIVO" and aprobado and isinstance(metodo, PagoEfectivo):
        cambio = metodo.calcular_cambio(monto, total)

    pago = repo.registrar_pago(pedido_id, total, metodo_str, estado_pago, cambio)

    if aprobado:
        repo.actualizar_estado(pedido, EstadoPedido.EN_PREPARACION)

    return pago

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from repositories.producto_repository import ProductoRepository
from schemas import ProductoOut

router_productos = APIRouter()


@router_productos.get(
    "/",
    response_model=List[ProductoOut],
    summary="Listar productos disponibles",
    description="Devuelve los productos del menú. "
                "Se usa al agregar un producto a un pedido (PUC2).",
)
def obtener_productos(db: Session = Depends(get_db)):
    repo = ProductoRepository(db)
    return [p for p in repo.obtener_todos_los_productos() if p.disponible and p.stock > 0]

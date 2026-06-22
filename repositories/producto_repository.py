"""
Patrón de diseño: Repository
-----------------------------
ProductoRepository abstrae el acceso a la base de datos para Producto.
El controlador no sabe cómo se persisten los datos; solo llama métodos
del repositorio. Esto cumple el principio SOLID de Inversión de Dependencias.
"""

from sqlalchemy.orm import Session
from typing import List, Optional
from models.producto import Producto, Menu


class ProductoRepository:
    def __init__(self, db: Session):
        self.db = db

    def obtener_todos_los_productos(self) -> List[Producto]:
        return self.db.query(Producto).all()

    def obtener_producto_por_id(self, producto_id: int) -> Optional[Producto]:
        return self.db.query(Producto).filter(Producto.id == producto_id).first()

    def obtener_stock(self, producto_id: int) -> int:
        producto = self.obtener_producto_por_id(producto_id)
        return producto.stock if producto else 0

    def crear_producto(self, nombre: str, precio: float, stock: int, disponible: bool = True) -> Producto:
        producto = Producto(nombre=nombre, precio=precio, stock=stock, disponible=disponible)
        self.db.add(producto)
        self.db.commit()
        self.db.refresh(producto)
        return producto

    def actualizar_producto(self, producto_id: int, **kwargs) -> Optional[Producto]:
        producto = self.obtener_producto_por_id(producto_id)
        if not producto:
            return None
        for campo, valor in kwargs.items():
            if valor is not None and hasattr(producto, campo):
                setattr(producto, campo, valor)
        self.db.commit()
        self.db.refresh(producto)
        return producto

    def descontar_stock(self, producto_id: int, cantidad: int):
        producto = self.obtener_producto_por_id(producto_id)
        if producto:
            producto.stock = max(0, producto.stock - cantidad)
            self.db.commit()

    # ── Menu ──────────────────────────────────────────────────────────────────

    def obtener_todos_los_menus(self) -> List[Menu]:
        return self.db.query(Menu).all()

    def obtener_menu_por_id(self, menu_id: int) -> Optional[Menu]:
        return self.db.query(Menu).filter(Menu.id == menu_id).first()

    def crear_menu(self, nombre: str) -> Menu:
        menu = Menu(nombre=nombre)
        self.db.add(menu)
        self.db.commit()
        self.db.refresh(menu)
        return menu

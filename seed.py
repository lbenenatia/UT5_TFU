"""
seed.py — Carga datos de prueba en la base de datos.
Ejecutar una sola vez: python seed.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import models  # noqa: F401 — registra todos los modelos
from database import engine, Base, SessionLocal
from models.producto import Producto, Menu
from models.cliente import Cliente

Base.metadata.create_all(bind=engine)

db = SessionLocal()

try:
    # Verificar que no existan datos previos
    if db.query(Producto).count() > 0:
        print("⚠️  La base de datos ya tiene datos. Omitiendo seed.")
        sys.exit(0)

    # Crear menú
    menu = Menu(nombre="Menú Principal")
    db.add(menu)
    db.flush()

    # Crear productos
    productos = [
        Producto(nombre="Hamburguesa Clásica",  precio=350.00, stock=20, disponible=True, menu_id=menu.id),
        Producto(nombre="Hamburguesa Doble",    precio=480.00, stock=15, disponible=True, menu_id=menu.id),
        Producto(nombre="Papas Fritas",         precio=150.00, stock=50, disponible=True, menu_id=menu.id),
        Producto(nombre="Papas con Cheddar",    precio=200.00, stock=30, disponible=True, menu_id=menu.id),
        Producto(nombre="Gaseosa 500ml",        precio=120.00, stock=40, disponible=True, menu_id=menu.id),
        Producto(nombre="Agua Mineral",         precio=80.00,  stock=40, disponible=True, menu_id=menu.id),
        Producto(nombre="Veggie Burger",        precio=400.00, stock=10, disponible=True, menu_id=menu.id),
        Producto(nombre="Combo Clásico",        precio=480.00, stock=0,  disponible=False, menu_id=menu.id),
    ]
    db.add_all(productos)

    # Crear clientes de ejemplo
    clientes = [
        Cliente(nombre="Mesa 1"),
        Cliente(nombre="Mesa 2"),
        Cliente(nombre="Para llevar"),
    ]
    db.add_all(clientes)

    db.commit()
    print("✅ Datos de prueba cargados exitosamente.")
    print(f"   - 1 menú creado")
    print(f"   - {len(productos)} productos creados")
    print(f"   - {len(clientes)} clientes creados")

except Exception as e:
    db.rollback()
    print(f"❌ Error al cargar datos: {e}")
    raise
finally:
    db.close()

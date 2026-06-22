from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import models  # noqa: F401 — registra todos los modelos antes de create_all

from database import engine, Base
from controllers.pedido_controller import router as pedido_router
from controllers.producto_controller import router_productos

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="FoodTruck API",
    description=(
        "API REST para la gestión de pedidos y pagos de un foodtruck.\n\n"
        "## Casos de uso implementados\n"
        "- **PUC 2** — Registrar el pedido en el sistema\n"
        "- **PUC 3** — Procesar pago electrónico\n\n"
        "Implementa los patrones **Repository**, **Strategy** y **Factory**, "
        "siguiendo principios SOLID."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(pedido_router, prefix="/pedidos", tags=["PUC2 - Registrar pedido / PUC3 - Procesar pago"])
app.include_router(router_productos, prefix="/productos", tags=["Productos (soporte)"])


@app.get("/", tags=["Health"])
def root():
    return {"message": "FoodTruck API ✅", "docs": "/docs"}

# 🚚 FoodTruck API

Backend REST para la gestión de pedidos y pagos de un foodtruck, desarrollado con **FastAPI** y **Python**.

## 📐 Arquitectura

```
foodtruck_api/
├── main.py                    # Punto de entrada, registro de routers
├── database.py                # Configuración SQLAlchemy + SQLite
├── seed.py                    # Script para cargar datos de prueba
├── foodtruck.http             # Ejemplos REST Client (VS Code)
│
├── models/                    # Clases ORM (SQLAlchemy)
│   ├── enums.py               # EstadoPedido, EstadoPago, MetodoPagoEnum
│   ├── cliente.py             # Cliente
│   ├── producto.py            # Producto + Menu
│   ├── pedido.py              # Pedido + LineaPedido
│   └── pago.py                # Pago
│
├── schemas/                   # Schemas de validación (Pydantic)
│   └── __init__.py
│
├── repositories/              # Acceso a base de datos (patrón Repository)
│   ├── pedido_repository.py
│   └── producto_repository.py
│
├── patterns/                  # Patrones de diseño
│   └── metodo_pago.py         # Strategy + Factory para pagos
│
└── controllers/               # Routers FastAPI (lógica de endpoints)
    ├── pedido_controller.py
    └── producto_controller.py
```

## 🎨 Patrones de diseño aplicados

| Patrón | Dónde | Por qué |
|--------|-------|---------|
| **Repository** | `repositories/` | Desacopla la lógica de negocio del acceso a datos |
| **Strategy** | `patterns/metodo_pago.py` | Cada método de pago tiene su propio algoritmo intercambiable |
| **Factory** | `MetodoPagoFactory` | Centraliza la creación de estrategias de pago |

## ✅ Principios SOLID aplicados

- **S** — Cada clase tiene una única responsabilidad (controlador, repositorio, modelo, schema)
- **O** — `MetodoPago` es extensible sin modificar código existente (nuevo método = nueva subclase)
- **L** — `PagoEfectivo`, `PagoTarjeta` y `PagoMercadoPago` son intercambiables
- **I** — Repositorios separados por entidad (`PedidoRepository`, `ProductoRepository`)
- **D** — Los controladores dependen de repositorios (abstracciones), no de la DB directamente

## 🚀 Instalación y ejecución

### Requisitos
- Python 3.10 o superior

### 1. Clonar el repositorio
```bash
git clone <URL_DEL_REPO>
cd foodtruck_api
```

### 2. Crear entorno virtual
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Cargar datos de prueba
```bash
python seed.py
```
Esto crea 8 productos, 1 menú y 3 clientes de ejemplo.

### 5. Ejecutar la API
```bash
uvicorn main:app --reload
```

La API estará disponible en: **http://localhost:8000**

## 📖 Documentación interactiva

FastAPI genera documentación automática:

- **Swagger UI**: http://localhost:8000/docs ← recomendado para explorar y probar
- **ReDoc**: http://localhost:8000/redoc

## 🧪 Probar los endpoints

### Opción A: REST Client en VS Code (recomendado)
1. Instalar la extensión [REST Client](https://marketplace.visualstudio.com/items?itemName=humao.rest-client)
2. Abrir el archivo `foodtruck.http`
3. Hacer click en **"Send Request"** encima de cada bloque

### Opción B: Swagger UI
Ir a http://localhost:8000/docs y usar los formularios interactivos.

---

## 📋 Endpoints disponibles

### Menú
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/menu/` | Productos disponibles (con stock > 0) |
| GET | `/menu/completo` | Todos los menús con sus categorías |
| POST | `/menu/` | Crear un menú |

### Productos
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/productos/` | Listar todos los productos |
| POST | `/productos/` | Crear producto |
| GET | `/productos/{id}` | Obtener producto por ID |
| GET | `/productos/{id}/stock` | Consultar stock |
| PATCH | `/productos/{id}` | Actualizar campos del producto |

### Pedidos
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/pedidos/` | Listar todos los pedidos |
| POST | `/pedidos/` | Crear nuevo pedido |
| GET | `/pedidos/{id}` | Ver detalle del pedido |
| GET | `/pedidos/{id}/productos` | Ver productos del pedido |
| PUT | `/pedidos/{id}/aceptar` | Cajero acepta el pedido → REGISTRADO |
| PUT | `/pedidos/{id}/rechazar` | Cajero rechaza el pedido → RECHAZADO |
| PUT | `/pedidos/{id}/deshacer-rechazo` | Revertir rechazo → CREADO |
| PUT | `/pedidos/{id}/avanzar-estado` | Avanzar al siguiente estado |
| POST | `/pedidos/{id}/productos` | Agregar producto al pedido |
| PUT | `/pedidos/{id}/productos/{pid}` | Modificar cantidad de un producto |
| DELETE | `/pedidos/{id}` | Cancelar/eliminar pedido |
| POST | `/pedidos/{id}/pago` | Procesar pago |

### Estados del pedido
```
CREADO → REGISTRADO → EN_PREPARACION → LISTO → ENTREGADO
           ↕
        RECHAZADO
```

### Métodos de pago (campo `metodo`)
- `"EFECTIVO"` — requiere campo `monto_recibido`
- `"TARJETA"` — simula terminal POS
- `"MERCADO_PAGO"` — simula API externa

## 🗄️ Base de datos

Se usa **SQLite** (archivo `foodtruck.db` generado automáticamente).  
No requiere instalación de base de datos adicional.

Para resetear la base de datos:
```bash
rm foodtruck.db
python seed.py
```

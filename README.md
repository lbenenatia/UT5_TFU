## Patrones de diseño aplicados

| Patrón | Dónde | Por qué |
|--------|-------|---------|
| **Repository** | `repositories/` | Desacopla la lógica de negocio del acceso a datos |
| **Strategy** | `patterns/metodo_pago.py` | Cada método de pago tiene su propio algoritmo intercambiable |
| **Factory** | `MetodoPagoFactory` | Centraliza la creación de estrategias de pago |

## Principios SOLID aplicados

- **S** — Cada clase tiene una única responsabilidad (controlador, repositorio, modelo, schema)
- **O** — `MetodoPago` es extensible sin modificar código existente (nuevo método = nueva subclase)
- **L** — `PagoEfectivo`, `PagoTarjeta` y `PagoMercadoPago` son intercambiables
- **I** — Repositorios separados por entidad (`PedidoRepository`, `ProductoRepository`)
- **D** — Los controladores dependen de repositorios (abstracciones), no de la DB directamente

## Instalación y ejecución

### Requisitos
- Python 3.10+

### 1. Crear entorno virtual
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate
```

### 2. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 3. Cargar datos de prueba
```bash
python seed.py
```
Esto crea 8 productos, 1 menú y 3 clientes de ejemplo.

### 4. Ejecutar la API
```bash
python -m uvicorn main:app --reload
```

La API estará disponible en: **http://localhost:8000**

## Documentación interactiva

FastAPI genera documentación automática:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Probar los endpoints

### Swagger UI
Ir a http://localhost:8000/docs y usar los formularios interactivos.

---

## Endpoints disponibles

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

## Base de datos

Se usa **SQLite** (archivo `foodtruck.db` generado automáticamente).  
No requiere instalación de base de datos adicional.

Para resetear la base de datos:
```bash
rm foodtruck.db
python seed.py
```

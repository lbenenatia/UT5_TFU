"""
Patrón de diseño: Strategy
--------------------------
MetodoPago define la interfaz (contrato) para procesar un pago.
Cada implementación concreta (PagoEfectivo, PagoTarjeta, PagoMercadoPago)
encapsula su propio algoritmo de procesamiento.

Esto aplica el principio SOLID Open/Closed: se pueden agregar nuevos métodos
de pago sin modificar el código existente, solo creando una nueva subclase.
"""

from abc import ABC, abstractmethod
import random


class MetodoPago(ABC):
    """Interfaz abstracta para métodos de pago (Strategy)."""

    @abstractmethod
    def procesar(self, monto: float) -> bool:
        """Procesa el pago por el monto dado. Retorna True si fue aprobado."""
        pass


class PagoEfectivo(MetodoPago):
    """Pago en efectivo. Siempre se aprueba; calcula el vuelto."""

    def procesar(self, monto: float) -> bool:
        # El efectivo siempre se aprueba (el cajero valida físicamente)
        return True

    def calcular_cambio(self, monto_recibido: float, total: float) -> float:
        """Calcula el cambio a devolver al cliente."""
        return round(monto_recibido - total, 2)


class PagoTarjeta(MetodoPago):
    """Pago con tarjeta de débito/crédito via terminal POS."""

    def procesar(self, monto: float) -> bool:
        # Simula respuesta de terminal POS (90% aprobación)
        # En producción se integraría con la pasarela de pagos real
        return random.random() > 0.1


class PagoMercadoPago(MetodoPago):
    """Pago digital via MercadoPago (QR o link de pago)."""

    def procesar(self, monto: float) -> bool:
        # Simula respuesta de la API de MercadoPago (95% aprobación)
        # En producción se usaría el SDK oficial de MercadoPago
        return random.random() > 0.05


# Patrón Factory: crea la instancia correcta según el string recibido
class MetodoPagoFactory:
    """
    Patrón de diseño: Factory
    -------------------------
    Centraliza la creación de métodos de pago, desacoplando al controlador
    de las implementaciones concretas.
    """

    _estrategias = {
        "EFECTIVO": PagoEfectivo,
        "TARJETA": PagoTarjeta,
        "MERCADO_PAGO": PagoMercadoPago,
    }

    @staticmethod
    def crear(metodo: str) -> MetodoPago:
        clase = MetodoPagoFactory._estrategias.get(metodo.upper())
        if not clase:
            raise ValueError(
                f"Método de pago no válido: '{metodo}'. "
                f"Opciones: {list(MetodoPagoFactory._estrategias.keys())}"
            )
        return clase()

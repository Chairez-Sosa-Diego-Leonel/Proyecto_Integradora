"""Modelo de productos (el menú de rollos): tabla `productos` (id, nombre, precio, orden)."""
from __future__ import annotations

from .base import ModeloBase

ROLLOS_EJEMPLO = [          # (nombre, precio)
    ("California", 85),
    ("Mar y Tierra", 120),
    ("Rollo empanizado", 90),
    ("Rollo especial", 95),
    ("Rollo tempura", 100),
    ("Rollo crujiente", 95),
    ("California especial", 90),
    ("Rollo de la casa", 110),
]


class ModeloProducto(ModeloBase):
    def __init__(self, conexion) -> None:
        super().__init__(conexion)
        self._ejecutar(
            """CREATE TABLE IF NOT EXISTS productos (
                   id     INT           NOT NULL AUTO_INCREMENT PRIMARY KEY,
                   nombre VARCHAR(60)   NOT NULL UNIQUE,
                   precio DECIMAL(10,2) NOT NULL,
                   orden  INT           NOT NULL DEFAULT 0
               ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"""
        )

    def sembrar_ejemplos(self) -> None:
        if self._tabla_vacia("productos"):
            for orden, (nombre, precio) in enumerate(ROLLOS_EJEMPLO, start=1):
                self._ejecutar(
                    "INSERT INTO productos (nombre, precio, orden) VALUES (%s, %s, %s)",
                    (nombre, precio, orden),
                )

    def listar(self) -> list[dict]:
        """Productos en el orden del menú: [{"id", "nombre", "precio"}]."""
        return self._consultar(
            "SELECT id, nombre, precio FROM productos ORDER BY orden, id"
        )

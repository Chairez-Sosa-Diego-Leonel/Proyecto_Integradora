"""Modelo de clientes: tabla `clientes` (id, nombre, apellido, telefono, correo)."""
from __future__ import annotations

import re

from .base import ModeloBase

_PATRON_CORREO = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class ModeloCliente(ModeloBase):
    def __init__(self, conexion) -> None:
        super().__init__(conexion)
        self._ejecutar(
            """CREATE TABLE IF NOT EXISTS clientes (
                   id       INT          NOT NULL AUTO_INCREMENT PRIMARY KEY,
                   nombre   VARCHAR(60)  NOT NULL,
                   apellido VARCHAR(60)  NOT NULL,
                   telefono CHAR(10)     NOT NULL UNIQUE,
                   correo   VARCHAR(120) NOT NULL DEFAULT ''
               ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"""
        )

    @staticmethod
    def validar(datos: dict) -> str | None:
        """Devuelve el mensaje de error, o None si los datos son correctos."""
        nombre = datos["nombre"].strip()
        apellido = datos["apellido"].strip()
        telefono = datos["telefono"].strip()
        correo = datos["correo"].strip()
        if not nombre or not apellido or not telefono:
            return "Escribe el nombre, el apellido y el teléfono del cliente."
        if len(nombre) > 60 or len(apellido) > 60:
            return "El nombre y el apellido admiten máximo 60 caracteres."
        if not (telefono.isdigit() and len(telefono) == 10):
            return "El teléfono debe tener exactamente 10 dígitos."
        if correo and (len(correo) > 120 or not _PATRON_CORREO.match(correo)):
            return "El correo no es válido (ejemplo: nombre@correo.com)."
        return None

    @staticmethod
    def guardar_en(cursor, datos: dict) -> int:
        """Busca al cliente por teléfono (es único): si existe actualiza sus datos,
        si no lo crea. Usa el cursor recibido para formar parte de una transacción."""
        nombre = datos["nombre"].strip()
        apellido = datos["apellido"].strip()
        telefono = datos["telefono"].strip()
        correo = datos["correo"].strip()
        cursor.execute("SELECT id FROM clientes WHERE telefono = %s", (telefono,))
        fila = cursor.fetchone()
        if fila is not None:
            cliente_id = fila["id"] if isinstance(fila, dict) else fila[0]
            cursor.execute(
                "UPDATE clientes SET nombre = %s, apellido = %s, correo = %s WHERE id = %s",
                (nombre, apellido, correo, cliente_id),
            )
            return cliente_id
        cursor.execute(
            "INSERT INTO clientes (nombre, apellido, telefono, correo) VALUES (%s, %s, %s, %s)",
            (nombre, apellido, telefono, correo),
        )
        return cursor.lastrowid

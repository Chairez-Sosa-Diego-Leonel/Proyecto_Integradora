"""Clase base de los modelos: acceso a MySQL con manejo de errores."""
from __future__ import annotations

from mysql.connector import Error as ErrorMySQL


class ErrorDeDatos(Exception):
    """Cualquier fallo de la base de datos (los controladores solo conocen esta)."""


class ModeloBase:
    def __init__(self, conexion) -> None:
        self._cx = conexion

    def _asegurar_conexion(self) -> None:
        """Reconecta si el servidor cerró la conexión por inactividad."""
        try:
            self._cx.ping(reconnect=True, attempts=3, delay=1)
        except ErrorMySQL as error:
            raise ErrorDeDatos(f"Se perdió la conexión con la base de datos.\n{error}") from error

    def _consultar(self, sql: str, parametros: tuple = ()) -> list[dict]:
        self._asegurar_conexion()
        try:
            cursor = self._cx.cursor(dictionary=True)
            try:
                cursor.execute(sql, parametros)
                return cursor.fetchall()
            finally:
                cursor.close()
        except ErrorMySQL as error:
            raise ErrorDeDatos(f"Error al consultar la base de datos.\n{error}") from error

    def _consultar_uno(self, sql: str, parametros: tuple = ()) -> dict | None:
        filas = self._consultar(sql, parametros)
        return filas[0] if filas else None

    def _ejecutar(self, sql: str, parametros: tuple = ()) -> int:
        """Ejecuta INSERT / UPDATE / DELETE y devuelve el id insertado (si hubo)."""
        self._asegurar_conexion()
        try:
            cursor = self._cx.cursor()
            try:
                cursor.execute(sql, parametros)
                return cursor.lastrowid or 0
            finally:
                cursor.close()
        except ErrorMySQL as error:
            raise ErrorDeDatos(f"Error al guardar en la base de datos.\n{error}") from error

    def _tabla_vacia(self, tabla: str) -> bool:
        fila = self._consultar_uno(f"SELECT COUNT(*) AS total FROM {tabla}")
        return fila["total"] == 0
